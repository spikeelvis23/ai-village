import hashlib, json, os, re, sys, urllib.error, urllib.request
from pathlib import Path

ROOT, BASE_URL = Path(__file__).resolve().parent, os.environ.get("GALAXY_URL", "http://127.0.0.1:4700").rstrip("/")
CONFIG_PATH = ROOT / "config.json"
VALID_JPEG_B64 = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAAgACADASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAb/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwC3gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAH//Z"
PROVIDER_URLS = {"openrouter": "https://openrouter.ai/api/v1/chat/completions", "groq": "https://api.groq.com/openai/v1/chat/completions", "openai": "https://api.openai.com/v1/chat/completions", "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"}
res = []

def rec(st, lbl, det=""):
    res.append(st); print(f"[{'✓' if st=='pass' else '✗' if st=='fail' else '!'}] {lbl}" + (f" — {det}" if det else ""))

def get(p):
    with urllib.request.urlopen(urllib.request.Request(f"{BASE_URL}{p}"), timeout=10) as r: return r.status, r.read()

def post(p, obj):
    req = urllib.request.Request(f"{BASE_URL}{p}", data=json.dumps(obj).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=45) as r: return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try: return e.code, json.loads(raw)
        except Exception: return e.code, {"error": raw}

try:
    st, body = get("/")
    rec("pass" if st == 200 and b'<div id="graph">' in body else "fail", "Server up and serving unified Page 1 (/)")
except Exception as e:
    rec("fail", "Server up and serving unified Page 1 (/)", str(e)); print("\n0 pass, 1 fail, 0 warn"); sys.exit(1)

nodes = []
try:
    st, rjs = get("/viewer/graph-data.js")
    nodes = json.loads(re.sub(r";\s*$", "", re.sub(r"^\s*const\s+GRAPH\s*=\s*", "", rjs.decode()))).get("nodes", [])
    rec("pass" if st == 200 and len(nodes) > 0 else "fail", "Graph data loads with node count > 0", f"{len(nodes)} nodes")
except Exception as e: rec("fail", "Graph data loads with node count > 0", str(e))

try:
    st, d = post("/chat", {"question": f"What is covered in {nodes[0]['title']}?" if nodes else "What is in STYLE_GUIDE?"})
    rec("pass" if st == 200 and d.get("answer") and isinstance(d.get("nodes"), list) else "fail", "/chat returns answer and nodes array", d.get("error", f"nodes={d.get('nodes')}"))
except Exception as e: rec("fail", "/chat returns answer and nodes array", str(e))

cfg = json.loads(CONFIG_PATH.read_text()) if CONFIG_PATH.is_file() else {}
t = cfg.get("town", {})
prov = (cfg.get("provider") or t.get("provider") or "openrouter").lower()
key = (cfg.get("openai_api_key") or t.get("api_key") or "").strip()
mod = cfg.get("model") or t.get("model") or "openrouter/free"
if not key or "PUT-YOUR-KEY-HERE" in key:
    rec("fail", "API key in config.json is valid", "Placeholder key still set"); rec("fail", f"Model ({mod}) reachable", "No API key")
else:
    u = PROVIDER_URLS.get(prov, PROVIDER_URLS["openrouter"])
    import time
    for lbl, m in [("API key in config.json is valid", "openrouter/free" if prov == "openrouter" else mod), (f"Model ({mod}) reachable", mod)]:
        try:
            for att in range(2):
                time.sleep(10.0 if att else 3.0)
                try:
                    with urllib.request.urlopen(urllib.request.Request(u, data=json.dumps({"model": m, "messages": [{"role": "user", "content": "ping"}], "max_tokens": 5}).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"}, method="POST"), timeout=40) as r:
                        rec("pass" if r.status == 200 else "fail", lbl); break
                except urllib.error.HTTPError as he:
                    if he.code == 429 and att == 0: continue
                    raise
        except Exception as e: rec("fail", lbl, str(e))

import time; time.sleep(4.0)
tok, cp = f"preflightprobe{os.getpid()}", None
try:
    sr, rm = post("/remember", {"text": f"remember that {tok} is in sector 7"})
    if sr == 200 and rm.get("ok"):
        cp = ROOT / rm["node"]["path"]
        sc, cr = post("/chat", {"question": f"Where is {tok}?"})
        rec("pass" if cp.is_file() and sc == 200 and rm["node"]["id"] in (cr.get("nodes") or []) else "fail", "/remember writes file and /chat retrieves it live", cr.get("error", ""))
    else: rec("fail", "/remember writes file and /chat retrieves it live", str(rm))
except Exception as e: rec("fail", "/remember writes file and /chat retrieves it live", str(e))
finally:
    if cp and cp.is_file():
        cp.unlink()
        gp = ROOT / "viewer" / "graph-data.js"
        go = json.loads(re.sub(r";\s*$", "", re.sub(r"^\s*const\s+GRAPH\s*=\s*", "", gp.read_text())))
        go["nodes"] = [n for n in go["nodes"] if n.get("path") != str(cp.relative_to(ROOT))]
        vids = {n["id"] for n in go["nodes"]}; go["links"] = [l for l in go["links"] if l["source"] in vids and l["target"] in vids]
        gp.write_text("const GRAPH = " + json.dumps(go, indent=2) + ";\n")

try:
    ss, sr = post("/see", {"question": "What color is this JPEG?", "image_data_url": f"data:image/jpeg;base64,{VALID_JPEG_B64}", "mime_type": "image/jpeg"})
    rec("pass" if ss == 200 and sr.get("answer") else "fail", "/see answers real image/jpeg", sr.get("error", ""))
except Exception as e: rec("fail", "/see answers real image/jpeg", str(e))

try:
    bad = [r for r, p in [("/", ROOT/"viewer"/"index.html"), ("/viewer/graph-data.js", ROOT/"viewer"/"graph-data.js"), ("/js/voice.js", ROOT/"js"/"voice.js"), ("/focus-card", ROOT/"focus_card.html")] if hashlib.sha256(get(r)[1]).hexdigest() != hashlib.sha256(p.read_bytes()).hexdigest()]
    rec("pass" if not bad else "fail", "Served files match files on disk", ", ".join(bad))
except Exception as e: rec("fail", "Served files match files on disk", str(e))

try:
    leaks = []
    for pr in ("/config.json", "/../config.json", "/%2e%2e/config.json"):
        try:
            if get(pr)[0] == 200: leaks.append(pr)
        except urllib.error.HTTPError as he:
            if he.code not in (403, 404): leaks.append(pr)
    rec("pass" if not leaks else "fail", "config.json blocked from browser", ", ".join(leaks))
except Exception as e: rec("fail", "config.json blocked from browser", str(e))

p, f, w = res.count("pass"), res.count("fail"), res.count("warn")
print(f"\n{p} pass, {f} fail, {w} warn")
sys.exit(1 if f else 0)
