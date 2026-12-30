#!/usr/bin/env python3
"""
Local sub-model client for OpenAI-compatible endpoints (default: Muse Ember 1.1).

Reads `.agents/submodel.local.jsonc` (JSON with // and /* */ comments supported).
Supports both single `"api_key"` and multi-key pool `"api_keys": [...]` with
thread-safe round-robin load balancing and automatic 429/5xx failover.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = REPO_ROOT / ".agents" / "submodel.local.jsonc"
_DEFAULT_SESSION_ID = f"ses_{uuid.uuid4().hex[:24]}"

_KEY_LOCK = threading.Lock()
_KEY_CURSOR = 0
_KEY_COOLDOWN: dict[str, float] = {}


def strip_jsonc_comments(text: str) -> str:
    """Remove // and /* */ comments while preserving string literals (e.g. https://)."""
    result: list[str] = []
    i = 0
    n = len(text)
    in_string = False
    escape = False

    while i < n:
        ch = text[i]
        if in_string:
            result.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            result.append(ch)
            i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] not in ("\r", "\n"):
                i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
        else:
            result.append(ch)
            i += 1

    cleaned = "".join(result)
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
    return cleaned


def load_config(config_path: Path | str | None = None) -> dict[str, Any]:
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Submodel config not found: {path}. "
            f"Copy .agents/submodel.example.jsonc to .agents/submodel.local.jsonc."
        )
    raw = path.read_text(encoding="utf-8")
    data = json.loads(strip_jsonc_comments(raw))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid config JSON object in {path}")
    return data


def resolve_api_keys(cfg: dict[str, Any]) -> list[str]:
    env_key = os.environ.get("SUBMODEL_API_KEY")
    if env_key:
        return [env_key.strip()]
    keys: list[str] = []
    raw_list = cfg.get("api_keys")
    if isinstance(raw_list, list):
        for k in raw_list:
            ks = str(k or "").strip()
            if ks and ks not in keys:
                keys.append(ks)
    single = str(cfg.get("api_key") or "").strip()
    if single and single not in keys:
        keys.append(single)
    if not keys:
        raise ValueError("No api_key or api_keys configured in submodel config.")
    return keys


def probe_available_keys(
    config_path: Path | str | None = None,
    *,
    verify_live: bool = False,
    timeout: int = 15,
) -> dict[str, Any]:
    """Safely inspect configured submodel key availability without ever throwing or leaking secrets.

    Used by dual-mode scripts (e.g. `vision_qa_book.py --mode auto`) to decide between:
      - `submodel` mode (when >= 1 valid key is configured, scaling workers by `key_count`)
      - `main` mode fallback (when no keys are configured or live probe fails)
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    try:
        cfg = load_config(path)
    except Exception as exc:
        return {
            "available": False,
            "mode": "main",
            "key_count": 0,
            "live_ok_keys": 0,
            "model": None,
            "base_url": None,
            "recommended_workers": 1,
            "reason": f"config unavailable ({type(exc).__name__}: {exc})",
        }
    try:
        keys = resolve_api_keys(cfg)
    except Exception as exc:
        return {
            "available": False,
            "mode": "main",
            "key_count": 0,
            "live_ok_keys": 0,
            "model": cfg.get("model"),
            "base_url": cfg.get("base_url"),
            "recommended_workers": 1,
            "reason": f"no keys configured ({exc})",
        }

    # Filter out obvious example placeholder values
    real_keys = [k for k in keys if k and not k.lower().startswith(("your_", "replace_", "sk-xxx", "<"))]
    if not real_keys:
        return {
            "available": False,
            "mode": "main",
            "key_count": 0,
            "live_ok_keys": 0,
            "model": cfg.get("model"),
            "base_url": cfg.get("base_url"),
            "recommended_workers": 1,
            "reason": "only placeholder keys found in config",
        }

    base_url = str(cfg.get("base_url") or "").rstrip("/")
    model = str(cfg.get("model") or "")
    live_ok = len(real_keys)
    reason = f"{len(real_keys)} configured key(s)"
    if verify_live:
        live_ok = 0
        errs: list[str] = []
        for idx, k in enumerate(real_keys, 1):
            try:
                _http_json(f"{base_url}/models", api_key=k, timeout=timeout)
                live_ok += 1
            except Exception as exc:
                errs.append(f"key#{idx}:{type(exc).__name__}")
        reason = f"{live_ok}/{len(real_keys)} key(s) live OK" + (f" ({', '.join(errs)})" if errs else "")

    avail = live_ok > 0
    return {
        "available": avail,
        "mode": "submodel" if avail else "main",
        "key_count": len(real_keys),
        "live_ok_keys": live_ok,
        "model": model or None,
        "base_url": base_url or None,
        "recommended_workers": max(1, min(24, live_ok * 6)) if avail else 1,
        "reason": reason,
    }


def _pick_ordered_keys(keys: list[str]) -> list[str]:
    """Thread-safe round-robin starting offset, preferring keys not in cooldown."""
    global _KEY_CURSOR
    now = time.time()
    with _KEY_LOCK:
        start = _KEY_CURSOR % len(keys)
        _KEY_CURSOR += 1
    rotated = keys[start:] + keys[:start]
    ready = [k for k in rotated if _KEY_COOLDOWN.get(k, 0.0) <= now]
    cooling = [k for k in rotated if _KEY_COOLDOWN.get(k, 0.0) > now]
    cooling.sort(key=lambda k: _KEY_COOLDOWN.get(k, 0.0))
    return ready + cooling


def _mark_cooldown(key: str, seconds: float) -> None:
    with _KEY_LOCK:
        _KEY_COOLDOWN[key] = max(_KEY_COOLDOWN.get(key, 0.0), time.time() + seconds)


def _http_json(
    url: str,
    api_key: str,
    payload: dict[str, Any] | None = None,
    session_id: str | None = None,
    timeout: int = 120,
) -> dict[str, Any]:
    resolved_session = session_id or os.environ.get("SUBMODEL_SESSION_ID") or _DEFAULT_SESSION_ID
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
        "User-Agent": "weixue-submodel-client/1.1",
        "x-opencode-session": resolved_session,
    }
    data = None
    method = "GET"
    if payload is not None:
        method = "POST"
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return json.loads(body)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        err = RuntimeError(f"HTTP {exc.code} from {url}: {err_body[:400]}")
        setattr(err, "http_status", exc.code)
        raise err from exc


def list_models(config_path: Path | str | None = None, timeout: int = 30) -> dict[str, Any]:
    cfg = load_config(config_path)
    base_url = str(cfg["base_url"]).rstrip("/")
    keys = resolve_api_keys(cfg)
    last_exc: Exception | None = None
    for key in _pick_ordered_keys(keys):
        try:
            return _http_json(f"{base_url}/models", api_key=key, timeout=timeout)
        except Exception as exc:
            last_exc = exc
    raise last_exc or RuntimeError("Failed to list models")


def _encode_image(image_path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(image_path))
    if not mime:
        mime = "image/png"
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def call_submodel(
    prompt: str,
    *,
    system: str | None = None,
    images: list[Path | str] | None = None,
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    json_mode: bool = False,
    session_id: str | None = None,
    config_path: Path | str | None = None,
    timeout: int = 120,
) -> dict[str, Any]:
    cfg = load_config(config_path)
    base_url = str(cfg["base_url"]).rstrip("/")
    keys = resolve_api_keys(cfg)
    resolved_model = model or str(cfg["model"])

    messages: list[dict[str, Any]] = []
    if system:
        messages.append({"role": "system", "content": system})

    if images:
        content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
        for img in images:
            content.append(
                {
                    "type": "image_url",
                    "image_url": {"url": _encode_image(Path(img))},
                }
            )
        messages.append({"role": "user", "content": content})
    else:
        messages.append({"role": "user", "content": prompt})

    payload: dict[str, Any] = {
        "model": resolved_model,
        "messages": messages,
    }
    if temperature is not None:
        payload["temperature"] = temperature
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    last_exc: Exception | None = None
    ordered_keys = _pick_ordered_keys(keys)
    for key in ordered_keys:
        try:
            return _http_json(
                f"{base_url}/chat/completions",
                api_key=key,
                payload=payload,
                session_id=session_id,
                timeout=timeout,
            )
        except Exception as exc:
            last_exc = exc
            status = getattr(exc, "http_status", None)
            if status == 429:
                _mark_cooldown(key, 20.0)
            elif status in (401, 403):
                _mark_cooldown(key, 300.0)
            elif status and status >= 500:
                _mark_cooldown(key, 8.0)
            continue
    raise last_exc or RuntimeError("All submodel API keys failed")


def main() -> int:
    parser = argparse.ArgumentParser(description="Call configured local sub-model (Muse Ember 1.1).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to JSONC config")
    parser.add_argument("--list-models", action="store_true", help="Query /models endpoint")
    parser.add_argument("--check-keys", action="store_true", help="Verify all configured keys without printing secrets")
    parser.add_argument("--probe", action="store_true", help="Safely probe key pool and output JSON status (auto-fallback friendly)")
    parser.add_argument("--probe-live", action="store_true", help="With --probe, also send lightweight GET /models check per key")
    parser.add_argument("--model", type=str, default=None, help="Override model ID")
    parser.add_argument("--session", type=str, default=None, help="Stable x-opencode-session ID")
    parser.add_argument("--system", type=str, default=None, help="Optional system prompt")
    parser.add_argument("--prompt", type=str, default=None, help="User prompt text")
    parser.add_argument("--prompt-file", type=Path, default=None, help="Read user prompt from UTF-8 file")
    parser.add_argument("--image", action="append", default=[], help="Attach image file (repeatable)")
    parser.add_argument("--temperature", type=float, default=None)
    parser.add_argument("--max-tokens", type=int, default=None)
    parser.add_argument("--json", action="store_true", help="Request JSON object response")
    parser.add_argument("--raw", action="store_true", help="Print raw JSON API response")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()

    if args.probe:
        info = probe_available_keys(args.config, verify_live=args.probe_live, timeout=min(args.timeout, 20))
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    if args.check_keys:
        cfg = load_config(args.config)
        base_url = str(cfg["base_url"]).rstrip("/")
        keys = resolve_api_keys(cfg)
        print(f"Configured keys: {len(keys)} | model={cfg.get('model')}")
        ok_cnt = 0
        for idx, k in enumerate(keys, 1):
            try:
                _http_json(f"{base_url}/models", api_key=k, timeout=20)
                print(f"  key#{idx}: OK")
                ok_cnt += 1
            except Exception as e:
                print(f"  key#{idx}: FAIL ({type(e).__name__}: {str(e)[:120]})")
        return 0 if ok_cnt == len(keys) else 1

    if args.list_models:
        resp = list_models(args.config, timeout=args.timeout)
        print(json.dumps(resp, ensure_ascii=False, indent=2))
        return 0

    prompt = args.prompt
    if args.prompt_file:
        prompt = args.prompt_file.read_text(encoding="utf-8")
    elif prompt is None and not sys.stdin.isatty():
        prompt = sys.stdin.read()

    if not prompt:
        parser.error("Provide --prompt, --prompt-file, stdin, --check-keys, or --list-models.")

    resp = call_submodel(
        prompt,
        system=args.system,
        images=args.image or None,
        model=args.model,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        json_mode=args.json,
        session_id=args.session,
        config_path=args.config,
        timeout=args.timeout,
    )
    if args.raw:
        print(json.dumps(resp, ensure_ascii=False, indent=2))
    else:
        choices = resp.get("choices") or []
        msg = choices[0].get("message", {}) if choices else {}
        print(msg.get("content", ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
