#!/usr/bin/env python3
"""
Local sub-model client for OpenAI-compatible endpoints (default: Muse Ember 1.1).

Reads `.agents/submodel.local.jsonc` (JSON with // and /* */ comments supported)
so keys can be switched simply by commenting/uncommenting lines.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = REPO_ROOT / ".agents" / "submodel.local.jsonc"
_DEFAULT_SESSION_ID = f"ses_{uuid.uuid4().hex[:24]}"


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
    # Allow trailing commas before } or ]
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
        "User-Agent": "weixue-submodel-client/1.0",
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
        raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc


def list_models(config_path: Path | str | None = None, timeout: int = 30) -> dict[str, Any]:
    cfg = load_config(config_path)
    base_url = str(cfg["base_url"]).rstrip("/")
    api_key = os.environ.get("SUBMODEL_API_KEY") or str(cfg["api_key"])
    return _http_json(f"{base_url}/models", api_key=api_key, timeout=timeout)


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
    api_key = os.environ.get("SUBMODEL_API_KEY") or str(cfg["api_key"])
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

    return _http_json(
        f"{base_url}/chat/completions",
        api_key=api_key,
        payload=payload,
        session_id=session_id,
        timeout=timeout,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Call configured local sub-model (Muse Ember 1.1).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to JSONC config")
    parser.add_argument("--list-models", action="store_true", help="Query /models endpoint")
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
        parser.error("Provide --prompt, --prompt-file, stdin, or --list-models.")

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
