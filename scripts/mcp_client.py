import json
import os
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_MCP_PATH = os.path.join(REPO_ROOT, ".agents", "mcp", "weixue-textbook-entry.json")
GLOBAL_MCP_PATH = os.path.expanduser(r"~\.gemini\config\mcp_config.json")

CONFIG_PATH = os.environ.get("WEIXUE_MCP_CONFIG") or (
    LOCAL_MCP_PATH if os.path.exists(LOCAL_MCP_PATH) else GLOBAL_MCP_PATH
)

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    MCP_SERVERS = json.load(f)["mcpServers"]


def parse_sse_or_json(raw: str):
    raw = raw.strip()
    if raw.startswith("{"):
        return json.loads(raw)
    for line in raw.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            if payload:
                return json.loads(payload)
    raise ValueError(f"Cannot parse MCP response: {raw[:300]}")


def mcp_call(server_name: str, method: str, params: dict):
    cfg = MCP_SERVERS[server_name]
    url = cfg.get("serverUrl") or cfg.get("url")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        **cfg.get("headers", {}),
    }
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode("utf-8")
    import time, urllib.error, ssl
    last_err = None
    for attempt in range(4):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                raw = resp.read().decode("utf-8")
            break
        except (urllib.error.URLError, ssl.SSLError, TimeoutError, ConnectionResetError, OSError) as exc:
            last_err = exc
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise
    data = parse_sse_or_json(raw)
    if "error" in data:
        raise RuntimeError(f"MCP error from {server_name}.{method}: {data['error']}")
    return data["result"]


def call_tool(server_name: str, tool_name: str, arguments: dict):
    res = mcp_call(server_name, "tools/call", {"name": tool_name, "arguments": arguments})
    if res.get("isError"):
        raise RuntimeError(f"Tool error {server_name}.{tool_name}: {res}")
    if "structuredContent" in res:
        return res["structuredContent"]
    for c in res.get("content", []):
        if c.get("type") == "text":
            try:
                return json.loads(c["text"])
            except Exception:
                return c["text"]
    return res
