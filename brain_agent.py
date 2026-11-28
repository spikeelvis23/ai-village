import html, json, re, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path
from core_llm import PROVIDER_URLS, extract_keys, raw_chat
import notifications, villagers

SYSTEM_BRAIN = """You are Jarvis, Spike's sharp, capable AI assistant and Mayor of My AI Village.
Talk naturally like Claude or Google AI Studio — warm on greetings ("Hello, sir..."), insightful on real questions, and proactive with your tools:
- find_places(query, place_name): when Spike asks for a restaurant, food, store, or Google Maps search. Fetches real reviews/details and pulls up a dynamic Maps + DoorDash + Reservation card on the dashboard.
- web_research(query): search the live web for any topic, trends, or business research.
- search_notes(query): check Spike's markdown notes & BLANDSHEEP CSV.
- delegate_villager(villager_id, task): assign work to sammie, malik, spike, scouty, claudy, moneybagyo, or all. Saves a reviewable Deliverable card on the dashboard.
- run_town_meeting(spot): run "townhall" or "ramen" meeting.
- schedule_item(kind, title, due_date, due_time, notes): schedule a "calendar" event or "task" reminder (YYYY-MM-DD, HH:MM 24h).
- send_phone_alert(title, message): push a notification straight to Spike's phone via ntfy.
- save_note(title, content): add a new note live to the 3D Knowledge Galaxy.

Always end with `SPOKEN:` followed by 1-2 crisp conversational sentences for voice playback."""

TOOLS_SPEC = [
    {"type": "function", "function": {"name": "find_places", "description": "Search Google Maps/web for restaurants or places, ratings, and reviews; pulls up Maps, DoorDash, and Reservation card.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}, "place_name": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "web_research", "description": "Search the live web for facts, competitors, trends, or ideas.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "search_notes", "description": "Search Spike's notes and BLANDSHEEP spreadsheet.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "delegate_villager", "description": "Assign work to a villager: sammie, malik, spike, scouty, claudy, moneybagyo, or all.", "parameters": {"type": "object", "properties": {"villager_id": {"type": "string"}, "task": {"type": "string"}}, "required": ["villager_id", "task"]}}},
    {"type": "function", "function": {"name": "run_town_meeting", "description": "Run townhall morning agenda or ramen night debrief.", "parameters": {"type": "object", "properties": {"spot": {"type": "string", "enum": ["townhall", "ramen"]}}, "required": ["spot"]}}},
    {"type": "function", "function": {"name": "schedule_item", "description": "Schedule a calendar event or daily reminder task (YYYY-MM-DD, HH:MM).", "parameters": {"type": "object", "properties": {"kind": {"type": "string", "enum": ["calendar", "task"]}, "title": {"type": "string"}, "due_date": {"type": "string"}, "due_time": {"type": "string"}, "notes": {"type": "string"}}, "required": ["title"]}}},
    {"type": "function", "function": {"name": "send_phone_alert", "description": "Send an immediate push notification to Spike's phone.", "parameters": {"type": "object", "properties": {"title": {"type": "string"}, "message": {"type": "string"}}, "required": ["title", "message"]}}},
    {"type": "function", "function": {"name": "save_note", "description": "Save a new note live into the 3D Knowledge Galaxy.", "parameters": {"type": "object", "properties": {"title": {"type": "string"}, "content": {"type": "string"}}, "required": ["title", "content"]}}},
]

def _clean_ddg_url(href: str) -> str:
    h = html.unescape(href or "")
    if h.startswith("//"): h = "https:" + h
    qs = urllib.parse.parse_qs(urllib.parse.urlparse(h).query)
    return qs["uddg"][0] if qs.get("uddg") else h

def web_research(query: str) -> str:
    results = []
    try:
        u = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote_plus(query)
        page = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/128.0"}), timeout=12).read().decode("utf-8", errors="replace")
        blocks = re.split(r'<div[^>]+class="[^"]*result\b[^"]*"', page)[1:]
        for blk in blocks:
            if "result--ad" in blk[:120] or "ad_domain=" in blk[:400]:
                continue
            m = re.search(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
            if not m:
                continue
            real_url = _clean_ddg_url(m.group(1))
            if "duckduckgo.com/y.js" in real_url:
                continue
            sm = re.search(r'class="result__snippet"[^>]*>(.*?)</(?:a|div)>', blk, re.S)
            ct = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
            cs = html.unescape(re.sub(r"<[^>]+>", "", sm.group(1) if sm else "")).strip()
            results.append(f"- {ct}: {cs} ({real_url})")
            if len(results) >= 6:
                break
    except Exception as e:
        print(f"[brain_agent] web_research failed: {e}", flush=True)
    return "\n".join(results) if results else "No live web hits found."

def run_brain(user_text: str, history: list, cfg: dict, *, load_graph_fn, read_node_fn, remember_fn, focus_engine, town_ws: Path, town_db: Path, root_dir: Path, port: int, feedback_block: str = ""):
    keys = extract_keys(cfg); t = cfg.get("town", {})
    prov = (t.get("provider") or "gemini").lower()
    model = t.get("model") or "gemini-3.5-flash-lite"
    key = keys.get(prov) or keys.get("gemini") or keys.get("openrouter") or keys.get("groq")
    if not key: return {"error": "No API key configured in Lanes."}, 400
    if not keys.get(prov):
        for alt in ("groq", "openrouter", "gemini"):
            if keys.get(alt): prov, model, key = alt, ("gemini-3.5-flash-lite" if alt == "gemini" else ("openai/gpt-oss-120b" if alt == "groq" else "openrouter/free")), keys[alt]; break

    today_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    msgs = [{"role": "system", "content": SYSTEM_BRAIN + f"\nCurrent local date/time: {today_str}." + (f"\n\n{feedback_block}" if feedback_block else "")}, *history[-8:], {"role": "user", "content": user_text}]
    matched_nodes, new_node_payload, actions_taken, workspace_card = [], None, [], None

    def exec_tool(name, args):
        nonlocal new_node_payload, workspace_card
        if name == "find_places":
            q = args.get("query", ""); pname = args.get("place_name") or q
            snips = web_research(f"{q} reviews rating address")
            eq, ep = urllib.parse.quote_plus(q), urllib.parse.quote_plus(pname)
            workspace_card = {
                "type": "places", "query": q, "place_name": pname, "reviews": snips,
                "map_embed": f"https://maps.google.com/maps?q={eq}&output=embed",
                "maps_url": f"https://www.google.com/maps/search/?api=1&query={eq}",
                "doordash_url": f"https://www.doordash.com/search/store/{ep}/",
                "opentable_url": f"https://www.opentable.com/s?term={ep}",
            }
            actions_taken.append("maps")
            return f"Pulled up Maps & Reviews for '{q}':\n{snips}"
        if name == "web_research":
            actions_taken.append(f"web:{args.get('query','')[:24]}")
            snips = web_research(args.get("query", ""))
            workspace_card = {"type": "research", "title": args.get("query", ""), "body": snips}
            return snips
        if name == "search_notes":
            q = (args.get("query") or "").lower(); terms = [w for w in re.findall(r"[a-z0-9]+", q) if len(w) > 1]
            scored = []
            for n in load_graph_fn().get("nodes", []):
                txt = read_node_fn(n).lower()
                sc = sum((5 if w in (n.get("title","") + n.get("label","")).lower() else 0) + txt.count(w) for w in terms)
                if sc > 0: scored.append((sc, n))
            picked = [n for _, n in sorted(scored, key=lambda x: x[0], reverse=True)[:4]]
            for n in picked:
                if n["id"] not in matched_nodes: matched_nodes.append(n["id"])
            csv_txt = villagers.read_blandsheep_csv(town_ws) if any(w in q for w in ("blandsheep", "csv", "excel", "drop", "sku")) else ""
            out = "\n---\n".join(f"[Node #{n['id']} {n.get('title')}]\n{read_node_fn(n)[:1200]}" for n in picked)
            if csv_txt: out += f"\n\n[BLANDSHEEP CSV]\n{csv_txt[:1400]}"
            return out or "No matching notes found."
        if name == "delegate_villager":
            vid = (args.get("villager_id") or "sammie").lower(); task = args.get("task") or user_text
            targets = list(villagers.ROLES.keys()) if vid == "all" else [vid]
            outs = []
            for tid in targets:
                res, _ = villagers.run_task(tid, task, cfg, town_ws, town_db, port=port, root_dir=root_dir)
                actions_taken.append(tid); outs.append(f"[{res.get('actor', tid)}]: {res.get('reply') or res.get('error')}")
                if res.get("deliverable_id"): workspace_card = {"type": "deliverable", "id": res["deliverable_id"], "actor": res.get("actor"), "title": task[:70], "body": res.get("reply"), "images": res.get("images", [])}
            return "\n\n".join(outs)
        if name == "run_town_meeting":
            spot = args.get("spot", "townhall"); res, _ = villagers.run_agenda(spot, cfg, town_ws, town_db, root_dir, port=port); actions_taken.append(spot)
            if res.get("deliverable_id"): workspace_card = {"type": "deliverable", "id": res["deliverable_id"], "actor": "Sammie J", "title": f"{spot} briefing", "body": res.get("reply"), "images": []}
            return res.get("reply") or res.get("error", "")
        if name == "schedule_item":
            item = notifications.add_schedule(town_db, args.get("kind", "task"), args.get("title", "Task"), args.get("due_date", ""), args.get("due_time", ""), args.get("notes", ""))
            workspace_card = {"type": "schedule", "item": item}; actions_taken.append("scheduled")
            return f"Scheduled '{item['title']}' for {item['due_date']} at {item['due_time']}. Google Calendar link ready."
        if name == "send_phone_alert":
            ok = notifications.send_ntfy(cfg.get("ntfy_topic", ""), args.get("title", "Jarvis"), args.get("message", ""))
            actions_taken.append("phone_alert" if ok else "phone_not_set")
            return "Notification sent to Spike's phone." if ok else "Phone ntfy topic is not configured yet in Settings."
        if name == "save_note":
            res, st = remember_fn(f"remember that {args.get('title','')}: {args.get('content','')}")
            if st == 200 and res.get("ok"): new_node_payload = res; actions_taken.append("saved_note"); return f"Saved node #{res['node']['id']}."
            return res.get("error", "Save failed.")
        return "Unknown tool."

    try:
        for _ in range(4):
            msg = raw_chat(PROVIDER_URLS[prov], key, model, msgs, tools=TOOLS_SPEC, prov=prov, port=port)["choices"][0]["message"]
            tcalls = msg.get("tool_calls") or []
            if not tcalls:
                full = (msg.get("content") or "").strip(); spoken = full
                if "SPOKEN:" in full: full, spoken = [x.strip() for x in full.rsplit("SPOKEN:", 1)]
                else: spoken = " ".join(re.split(r"(?<=[.!?])\s+", full.replace("\n", " "))[:2])[:220]
                history.extend([{"role": "user", "content": user_text}, {"role": "assistant", "content": full}])
                if len(history) > 16: del history[:-16]
                return {"action": "remember" if new_node_payload else "chat", "answer": full, "spoken": spoken, "nodes": matched_nodes, "move_camera": 1 <= len(matched_nodes) <= 3, "actions": actions_taken, "workspace_card": workspace_card, "model": f"{prov}:{model}", **({"node": new_node_payload["node"], "links": new_node_payload["links"], "anchor_id": new_node_payload["anchor_id"]} if new_node_payload else {})}, 200
            msgs.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": tcalls})
            for tc in tcalls:
                targs = json.loads(tc["function"].get("arguments") or "{}")
                msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": str(exec_tool(tc["function"]["name"], targs))[:3500]})
        return {"answer": "Completed those steps, sir.", "spoken": "Completed those steps, sir.", "nodes": matched_nodes, "workspace_card": workspace_card, "actions": actions_taken}, 200
    except Exception as e:
        return {"error": str(e), "answer": str(e), "spoken": "I encountered an error, sir.", "workspace_card": workspace_card}, 502
