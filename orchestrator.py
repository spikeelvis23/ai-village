import concurrent.futures
import json
import re
import sqlite3
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from core_llm import call_stacked
import app_builder, brain_agent
import notifications
import skills_index
import villagers

ROOT = Path(__file__).resolve().parent
BUSINESSES_PATH = ROOT / "workspaces" / "town" / "businesses.json"
BETS_PATH = ROOT / "workspaces" / "town" / "paper_bets.json"
_LOCK = threading.Lock()


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _load_skill(name: str, max_words: int = 450) -> str:
    p = Path.home() / ".claude" / "skills" / name / "SKILL.md"
    if not p.is_file():
        return ""
    try:
        txt = p.read_text(encoding="utf-8", errors="replace")
        txt = re.sub(r"^---\n.*?\n---\n?", "", txt, flags=re.S)
        return " ".join(txt.split()[:max_words])
    except Exception:
        return ""


def get_businesses() -> dict:
    data = _load_json(BUSINESSES_PATH, {"businesses": []})
    if not isinstance(data, dict) or "businesses" not in data:
        return {"businesses": []}
    return data


def _slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (name or "venture").lower()).strip("-")[:32] or "venture"


def run_business_build(goal: str, cfg: dict, town_ws: Path, town_db: Path, root_dir: Path, port: int = 4700):
    slug = "market-bets" if re.search(r"\b(market|bet|trade|trading|odds|polymarket)\b", goal, re.I) else _slugify(goal[:30])
    out_dir = root_dir / "workspaces" / "town" / "businesses" / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    # Live benchmark snippets for Scouty (legal public feature & API research)
    web_snips = ""
    try:
        web_snips = brain_agent.web_research("Polymarket Kalshi TradingView prediction market analytics features public API")
    except Exception:
        web_snips = ""

    trade_sk = _load_skill("trade-quick", 380) or _load_skill("trade", 380)
    risk_sk = _load_skill("trade-risk", 380)
    ads_sk = _load_skill("ads-quick", 320) or _load_skill("ads-strategy", 320)

    def _ask(vid: str, task_prompt: str, extra_skill: str = ""):
        role = villagers.ROLES[vid]
        sys_p = role["sys"] + (f"\n\nSKILL GUIDE:\n{extra_skill}" if extra_skill else "")
        try:
            reply, lane = call_stacked(
                cfg,
                [{"role": "system", "content": sys_p}, {"role": "user", "content": task_prompt}],
                pref_prov="groq",
                pref_model="openai/gpt-oss-120b",
                cwd=str(town_ws),
                port=port,
            )
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with sqlite3.connect(town_db) as c:
                c.execute("INSERT INTO town_logs VALUES (NULL,?,?,?,?,?,?)", (ts, role["name"], lane, task_prompt[:140], reply, "ok"))
            return role["name"], reply, lane
        except Exception as e:
            return role["name"], f"(Agent error: {e})", "error"

    jobs = {
        "scouty": (
            f"Benchmark top public market-betting & trading platforms (Polymarket, Kalshi, TradingView) for Spike's goal: {goal}\n"
            f"List the top 6 must-have features, public free data APIs, and what gives an analytical edge (no private code copying).\n"
            f"LIVE WEB BENCHMARKS:\n{web_snips[:1500]}",
            trade_sk,
        ),
        "moneybagyo": (
            f"Write the Business Plan & Risk Model for Spike's goal: {goal}\n"
            f"Include: 1) Value Prop & Target User, 2) Monetization & $0-stack operating budget, "
            f"3) Bankroll & Half-Kelly risk rules, 4) Paper-trading milestones before real capital.",
            risk_sk,
        ),
        "claudy": (
            f"Scope the technical architecture and scoring formulas for the local app at /apps/{slug}/ for: {goal}\n"
            f"Cover live public data endpoints, edge calculation, paper-bet ledger, and next V2 upgrades.",
            trade_sk,
        ),
        "spike": (
            f"Create the Brand Name, positioning hook, 3 core UI/UX moments, and launch checklist for: {goal}",
            ads_sk,
        ),
    }

    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(_ask, vid, p, sk): vid for vid, (p, sk) in jobs.items()}
        for fut in concurrent.futures.as_completed(futs):
            vid = futs[fut]
            results[vid] = fut.result()

    # Sammie J aggregates everything into a full Business Plan
    compiled = "\n\n".join(
        f"### {results[k][0]} ({k})\n{results[k][1]}"
        for k in ("scouty", "moneybagyo", "claudy", "spike")
        if k in results
    )
    _, sammie_plan, lane = _ask(
        "sammie",
        f"Spike gave you this master goal: {goal}\n\n"
        f"Aggregate your crew's work below into ONE cohesive, actionable Business Plan & Delegation Report "
        f"(Executive Summary, Product & Reverse-Engineered Feature Spec, Revenue & Risk Rules, Hired Roles Needed, and Next Launch Steps):\n\n{compiled[:6000]}",
    )

    full_doc = f"# Business Plan: {slug}\nGenerated: {datetime.now().isoformat()}\nGoal: {goal}\n\n## Sammie J — Master Plan\n{sammie_plan}\n\n---\n\n{compiled}\n"
    (out_dir / "BUSINESS_PLAN.md").write_text(full_doc, encoding="utf-8")

    # Register/update business entry (stays 'building' until launched or staffed)
    reg = get_businesses()
    existing = next((b for b in reg["businesses"] if b.get("id") == slug), None)
    app_url = f"/apps/{slug}/" if (root_dir / "apps" / slug / "index.html").is_file() else app_builder.generate_app(slug, goal, sammie_plan, cfg)
    entry = existing or {
        "id": slug,
        "name": "Apex Edge Markets" if slug == "market-bets" else slug.replace("-", " ").title(),
        "building_id": "trading" if slug == "market-bets" else f"biz-{slug}",
        "status": "ready",
        "app_url": app_url,
        "goal": goal[:200],
        "agents": [],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    entry["app_url"] = app_url
    entry["plan_path"] = str((out_dir / "BUSINESS_PLAN.md").relative_to(root_dir))
    if not existing:
        reg["businesses"].append(entry)
    _save_json(BUSINESSES_PATH, reg)

    deliv_id = notifications.save_deliverable(
        town_db, "Sammie J", f"Business Plan & Build: {entry['name']}", "report", sammie_plan[:160], full_doc, []
    )
    app_note = f"\n\nLive App Ready (Paper-Trading Mode): http://localhost:{port}{app_url}" if app_url else ""
    answer = f"Sammie J delegated to Scouty, Moneybagyo, Claudy B, and SpikeDaDon and compiled the full Business Plan for {entry['name']}.\n\n{sammie_plan[:1400]}{app_note}\n\nNext: say \"Hire agents for {entry['name']}\" to have our Recruiter staff the building."
    spoken = f"Sammie J and the crew have compiled the full business plan for {entry['name']}, sir. Your market bets app is live in paper trading mode. Say hire agents when you're ready to staff the building."
    return {
        "action": "villager",
        "actor": "Sammie J",
        "lane": lane,
        "deliverable_id": deliv_id,
        "answer": answer,
        "spoken": spoken,
        "links": [{"label": "🚀 Open Live App", "url": app_url}, {"label": "📦 Download Business + App (.zip)", "url": f"/api/export/{slug}.zip"}],
        "nodes": [],
        "move_camera": False,
    }, 200


def recruit_for_business(goal: str, cfg: dict, town_ws: Path, town_db: Path, port: int = 4700):
    reg = get_businesses()
    biz = reg["businesses"][-1] if reg["businesses"] else {
        "id": "market-bets",
        "name": "Apex Edge Markets",
        "building_id": "trading",
        "status": "live",
        "app_url": "/apps/market-bets/",
        "agents": [],
    }
    if not reg["businesses"]:
        reg["businesses"].append(biz)

    rec_sk = _load_skill("recruit-job", 350) + "\n\n" + _load_skill("recruit-onboard", 300)
    prompt = (
        f"You are the Village Recruiter. Hire 3 specialized AI agents to operate '{biz['name']}' inside building '{biz['building_id']}'.\n"
        f"Request: {goal}\n"
        "Return ONLY valid JSON array of 3 objects with keys: id (lowercase slug), name, role, specialty, system_prompt, accent_color (hex like #00d9f5)."
    )
    raw, lane = call_stacked(
        cfg,
        [{"role": "system", "content": "You are an expert AI talent recruiter.\n" + rec_sk}, {"role": "user", "content": prompt}],
        pref_prov="groq",
        pref_model="openai/gpt-oss-120b",
        cwd=str(town_ws),
        port=port,
    )
    hired = []
    try:
        m = re.search(r"\[.*\]", raw, re.S)
        if m:
            hired = json.loads(m.group(0))
    except Exception:
        hired = []
    if not hired:
        hired = [
            {"id": "quant-edge", "name": "Kira Quant", "role": "Odds & Edge Analyst", "specialty": "Probability mispricing & Kelly sizing", "system_prompt": "You analyze market odds, implied probabilities, and statistical edge.", "accent_color": "#00d9f5"},
            {"id": "feed-scout", "name": "Vex Signal", "role": "Market Feed Scout", "specialty": "Live Polymarket & crypto catalysts", "system_prompt": "You track live market volume, news catalysts, and sentiment shifts.", "accent_color": "#7fd06a"},
            {"id": "risk-guard", "name": "Baron Risk", "role": "Risk & Bankroll Officer", "specialty": "Drawdown limits & paper-trade audits", "system_prompt": "You enforce strict bankroll caps and stop over-leveraged bets.", "accent_color": "#e2c27f"},
        ]

    biz["agents"] = hired[:4]
    biz["status"] = "live"
    _save_json(BUSINESSES_PATH, reg)

    summary = "\n".join(f"- {a.get('name')} — {a.get('role')} ({a.get('specialty', '')})" for a in biz["agents"])
    notifications.save_deliverable(town_db, "Recruiter", f"Hired {len(biz['agents'])} Agents for {biz['name']}", "report", summary[:160], summary, [])
    return {
        "action": "chat",
        "answer": f"Recruiter staffed {biz['name']} ({biz['building_id']}) and marked the business LIVE:\n\n{summary}",
        "spoken": f"Recruiter has hired {len(biz['agents'])} specialist agents for {biz['name']} and marked the business live, sir.",
        "nodes": [],
        "move_camera": False,
    }, 200


def fetch_market_data() -> dict:
    markets = []
    try:
        req = urllib.request.Request(
            "https://gamma-api.polymarket.com/markets?active=true&closed=false&limit=14&order=volume24hr&ascending=false",
            headers={"User-Agent": "JarvisMarketBets/1.0"},
        )
        with urllib.request.urlopen(req, timeout=6) as r:
            rows = json.loads(r.read().decode("utf-8"))
        for row in rows:
            prices = row.get("outcomePrices")
            if isinstance(prices, str):
                try:
                    prices = json.loads(prices)
                except Exception:
                    prices = []
            yes_p = float(prices[0]) if prices and len(prices) > 0 else 0.5
            no_p = float(prices[1]) if prices and len(prices) > 1 else round(1.0 - yes_p, 3)
            markets.append({
                "id": str(row.get("id", "")),
                "question": row.get("question") or "Market",
                "yes_prob": round(yes_p * 100, 1),
                "no_prob": round(no_p * 100, 1),
                "volume24h": round(float(row.get("volume24hr") or 0), 0),
                "slug": row.get("slug") or "",
            })
    except Exception:
        pass

    crypto = {}
    try:
        req2 = urllib.request.Request(
            "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum,solana&vs_currencies=usd&include_24hr_change=true",
            headers={"User-Agent": "JarvisMarketBets/1.0"},
        )
        with urllib.request.urlopen(req2, timeout=6) as r:
            crypto = json.loads(r.read().decode("utf-8"))
    except Exception:
        pass

    bets = _load_json(BETS_PATH, {"bankroll": 1000.0, "bets": []})
    return {"markets": markets, "crypto": crypto, "portfolio": bets}


def place_paper_bet(body: dict) -> dict:
    data = _load_json(BETS_PATH, {"bankroll": 1000.0, "bets": []})
    stake = max(1.0, min(float(body.get("stake") or 25.0), float(data.get("bankroll", 1000.0))))
    bet = {
        "id": int(time.time() * 1000),
        "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "market": (body.get("market") or "Market").strip()[:120],
        "side": (body.get("side") or "YES").upper(),
        "prob": float(body.get("prob") or 50.0),
        "stake": round(stake, 2),
        "status": "OPEN (PAPER)",
    }
    data["bankroll"] = round(float(data.get("bankroll", 1000.0)) - stake, 2)
    data.setdefault("bets", []).insert(0, bet)
    _save_json(BETS_PATH, data)
    return {"ok": True, "portfolio": data}


def analyze_market(payload, cfg: dict) -> dict:
    if isinstance(payload, dict):
        market = (payload.get("market") or payload.get("query") or "").strip()
        mp = float(payload.get("market_prob") or 50.0)
        tp = float(payload.get("true_prob") or mp)
        bankroll = float(payload.get("bankroll") or 1000.0)
    else:
        market, mp, tp, bankroll = str(payload or "").strip(), 50.0, 50.0, 1000.0
    if not market:
        return {"ok": False, "error": "Select a market or type a question first."}
    mp = max(2.0, min(98.0, mp)) / 100.0
    tp = max(2.0, min(98.0, tp)) / 100.0
    side = "YES" if tp >= mp else "NO"
    p = tp if side == "YES" else (1.0 - tp)
    price = mp if side == "YES" else (1.0 - mp)
    dec_odds = 1.0 / price
    b = (1.0 - price) / price
    edge_pct = round((p - price) * 100.0, 1)
    ev_roi_pct = round((p * dec_odds - 1.0) * 100.0, 1)
    full_kelly = max(0.0, (b * p - (1.0 - p)) / b)
    half_kelly_pct = round(min(10.0, full_kelly * 50.0), 1)
    stake = round(bankroll * (half_kelly_pct / 100.0), 2)
    verdict = f"LEAN {side}" if edge_pct >= 4.0 else "PASS (Edge < 4%)"
    news = ""
    try: news = brain_agent.web_research(market[:90])[:1400]
    except Exception: pass
    sk = _load_skill("trade-analyze", 300) or _load_skill("trade-quick", 300)
    math_block = (
        f"VERIFIED MATH (DO NOT RECALCULATE OR CONTRADICT):\n"
        f"- Market: {market}\n- Market Implied YES: {round(mp*100,1)}% | User True Est YES: {round(tp*100,1)}%\n"
        f"- Best Side: {side} at {round(price*100,1)}c (Decimal Odds {round(dec_odds,2)}x)\n"
        f"- Verified Edge: +{edge_pct}% | Expected ROI per $1: {ev_roi_pct:+.1f}%\n"
        f"- Half-Kelly Cap (<=10%): {half_kelly_pct}% of ${bankroll:.2f} = ${stake:.2f}\n"
        f"- Filter Verdict: {verdict}"
    )
    sys_p = (
        "You are Kira Quant, a sharp market analyst. Use ONLY the VERIFIED MATH and LIVE WEB NEWS provided. "
        "NEVER use LaTeX (\\frac, \\[, $), NEVER use markdown pipe tables, and NEVER invent fake examples or redo the math. "
        "Output clean plain-text sections: 1) VERDICT & VERIFIED NUMBERS, 2) LIVE CATALYSTS (bull & bear from the news), 3) KEY RISK / WHAT INVALIDATES THIS. Keep under 180 words. End with: Research only, not financial advice."
    )
    ans, lane = call_stacked(cfg, [{"role": "system", "content": sys_p + "\n" + sk}, {"role": "user", "content": f"{math_block}\n\nLIVE WEB NEWS:\n{news or 'No live news hits; note that live data is needed.'}"}], pref_prov="groq", pref_model="openai/gpt-oss-120b")
    ans = re.sub(r"(\*\*|##+|`)", "", ans).strip()
    return {"ok": True, "analysis": ans, "lane": lane}

def handle_command(q: str, *, cfg: dict, town_ws: Path, town_db: Path, root_dir: Path, port: int = 4700):
    low = (q or "").lower()
    if re.search(r"\b(recruit|recruiter|hire\s+agents?|staff\s+(?:the\s+)?(?:building|tower|business))\b", low):
        return recruit_for_business(q, cfg, town_ws, town_db, port=port)

    if re.search(r"\b(open|launch|show)\s+(?:the\s+)?(market\s*bets?|apex\s*edge|trading\s*app)\b", low):
        return {
            "action": "open",
            "target": "market-bets",
            "url": "/apps/market-bets/",
            "label": "Apex Edge Market Bets",
            "answer": "Opening Apex Edge Market Bets (Paper-Trading Mode), sir.",
            "spoken": "Opening your market bets app, sir.",
            "nodes": [],
            "move_camera": False,
        }, 200

    wants_build = bool(re.search(r"\b(delegate|orchestrate|business\s+plan|build\s+(?:an?\s+)?app|reverse\s+engineer|market\s+bets?)\b", low))
    has_team = bool(re.search(r"\b(sammie|agents?|crew|team|trade\s+skills?)\b", low))
    if wants_build and has_team:
        return run_business_build(q, cfg, town_ws, town_db, root_dir, port=port)

    return None
