import io, json, re, threading, zipfile
from pathlib import Path
from core_llm import call_stacked

ROOT = Path(__file__).resolve().parent
_LOCK = threading.Lock()
_slug = lambda s: re.sub(r"[^a-z0-9-]+", "-", (s or "app").lower()).strip("-")[:40] or "app"

def store_get(slug: str) -> dict:
    p = ROOT / "workspaces" / "town" / "app_stores" / f"{_slug(slug)}.json"
    if not p.is_file(): return {"items": []}
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return {"items": []}

def store_save(slug: str, body: dict) -> dict:
    p = ROOT / "workspaces" / "town" / "app_stores" / f"{_slug(slug)}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK: p.write_text(json.dumps(body, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"ok": True, "data": body}

def settle_bet(body: dict) -> dict:
    p = ROOT / "workspaces" / "town" / "paper_bets.json"
    if not p.is_file(): return {"ok": False, "error": "No bets file"}
    with _LOCK:
        d = json.loads(p.read_text(encoding="utf-8"))
        bid, outcome = body.get("id"), (body.get("outcome") or "").upper()
        for b in d.get("bets", []):
            if b.get("id") == bid and "OPEN" in (b.get("status") or ""):
                stake, prob = float(b.get("stake", 0)), max(5.0, min(95.0, float(b.get("prob", 50))))
                odds = (100.0 / prob) if b.get("side") == "YES" else (100.0 / (100.0 - prob))
                if outcome == "WON":
                    payout = round(stake * odds, 2)
                    d["bankroll"] = round(float(d.get("bankroll", 1000)) + payout, 2)
                    b["status"] = f"WON (+${round(payout - stake, 2)})"
                else:
                    b["status"] = f"LOST (-${round(stake, 2)})"
                break
        p.write_text(json.dumps(d, indent=2), encoding="utf-8")
        return {"ok": True, "portfolio": d}

def build_zip(slug: str) -> bytes:
    s = _slug(slug)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        bp = ROOT / "workspaces" / "town" / "businesses" / s / "BUSINESS_PLAN.md"
        if bp.is_file(): zf.write(bp, "BUSINESS_PLAN.md")
        app_dir = ROOT / "apps" / s
        if app_dir.is_dir():
            for f in app_dir.rglob("*"):
                if f.is_file(): zf.write(f, f"app/{f.relative_to(app_dir)}")
    return buf.getvalue()

def generate_app(slug: str, goal: str, plan: str, cfg: dict) -> str:
    s = _slug(slug)
    app_dir = ROOT / "apps" / s
    app_dir.mkdir(parents=True, exist_ok=True)
    target = app_dir / "index.html"
    if target.is_file(): return f"/apps/{s}/"
    sys_p = (
        "You are Claudy B, expert full-stack developer. Output ONLY a single self-contained HTML5 file (no markdown fences) "
        f"for a dark neon-cyan/gold interactive dashboard app at /apps/{s}/. "
        f"Persist items by calling fetch('/api/apps/store/{s}') (GET returns {{items:[...]}}; POST JSON {{items:[...]}} saves). "
        "Include a Back to Jarvis (<a href='/'>) link, clean cards, form inputs to add/delete/toggle items, and live summary metrics."
    )
    try:
        raw, _ = call_stacked(cfg, [{"role": "system", "content": sys_p}, {"role": "user", "content": f"Goal: {goal}\n\nPlan summary:\n{plan[:1500]}"}], pref_prov="groq", pref_model="openai/gpt-oss-120b")
        code = re.sub(r"^```(?:html)?\s*|\s*```$", "", raw.strip(), flags=re.I)
        if "<html" in code.lower() and "</html>" in code.lower():
            target.write_text(code, encoding="utf-8")
            return f"/apps/{s}/"
    except Exception as e:
        print(f"[app_builder] fallback template: {e}", flush=True)
    target.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{s}</title><style>body{{background:#090b12;color:#e8ecf6;font-family:sans-serif;padding:24px}}input,button{{padding:8px;border-radius:8px;border:1px solid #00d9f5;background:#121624;color:#fff}}</style></head><body><a href='/' style='color:#00d9f5'>← Jarvis</a><h1>{s.replace('-',' ').title()}</h1><p>{goal[:160]}</p><input id='t' placeholder='New item...'><button onclick='add()'>Add</button><ul id='u'></ul><script>let items=[];async function load(){{items=(await(await fetch('/api/apps/store/{s}')).json()).items||[];u.innerHTML=items.map((x,i)=>`<li>${{x}} <button onclick='del(${{i}})'>x</button></li>`).join('');}}async function add(){{if(!t.value)return;items.unshift(t.value);t.value='';await save();}}async function del(i){{items.splice(i,1);await save();}}async function save(){{await fetch('/api/apps/store/{s}',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{items}})}});load();}}load();</script></body></html>", encoding="utf-8")
    return f"/apps/{s}/"
