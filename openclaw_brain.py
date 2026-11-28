import json, os, re, subprocess, urllib.request
from pathlib import Path
_CACHE = {"token": None, "port": 18789}
def _get_gateway():
    if _CACHE["token"] is not None: return _CACHE["port"], _CACHE["token"]
    token, port = os.environ.get("OPENCLAW_GATEWAY_TOKEN", "").strip(), 18789
    cfg = Path.home() / ".openclaw" / "openclaw.json"
    if cfg.is_file():
        raw = cfg.read_text(encoding="utf-8", errors="replace")
        if not token:
            m = re.search(r'["\']?token["\']?\s*:\s*["\']([^"\']+)["\']', raw)
            if m: token = m.group(1).strip()
        mp = re.search(r'["\']?port["\']?\s*:\s*(\d+)', raw)
        if mp: port = int(mp.group(1))
    _CACHE["token"], _CACHE["port"] = token, port
    return port, token

def ask_openclaw(question: str, *, memory_block: str = "", timeout: int = 90) -> str:
    port, token = _get_gateway()
    prompt = question if not memory_block else f"{memory_block}\n\nUser: {question}"
    msgs = [
        {"role": "system", "content": "You are J.A.R.V.I.S., Spike's sharp AI assistant (address him as sir occasionally). Be concise (1-3 spoken sentences first, then optional details). Use live web search whenever current facts are needed."},
        {"role": "user", "content": prompt},
    ]
    hdrs = {"Content-Type": "application/json"}
    if token: hdrs["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=json.dumps({"model": "openclaw", "user": "spike-ai-village", "messages": msgs}).encode(), headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return (json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"] or "").strip()
