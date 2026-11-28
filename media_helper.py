import html, json, re, urllib.parse, urllib.request
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36"
def _get(url, hdrs=None, timeout=6):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9", **(hdrs or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read().decode("utf-8", "replace")
def search_images(q, limit=6, gif_only=False):
    items, seen = [], set()
    try:
        flt = "&qft=+filterui:photo-animatedgif" if gif_only else ""
        h = _get(f"https://www.bing.com/images/search?q={urllib.parse.quote_plus(q)}{flt}&form=HDRSC2")
        for m in re.findall(r'murl&quot;:&quot;(https://[^&]+?)&quot;.*?turl&quot;:&quot;(https://[^&]+?)&quot;', h, re.S):
            u, tb = html.unescape(m[0]), html.unescape(m[1])
            if u not in seen and not u.endswith(".svg"): seen.add(u); items.append({"url": u, "thumb": tb})
            if len(items) >= limit: return items
        for m in re.findall(r'murl&quot;:&quot;(https://[^&]+?)&quot;', h):
            u = html.unescape(m)
            if u not in seen and not u.endswith(".svg"): seen.add(u); items.append({"url": u, "thumb": u})
            if len(items) >= limit: return items
    except Exception: pass
    try:
        w = json.loads(_get(f"https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch={urllib.parse.quote_plus(q)}&gsrlimit=6&prop=pageimages&piprop=thumbnail&pithumbsize=500&format=json", {"User-Agent": "Jarvis/1.0"}))
        for p in (w.get("query") or {}).get("pages", {}).values():
            u = (p.get("thumbnail") or {}).get("source", "")
            if u.startswith("https://") and u not in seen: seen.add(u); items.append({"url": u, "thumb": u})
    except Exception: pass
    return items[:limit]
def search_videos(q, limit=3):
    vids, seen = [], set()
    try:
        yh = _get(f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(q)}")
        for m in re.finditer(r'"videoRenderer":\{"videoId":"([a-zA-Z0-9_-]{11})".*?"title":\{"runs":\[\{"text":"([^"]+)"', yh):
            vid, t = m.group(1), html.unescape(m.group(2))
            if vid not in seen: seen.add(vid); vids.append({"id": vid, "title": t[:90], "url": f"https://www.youtube.com/watch?v={vid}", "embed": f"https://www.youtube.com/embed/{vid}?rel=0"})
            if len(vids) >= limit: return vids
    except Exception: pass
    return vids
def search_web_links(q, is_soft=False, limit=4):
    links, seen = [], set()
    if is_soft:
        try:
            gh = json.loads(_get(f"https://api.github.com/search/repositories?q={urllib.parse.quote_plus(q)}&per_page=3", {"User-Agent": "Jarvis/1.0"}))
            for r in gh.get("items", []):
                u = r.get("html_url", "")
                if u and u not in seen: seen.add(u); links.append({"label": f"GitHub: {r.get('full_name')} (★{r.get('stargazers_count',0)})", "url": u, "desc": (r.get("description") or "")[:110]})
        except Exception: pass
    try:
        page = _get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote_plus(q)}")
        for blk in re.split(r'<div[^>]+class="[^"]*result\b[^"]*"', page)[1:]:
            if "result--ad" in blk[:120] or "ad_domain=" in blk[:400]: continue
            m = re.search(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
            if not m: continue
            h = html.unescape(m.group(1)); h = "https:" + h if h.startswith("//") else h
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(h).query)
            u = qs["uddg"][0] if qs.get("uddg") else h
            if not u.startswith("http") or "duckduckgo.com/y.js" in u or u in seen: continue
            sm = re.search(r'class="result__snippet"[^>]*>(.*?)</(?:a|div)>', blk, re.S)
            seen.add(u); links.append({"label": html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()[:60], "url": u, "desc": html.unescape(re.sub(r"<[^>]+>", "", sm.group(1) if sm else "")).strip()[:120]})
            if len(links) >= limit: break
    except Exception: pass
    return links[:limit]
def handle_media(text, cfg=None):
    low = (text or "").lower()
    if re.search(r"\b(my notes?|notes?|village|weather|send a message|market bets)\b", low): return None
    vm = re.search(r"\b(?:show(?:\s+me)?|play|watch|pull\s+up|find|get(?:\s+me)?|search(?:\s+for)?)\s+(?:a\s+|some\s+|the\s+)?(?:videos?|clips?|highlights?|trailers?|music\s+videos?)\s*(?:of|for|about|on)?\s*(.+?)$", text, re.I)
    if vm:
        t = re.sub(r"\b(in my dashboard|on my screen|here|please|right now)\b", "", vm.group(1), flags=re.I).strip(" ?!.")
        if t:
            vids = search_videos(t, 3); lnks = [{"label": f"Watch '{t}' on YouTube", "url": vids[0]["url"] if vids else f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(t)}"}]
            return {"action": "chat", "answer": f"Playing '{vids[0]['title']}' in your dashboard, sir." if vids else f"Use the link below for '{t}', sir.", "spoken": f"Pulling up a video of {t}, sir.", "videos": vids, "links": lnks, "nodes": [], "move_camera": False}, 200
    im = re.search(r"\b(?:show(?:\s+me)?|pull\s+up|find|get(?:\s+me)?|search(?:\s+for)?|give(?:\s+me)?)\s+(?:a\s+|an\s+|some\s+)?(memes?|gifs?|images?|pictures?|pics?|photos?|wallpapers?|screenshots?|diagrams?|charts?)\s*(?:of|for|about)?\s*(.+?)$", text, re.I)
    if not im:
        im2 = re.search(r"\b(?:show(?:\s+me)?|pull\s+up|find|get(?:\s+me)?)\s+(.+?)\s+(memes?|gifs?|images?|pictures?|pics?|photos?|wallpapers?)\b", text, re.I)
        if im2: kind, t = im2.group(2).lower(), im2.group(1).strip(" ?!.")
        else: kind, t = "", ""
    else: kind, t = im.group(1).lower(), im.group(2).strip(" ?!.")
    if t:
        t = re.sub(r"\b(in my dashboard|on my screen|here|please|right now)\b", "", t, flags=re.I).strip(" ?!.")
        is_gif, q_str = ("gif" in kind), (f"{t} meme" if "meme" in kind and "meme" not in t.lower() else t)
        imgs = search_images(q_str, 6, gif_only=is_gif)
        lnks = [{"label": f"More '{q_str}' Results", "url": f"https://www.bing.com/images/search?q={urllib.parse.quote_plus(q_str)}"}]
        return {"action": "chat", "answer": f"Here are {q_str} results, sir." if imgs else f"Click below for '{q_str}', sir.", "spoken": f"Pulling up {q_str}, sir.", "images": imgs, "links": lnks, "nodes": [], "move_camera": False}, 200
    dm = re.search(r"\b(?:find|look\s+up|search(?:\s+for)?|show(?:\s+me)?|get(?:\s+me)?|pull\s+up)\s+(.+?)\s*(docs?|documentation|manual|guide|software|app|tool|download|github|repo|package)\b|\b(?:docs?|documentation|software|download|github)\s+(?:for|of|on)?\s*(.+?)$", text, re.I)
    if dm:
        q_str = (dm.group(1) or dm.group(3) or "").strip(" ?!.")
        if q_str:
            is_soft = bool(re.search(r"\b(software|app|tool|download|github|repo|package)\b", low))
            full_q = f"{q_str} {'official download github' if is_soft else 'official documentation'}"
            lnks = search_web_links(full_q, is_soft=is_soft, limit=4)
            vids = search_videos(f"{q_str} tutorial", 1) if "tutorial" in low else []
            ans = f"Found verified links for {q_str}, sir:\n" + "\n".join(f"• {l['label']}: {l.get('desc','')}" for l in lnks) if lnks else f"No live links returned for '{q_str}', sir."
            return {"action": "chat", "answer": ans, "spoken": f"Here are verified links for {q_str}, sir.", "videos": vids, "links": lnks, "nodes": [], "move_camera": False}, 200
    return None
