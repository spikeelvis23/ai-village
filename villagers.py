import csv, re, shutil, sqlite3, threading, time
from datetime import datetime
from pathlib import Path
from core_llm import call_stacked, extract_keys
import notifications

ROLES = {
    "sammie": {"name": "Sammie J", "building": "townhall", "pref": ("groq", "openai/gpt-oss-120b"), "sys": "You are Sammie J, Chief of Staff at Village Town Hall. Deliver crisp Morning Agendas and Night Debriefs across BLANDSHEEP, Media/YouTube, DirectPlate, and Research."},
    "malik": {"name": "Malik", "building": "malik", "pref": ("groq", "openai/gpt-oss-120b"), "sys": "You are Malik, Product Strategist at Maker Factory for Spike's clothing brand BLANDSHEEP. Review product lines, next-season drop SKUs, timelines, and production steps."},
    "spike": {"name": "SpikeDaDon", "building": "spike", "pref": ("groq", "openai/gpt-oss-120b"), "sys": "You are SpikeDaDon, Creative Director at Creative Studio. Plan Media/YouTube launches, video hooks, thumbnails, and curate visual directions for BLANDSHEEP."},
    "scouty": {"name": "Scouty To Hotty", "building": "scouty", "pref": ("groq", "openai/gpt-oss-120b"), "sys": "You are Scouty To Hotty, Research Director at Intelligence Bureau. Scout new business & side-hustle ideas (like DirectPlate) and score pain, $0 MVP speed, and margins."},
    "claudy": {"name": "Claudy B", "building": "claudy", "pref": ("groq", "openai/gpt-oss-120b"), "sys": "You are Claudy B, Lead Builder & AI News lead at Newsroom. Scope technical MVPs (DirectPlate, My AI Village) cleanly."},
    "moneybagyo": {"name": "Moneybagyo", "building": "moneybagyo", "pref": ("groq", "openai/gpt-oss-120b"), "sys": "You are Moneybagyo, Financial Advisor at Finance Office. Audit pricing, BLANDSHEEP drop margins, DirectPlate economics, and the $0 stack rule."},
}

_LOCK = threading.Lock()
_STATES = {vid: {"id": vid, "name": r["name"], "building": r["building"], "status": "offline", "target": r["building"], "task": "", "lane": "not connected", "connected": False} for vid, r in ROLES.items()}
_GATHERING = {"mode": "normal", "until": 0.0}
_LATEST = {"agenda": "", "agenda_at": "", "debrief": "", "debrief_at": ""}

def actor_id_for_name(name: str) -> str:
    low = (name or "").lower()
    for vid, r in ROLES.items():
        if vid in low or r["name"].lower() in low: return vid
    return "sammie"

def read_blandsheep_csv(town_ws: Path) -> str:
    p = town_ws / "blandsheep-drop.csv"
    if not p.is_file(): return ""
    try:
        with p.open("r", encoding="utf-8", errors="replace") as f:
            return "\n".join(" | ".join(r) for r in list(csv.reader(f))[:41])[:3000]
    except Exception: return ""

def list_local_assets(root_dir: Path):
    imgs = []
    for folder in ("assets", "references"):
        d = root_dir / folder
        if d.is_dir():
            for p in sorted(d.rglob("*")):
                if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                    imgs.append("/" + str(p.relative_to(root_dir)))
    return imgs[:12]

def trigger_gathering(spot: str, seconds: int = 90):
    with _LOCK: _GATHERING["mode"], _GATHERING["until"] = spot, time.time() + seconds

def get_village_state(cfg):
    now = time.time(); keys = extract_keys(cfg); any_key = any(keys.values()) or bool(shutil.which("claude"))
    with _LOCK:
        if _GATHERING["mode"] != "normal" and now > _GATHERING["until"]: _GATHERING["mode"] = "normal"
        out = []
        for vid in ROLES:
            s = dict(_STATES[vid])
            if not any_key: s["status"], s["lane"], s["connected"] = "offline", "not connected", False
            else:
                p, m = ROLES[vid]["pref"]; s["lane"], s["connected"] = f"{p}:{m}", True
                if s["status"] == "offline": s["status"] = "idle"
                if _GATHERING["mode"] != "normal" and s["status"] != "working": s["status"], s["target"] = "meeting", _GATHERING["mode"]
                elif _GATHERING["mode"] == "normal" and s["status"] == "meeting": s["status"], s["target"] = "idle", ROLES[vid]["building"]
            out.append(s)
        return {"gathering": _GATHERING["mode"], "latest_agenda": _LATEST["agenda"], "agenda_at": _LATEST["agenda_at"], "latest_debrief": _LATEST["debrief"], "debrief_at": _LATEST["debrief_at"], "villagers": out}

def run_task(vid: str, prompt: str, cfg: dict, town_ws: Path, town_db: Path, port: int = 4700, root_dir: Path = None):
    vid = vid if vid in ROLES else "sammie"; role = ROLES[vid]
    if "town hall" in prompt.lower() or "morning agenda" in prompt.lower(): trigger_gathering("townhall", 90)
    elif "ramen" in prompt.lower() or "debrief" in prompt.lower(): trigger_gathering("ramen", 90)
    with _LOCK: _STATES[vid].update({"status": "working", "target": role["building"], "task": prompt[:40]})
    csv_txt = read_blandsheep_csv(town_ws) if vid in ("malik", "moneybagyo", "sammie") else ""
    assets = list_local_assets(root_dir) if (root_dir and vid in ("malik", "spike") and any(w in prompt.lower() for w in ("image", "art", "curate", "product", "blandsheep", "asset"))) else []
    import skills_index  # crew uses Spike's skills too: one trimmed guide when the task clearly matches
    _sk = skills_index.prompt_block(prompt, max_words=700)
    _fb = notifications.recent_deliverable_feedback(town_db, role["name"])
    sys_msg = role["sys"] + (f"\n\n{_fb}" if _fb else "") + (f"\n\n{_sk}" if _sk else "") + (f"\n\nBLANDSHEEP DROP CSV:\n{csv_txt}" if csv_txt else "") + (f"\n\nLOCAL ART FILES: {', '.join(assets)}" if assets else "")
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        reply, used_lane = call_stacked(cfg, [{"role": "system", "content": sys_msg}, {"role": "user", "content": prompt}], pref_prov=role["pref"][0], pref_model=role["pref"][1], cwd=str(town_ws), port=port)
        with sqlite3.connect(town_db) as c: c.execute("INSERT INTO town_logs VALUES (NULL,?,?,?,?,?,?)", (ts, role["name"], used_lane, prompt, reply, "ok"))
        imgs = re.findall(r"https?://[^\s)\]]+\.(?:png|jpg|jpeg|webp)", reply, re.I) + [a for a in assets if a.split("/")[-1] in reply or any(w in prompt.lower() for w in ("image", "curate", "art"))][:6]
        kind = "images" if imgs else ("product_line" if any(w in prompt.lower() for w in ("product", "drop", "sku", "blandsheep")) else "report")
        deliv_id = notifications.save_deliverable(town_db, role["name"], prompt[:70], kind, reply[:160], reply, imgs)
        if cfg.get("ntfy_topic"): notifications.send_ntfy(cfg["ntfy_topic"], f"{role['name']} finished a task", prompt[:90])
        return {"ok": True, "actor": role["name"], "lane": used_lane, "reply": reply, "deliverable_id": deliv_id, "images": imgs}, 200
    except Exception as e:
        return {"ok": False, "error": f"{role['name']}: {e}"}, 502
    finally:
        with _LOCK: _STATES[vid].update({"status": "idle", "task": ""})

def run_agenda(spot: str, cfg: dict, town_ws: Path, town_db: Path, root_dir: Path, port: int = 4700):
    trigger_gathering(spot, 120)
    if spot == "townhall":
        notes = [f"[{p.stem}]\n" + p.read_text(encoding="utf-8", errors="replace")[:450] for p in sorted((root_dir / "notes").glob("*.md"))[:6]]
        prompt = "Run today's Town Hall Morning Agenda. Give 4 crisp bullet priorities across: (1) BLANDSHEEP next drop, (2) Media/YouTube launch, (3) DirectPlate / Scouty research, (4) Finance/Build.\n\nNOTES:\n" + "\n\n".join(notes)
    else:
        with sqlite3.connect(town_db) as c: rows = c.execute("SELECT ts, actor, prompt, output FROM town_logs ORDER BY id DESC LIMIT 6").fetchall()
        hist = "\n".join(f"- {r[1]}: {r[2][:70]} -> {r[3][:120]}" for r in rows) or "(No tasks logged yet today.)"
        prompt = f"Run tonight's Ramen Shop Debrief. Summarize progress, blockers, and tomorrow's #1 move:\n{hist}"
    res, st = run_task("sammie", prompt, cfg, town_ws, town_db, port=port, root_dir=root_dir)
    if res.get("ok"):
        ts = datetime.now().strftime("%H:%M")
        with _LOCK:
            if spot == "townhall": _LATEST["agenda"], _LATEST["agenda_at"] = res["reply"], ts
            else: _LATEST["debrief"], _LATEST["debrief_at"] = res["reply"], ts
    return res, st
