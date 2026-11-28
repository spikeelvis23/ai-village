import json, re, sqlite3, urllib.request
from pathlib import Path
import notifications, orchestrator, villagers

def _recent_logs(town_db: Path, limit: int = 15):
    try:
        with sqlite3.connect(town_db) as c:
            rows = c.execute("SELECT ts, actor, lane, prompt, output, status FROM town_logs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [{"ts": r[0], "actor": r[1], "lane": r[2], "prompt": r[3], "output": r[4][:220], "status": r[5]} for r in rows]
    except Exception: return []

def audit_business(bz: dict, town_db: Path, root: Path) -> dict:
    slug, app_url = bz.get("id", "market-bets"), bz.get("app_url", "")
    plan_p = root / (bz.get("plan_path") or f"workspaces/town/businesses/{slug}/BUSINESS_PLAN.md")
    plan_txt = plan_p.read_text(encoding="utf-8", errors="replace") if plan_p.is_file() else ""
    has_plan = len(plan_txt.strip()) > 200 and "(Agent error" not in plan_txt
    app_p = root / app_url.lstrip("/") / "index.html" if app_url else (root / "apps" / slug / "index.html")
    has_app = app_p.is_file()
    bets_p = root / "workspaces" / "town" / "paper_bets.json"
    store_p = root / "workspaces" / "town" / "app_stores" / f"{slug}.json"
    has_db = bets_p.is_file() or store_p.is_file()
    agents = bz.get("agents") or []
    has_staff = len(agents) > 0 and bz.get("status") == "live"
    logs = _recent_logs(town_db, 20)
    crew_ok = sum(1 for a in ("Scouty To Hotty", "Moneybagyo", "Claudy B", "SpikeDaDon", "Sammie J") if any(l["actor"] == a and l["status"] == "ok" and "Agent error" not in l["output"] for l in logs))
    checks = [
        {"name": "Business Plan (No Agent Errors)", "ok": has_plan},
        {"name": f"Crew Agents Run Cleanly ({crew_ok}/5)", "ok": crew_ok >= 4},
        {"name": "Live Web App Files", "ok": has_app},
        {"name": "Backend Data Store", "ok": has_db},
        {"name": f"Recruiter Staffed ({len(agents)} agents)", "ok": has_staff},
        {"name": "3D City Building Linked", "ok": bool(bz.get("building_id"))},
    ]
    score = sum(1 for c in checks if c["ok"])
    return {"id": slug, "name": bz.get("name", slug), "status": bz.get("status", "ready"), "app_url": app_url or f"/apps/{slug}/", "building_id": bz.get("building_id", "trading"), "agents": agents, "score": score, "total": len(checks), "checks": checks, "plan_ready": has_plan}

def get_plan(slug: str, root: Path) -> dict:
    s = re.sub(r"[^a-z0-9-]+", "", (slug or "").lower())
    p = root / "workspaces" / "town" / "businesses" / s / "BUSINESS_PLAN.md"
    return {"ok": p.is_file(), "text": p.read_text(encoding="utf-8", errors="replace") if p.is_file() else "No BUSINESS_PLAN.md found yet. Run Sammie J delegation first."}

def get_admin_state(cfg: dict, town_ws: Path, town_db: Path, root: Path, port: int) -> dict:
    vs = villagers.get_village_state(cfg)
    bizs = orchestrator.get_businesses().get("businesses", [])
    if not bizs and (root / "apps" / "market-bets" / "index.html").is_file():
        bizs = [{"id": "market-bets", "name": "Apex Edge Markets", "building_id": "trading", "status": "ready", "app_url": "/apps/market-bets/", "agents": []}]
    audits = [audit_business(b, town_db, root) for b in bizs]
    bets = {}
    bp = root / "workspaces" / "town" / "paper_bets.json"
    if bp.is_file():
        try: bets = json.loads(bp.read_text(encoding="utf-8"))
        except Exception: pass
    return {"villagers": vs.get("villagers", []), "logs": _recent_logs(town_db, 12), "deliverables": notifications.list_deliverables(town_db)[:8], "businesses": audits, "portfolio": bets, "provider": cfg.get("town", {}).get("provider", "groq"), "model": cfg.get("town", {}).get("model", "")}

def handle_command(q: str, *, cfg: dict, town_ws: Path, town_db: Path, root_dir: Path, port: int = 4700):
    low = (q or "").lower()
    if re.search(r"\b(open|show|go to)\s+(?:the\s+)?(admin|backend|back\s*end|business\s+dashboard|ops\s+panel)\b", low):
        return {"action": "open", "target": "admin", "url": "/admin", "label": "Backend Admin Console", "answer": "Opening the Backend Admin Console, sir.", "spoken": "Opening your backend admin console, sir.", "nodes": [], "move_camera": False}, 200
    if re.search(r"\b(full[\s-]*fledged\s+business|business\s+ready|audit\s+(?:my\s+)?business|are\s+(?:my\s+|the\s+)?agents\s+working|check\s+(?:if\s+)?(?:the\s+)?agents|agent\s+logs|backend\s+status|business\s+status)\b", low):
        st = get_admin_state(cfg, town_ws, town_db, root_dir, port)
        lines = []
        for b in st["businesses"]:
            lines.append(f"• {b['name']}: {b['score']}/{b['total']} checks passed ({b['status'].upper()})")
            for c in b["checks"]: lines.append(f"   {'✅' if c['ok'] else '❌'} {c['name']}")
        working = [v["name"] for v in st["villagers"] if v.get("status") == "working"]
        conn = sum(1 for v in st["villagers"] if v.get("connected"))
        recent_err = sum(1 for l in st["logs"][:6] if "Agent error" in l.get("output", ""))
        lines.append(f"\nCrew: {conn}/6 online" + (f" (working: {', '.join(working)})" if working else " (idle, ready)") + (f" · ⚠️ {recent_err} recent error(s) in logs" if recent_err else " · Logs clean"))
        b0 = st["businesses"][0] if st["businesses"] else {}
        lnks = [{"label": "⚙ Open Admin Console", "url": "/admin"}, {"label": "🚀 Open Live App", "url": b0.get("app_url", "/apps/market-bets/")}, {"label": "🏙 Open 3D City", "url": "/city.html"}]
        ans = "\n".join(lines)
        sp = f"{b0.get('name','Your business')} passed {b0.get('score',0)} of {b0.get('total',6)} readiness checks, sir, and {conn} of 6 crew agents are online. Open the Admin Console below for full logs."
        return {"action": "chat", "answer": ans, "spoken": sp, "links": lnks, "nodes": [], "move_camera": False}, 200
    return None
