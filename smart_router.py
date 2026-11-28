import json, re, urllib.parse
from core_llm import call_stacked
import media_helper

HINT_RE = re.compile(r"\b(memes?|gifs?|pics?|photos?|images?|videos?|clips?|watch|trailers?|tutorials?|software|apps?|tools?|downloads?|docs?|documentation|manual|guide|github|repos?|websites?|recommend|best\s+\w+\s+for)\b", re.I)

def route(q: str, cfg: dict):
    low = (q or "").lower().strip()
    if not low or not HINT_RE.search(low):
        return None
    if re.search(r"\b(my notes?|notes?|village|blandsheep|weather|send a message|market bets|open\s+city|open\s+airport|focus)\b", low):
        return None
    sys_p = (
        "Classify the user's request into ONE JSON object with keys 'kind' and 'query'. "
        "Allowed kind values: 'image', 'gif', 'video', 'docs', 'software', 'chat'. "
        "Use 'gif' for animated gifs/reactions, 'image' for pictures/memes/photos/wallpapers, "
        "'video' for videos/clips/tutorials/highlights, 'docs' for official docs/guides, "
        "'software' for apps/tools/downloads/github repos, 'chat' for normal conversation. "
        "Return ONLY JSON: {\"kind\":\"...\",\"query\":\"short clean search terms\"}"
    )
    try:
        raw, _ = call_stacked(cfg, [{"role": "system", "content": sys_p}, {"role": "user", "content": q}], pref_prov="groq", pref_model="openai/gpt-oss-20b", allow_fallback=True)
        m = re.search(r"\{.*\}", raw, re.S)
        if not m: return None
        d = json.loads(m.group(0))
        kind, query = (d.get("kind") or "chat").lower(), (d.get("query") or "").strip()
        if not query or kind == "chat": return None
        if kind in ("image", "gif"):
            qs = f"{query} meme" if ("meme" in low and "meme" not in query.lower()) else query
            imgs = media_helper.search_images(qs, 6, gif_only=(kind == "gif"))
            lnks = [{"label": f"More '{qs}' Results", "url": f"https://www.bing.com/images/search?q={urllib.parse.quote_plus(qs)}"}]
            return {"action": "chat", "answer": f"Here are {qs} results, sir." if imgs else f"Click below for '{qs}', sir.", "spoken": f"Pulling up {qs}, sir.", "images": imgs, "links": lnks, "nodes": [], "move_camera": False}, 200
        if kind == "video":
            vids = media_helper.search_videos(query, 3)
            lnks = [{"label": f"Watch '{query}' on YouTube", "url": vids[0]["url"] if vids else f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(query)}"}]
            return {"action": "chat", "answer": f"Playing '{vids[0]['title']}' in your dashboard, sir." if vids else f"Use the link below for '{query}', sir.", "spoken": f"Pulling up a video of {query}, sir.", "videos": vids, "links": lnks, "nodes": [], "move_camera": False}, 200
        if kind in ("docs", "software"):
            is_soft = (kind == "software")
            lnks = media_helper.search_web_links(f"{query} {'official download github' if is_soft else 'official documentation'}", is_soft=is_soft, limit=4)
            ans = f"Verified links for {query}, sir:\n" + "\n".join(f"• {l['label']}: {l.get('desc','')}" for l in lnks) if lnks else f"No verified links found for '{query}', sir."
            return {"action": "chat", "answer": ans, "spoken": f"Here are verified links for {query}, sir.", "links": lnks, "nodes": [], "move_camera": False}, 200
    except Exception as e:
        print(f"[smart_router] fallback: {e}", flush=True)
    return None
