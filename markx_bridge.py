import media_helper
import html
import json
import re
import shutil
import subprocess
import threading
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MEMORY_PATH = ROOT / "workspaces" / "town" / "markx_memory.json"
_LOCK = threading.Lock()
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"


def _empty_memory() -> dict:
    return {"identity": {}, "preferences": {}, "relationships": {}, "emotional_state": {}}


def load_memory() -> dict:
    if not MEMORY_PATH.exists():
        return _empty_memory()
    with _LOCK:
        try:
            data = json.loads(MEMORY_PATH.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else _empty_memory()
        except Exception:
            return _empty_memory()


def save_memory(memory: dict) -> None:
    if not isinstance(memory, dict):
        return
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        MEMORY_PATH.write_text(json.dumps(memory, indent=2, ensure_ascii=False), encoding="utf-8")


def update_memory(category: str, key: str, value: str) -> None:
    val = (value or "").strip()
    if not val:
        return
    mem = load_memory()
    mem.setdefault(category, {})[key] = {"value": val}
    save_memory(mem)


def extract_and_save_memory(text: str) -> None:
    q = (text or "").strip()
    if not q:
        return
    patterns = [
        ("identity", "name", r"\bmy name is\s+([A-Z]?[a-zA-Z0-9_-]{2,24})\b"),
        ("identity", "name", r"\bcall me\s+([A-Z]?[a-zA-Z0-9_-]{2,24})\b"),
        ("identity", "city", r"\bi (?:live in|am from|'m from)\s+([a-zA-Z .'-]{2,40})"),
        ("preferences", "favorite_color", r"\bmy favorite color is\s+([a-zA-Z ]{2,25})"),
        ("preferences", "favorite_food", r"\bmy favorite food is\s+([a-zA-Z ,'-]{2,40})"),
        ("preferences", "favorite_music", r"\bmy favorite (?:music|song|artist) is\s+([a-zA-Z0-9 ,'-]{2,40})"),
    ]
    for cat, key, pat in patterns:
        m = re.search(pat, q, re.I)
        if m:
            val = m.group(1).strip(" .,!?;:")
            if val and val.lower() not in {"not", "what", "who", "here", "there"}:
                update_memory(cat, key, val)


def memory_prompt_block() -> str:
    mem = load_memory()
    lines = []
    for cat in ("identity", "preferences", "relationships", "emotional_state"):
        sec = mem.get(cat, {})
        if isinstance(sec, dict):
            for k, v in sec.items():
                val = v.get("value") if isinstance(v, dict) else v
                if val:
                    lines.append(f"- {cat}.{k}: {val}")
    return ("USER MEMORY:\n" + "\n".join(lines)) if lines else ""


class TemporaryMemory:
    def __init__(self):
        self.reset()

    def reset(self):
        self.pending_intent = None
        self.parameters = {}
        self.current_question = None
        self.awaiting_confirm = False

    def has_active_flow(self) -> bool:
        return bool(self.current_question or self.awaiting_confirm)


TEMP_MEMORY = TemporaryMemory()

APP_URLS = {
    "youtube": "https://www.youtube.com",
    "whatsapp": "https://web.whatsapp.com",
    "telegram": "https://web.telegram.org",
    "gmail": "https://mail.google.com",
    "email": "https://mail.google.com",
    "mail": "https://mail.google.com",
    "google": "https://www.google.com",
    "spotify": "https://open.spotify.com",
    "discord": "https://discord.com/app",
    "instagram": "https://www.instagram.com",
    "tiktok": "https://www.tiktok.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
    "claude": "https://claude.ai",
    "calendar": "https://calendar.google.com",
    "google calendar": "https://calendar.google.com",
    "drive": "https://drive.google.com",
    "google drive": "https://drive.google.com",
    "docs": "https://docs.google.com",
    "google docs": "https://docs.google.com",
    "maps": "https://maps.google.com",
    "google maps": "https://maps.google.com",
    "reddit": "https://www.reddit.com",
    "x": "https://x.com",
    "twitter": "https://x.com",
}

LOCAL_BINS = {
    "calculator": ["gnome-calculator", "galculator", "kcalc"],
    "terminal": ["x-terminal-emulator", "gnome-terminal", "xfce4-terminal"],
}

WMO_CODES = {
    0: "clear skies", 1: "mostly clear", 2: "partly cloudy", 3: "overcast",
    45: "foggy", 48: "foggy", 51: "light drizzle", 53: "moderate drizzle",
    55: "heavy drizzle", 61: "light rain", 63: "moderate rain", 65: "heavy rain",
    71: "light snow", 73: "moderate snow", 75: "heavy snow", 80: "rain showers",
    81: "rain showers", 82: "heavy rain showers", 95: "thunderstorms",
}

NOTE_TOPIC_RE = re.compile(
    r"\b(my notes?|notes?|roadmap|village|blandsheep|directplate|focus|character\s+sheet|what did i write|in my files|sammie|malik|claudy|scouty|moneybagyo|spikedadon)\b",
    re.I,
)


def _http_get(url: str, headers=None, timeout=6) -> str:
    hdrs = {"User-Agent": UA, **(headers or {})}
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def _open_url_safe(url: str) -> bool:
    try:
        if shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        return webbrowser.open(url)
    except Exception:
        return False


def _reply(answer: str, spoken: str | None = None, images=None):
    out = {
        "action": "chat",
        "answer": answer,
        "spoken": spoken or answer,
        "nodes": [],
        "move_camera": False,
    }
    if images:
        out["images"] = images
    return out, 200


def _search_images(query: str, limit: int = 6) -> list[str]:
    urls = []
    try:
        page = _http_get(f"https://duckduckgo.com/?q={urllib.parse.quote(query)}&iax=images&ia=images", timeout=5)
        m = re.search(r'vqd=["\']?([0-9-]+)["\']?', page)
        if m:
            api = f"https://duckduckgo.com/i.js?l=us-en&o=json&q={urllib.parse.quote(query)}&vqd={m.group(1)}&f=,,,&p=1"
            raw = _http_get(api, headers={"Referer": "https://duckduckgo.com/"}, timeout=5)
            data = json.loads(raw)
            for item in data.get("results", []):
                u = item.get("thumbnail") or item.get("image") or ""
                if u.startswith("https://") and u not in urls:
                    urls.append(u)
                if len(urls) >= limit:
                    return urls
    except Exception:
        pass

    try:
        wiki = json.loads(_http_get(
            f"https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch={urllib.parse.quote(query)}"
            "&gsrlimit=6&prop=pageimages&piprop=thumbnail&pithumbsize=480&format=json",
            headers={"User-Agent": "JarvisMarkX/1.0"},
            timeout=5,
        ))
        for p in (wiki.get("query") or {}).get("pages", {}).values():
            u = (p.get("thumbnail") or {}).get("source", "")
            if u.startswith("https://") and u not in urls:
                urls.append(u)
            if len(urls) >= limit:
                return urls
    except Exception:
        pass

    try:
        com = json.loads(_http_get(
            f"https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6"
            f"&gsrsearch={urllib.parse.quote(query)}&gsrlimit=8&prop=imageinfo&iiprop=url|mime&iiurlwidth=480&format=json",
            headers={"User-Agent": "JarvisMarkX/1.0"},
            timeout=5,
        ))
        for p in (com.get("query") or {}).get("pages", {}).values():
            for ii in p.get("imageinfo") or []:
                mime = ii.get("mime", "")
                u = ii.get("thumburl") or ii.get("url") or ""
                if u.startswith("https://") and "svg" not in mime and u not in urls:
                    urls.append(u)
                if len(urls) >= limit:
                    return urls
    except Exception:
        pass

    return urls[:limit]


def _fast_web_lookup(query: str, original_q: str, cfg: dict | None = None) -> str:
    snippets = []
    try:
        ia = json.loads(_http_get(
            f"https://api.duckduckgo.com/?q={urllib.parse.quote(query)}&format=json&no_html=1&skip_disambig=1",
            timeout=4,
        ))
        if ia.get("AbstractText"):
            snippets.append(ia["AbstractText"])
        for rt in (ia.get("RelatedTopics") or [])[:3]:
            if isinstance(rt, dict) and rt.get("Text"):
                snippets.append(rt["Text"])
    except Exception:
        pass

    try:
        raw_html = _http_get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}", timeout=5)
        for m in re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', raw_html, re.S)[:5]:
            txt = html.unescape(re.sub(r"<[^>]+>", "", m)).strip()
            if txt:
                snippets.append(txt)
    except Exception:
        pass

    if len(snippets) < 2:
        try:
            ws = json.loads(_http_get(
                f"https://en.wikipedia.org/w/api.php?action=opensearch&search={urllib.parse.quote(query)}&limit=2&format=json",
                headers={"User-Agent": "JarvisMarkX/1.0"},
                timeout=4,
            ))
            if len(ws) >= 2 and ws[1]:
                sum_json = json.loads(_http_get(
                    f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(ws[1][0])}",
                    headers={"User-Agent": "JarvisMarkX/1.0"},
                    timeout=4,
                ))
                if sum_json.get("extract"):
                    snippets.append(sum_json["extract"][:600])
        except Exception:
            pass

    if not cfg:
        return snippets[0][:350] if snippets else ""

    mem = memory_prompt_block()
    context = ("\n- ".join(snippets[:5])) if snippets else "No web snippets returned; answer directly from general knowledge."
    try:
        import core_llm
        ans, _ = core_llm.call_stacked(
            cfg,
            [
                {
                    "role": "system",
                    "content": (
                        "You are J.A.R.V.I.S., a fast, witty British AI assistant. "
                        "Answer the user's question directly and accurately in 1 to 3 smooth spoken sentences using the live web results below (or your general knowledge if needed). "
                        "Never mention 'notes' or claim you cannot look things up. No numbered lists."
                    ),
                },
                {
                    "role": "user",
                    "content": f"{mem + chr(10) + chr(10) if mem else ''}Question: {original_q}\n\nLive web results:\n- {context}",
                },
            ],
            allow_fallback=True,
        )
        return ans
    except Exception:
        return snippets[0][:350] if snippets else ""


def _fetch_weather(city: str) -> str:
    geo = json.loads(_http_get(
        f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&language=en&format=json",
        timeout=6,
    ))
    results = geo.get("results") or []
    if not results:
        return f"I couldn't locate '{city}' on the weather map, sir."
    place = results[0]
    lat, lon = place["latitude"], place["longitude"]
    label = f"{place.get('name', city)}, {place.get('admin1') or place.get('country', '')}".strip(", ")
    wx = json.loads(_http_get(
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m"
        "&daily=temperature_2m_max,temperature_2m_min&temperature_unit=fahrenheit"
        "&wind_speed_unit=mph&timezone=auto&forecast_days=2",
        timeout=6,
    ))
    cur = wx.get("current", {})
    daily = wx.get("daily", {})
    temp = round(cur.get("temperature_2m", 0))
    feels = round(cur.get("apparent_temperature", temp))
    wind = round(cur.get("wind_speed_10m", 0))
    cond = WMO_CODES.get(cur.get("weather_code", -1), "mixed conditions")
    hi = round((daily.get("temperature_2m_max") or [temp])[0])
    lo = round((daily.get("temperature_2m_min") or [temp])[0])
    return (
        f"It is currently {temp}°F (feels like {feels}°F) with {cond} in {label}, sir — "
        f"today's high is {hi}°F, low {lo}°F, winds around {wind} mph."
    )


def _advance_send_message():
    for field, prompt in (
        ("receiver", "Who should I send the message to, sir?"),
        ("message_text", "What should the message say, sir?"),
        ("platform", "Which platform should I open, sir — WhatsApp, Telegram, or Email?"),
    ):
        if not TEMP_MEMORY.parameters.get(field):
            TEMP_MEMORY.current_question = field
            return _reply(prompt)
    TEMP_MEMORY.current_question = None
    TEMP_MEMORY.awaiting_confirm = True
    r, p, m = TEMP_MEMORY.parameters["receiver"], TEMP_MEMORY.parameters["platform"], TEMP_MEMORY.parameters["message_text"]
    return _reply(
        f"Ready to open {p} for {r} with: \"{m}\". Say \"yes\" to open it, or \"cancel\".",
        f"Ready to open {p} for {r}, sir. Say yes to open it, or cancel.",
    )


def _execute_send_message():
    r = TEMP_MEMORY.parameters.get("receiver", "").strip()
    m = TEMP_MEMORY.parameters.get("message_text", "").strip()
    p = (TEMP_MEMORY.parameters.get("platform") or "WhatsApp").strip().lower()
    TEMP_MEMORY.reset()
    if "telegram" in p:
        _open_url_safe("https://web.telegram.org/")
        return _reply(f"Opened Telegram Web for {r}, sir. Paste or send: \"{m}\"")
    if "mail" in p or "email" in p:
        _open_url_safe(f"https://mail.google.com/mail/?view=cm&su={urllib.parse.quote('Message for ' + r)}&body={urllib.parse.quote(m)}")
        return _reply(f"Opened a Gmail draft for {r}, sir.")
    _open_url_safe(f"https://api.whatsapp.com/send?text={urllib.parse.quote(m)}")
    return _reply(f"Opened WhatsApp with your message for {r}, sir. Pick {r} in WhatsApp and hit Send.")


def handle_pending(q: str):
    if not TEMP_MEMORY.has_active_flow():
        return None
    low = (q or "").strip().lower()
    if re.search(r"\b(cancel|never ?mind|abort|stop|scratch that)\b", low):
        TEMP_MEMORY.reset()
        return _reply("Message cancelled, sir.")
    if TEMP_MEMORY.awaiting_confirm:
        if re.search(r"\b(yes|yeah|yep|confirm|send|open|go ahead|do it|proceed)\b", low):
            return _execute_send_message()
        TEMP_MEMORY.reset()
        return _reply("Standing down, sir. Message not opened.")
    field = TEMP_MEMORY.current_question
    if field:
        TEMP_MEMORY.parameters[field] = q.strip()
        TEMP_MEMORY.current_question = None
        return _advance_send_message()
    return None


def handle_intent(q: str, cfg: dict | None = None):
    text = (q or "").strip()
    low = text.lower()
    extract_and_save_memory(text)
    _mh = media_helper.handle_media(text)
    if _mh: return _mh

    # 1. Image search for dashboard display
    im = re.match(
        r"^(?:(?:hey|ok|okay)\s+)?(?:jarvis\s+)?(?:please\s+)?(?:can you\s+)?(?:show(?:\s+me)?|pull\s+up|find|get(?:\s+me)?|search(?:\s+for)?)\s+(?:some\s+|an?\s+)?(?:images?|pictures?|pics?|photos?)\s+(?:of|for|about)\s+(.+?)\s*[.?!]*$",
        text,
        re.I,
    )
    if im:
        topic = im.group(1).strip()
        imgs = _search_images(topic, limit=6)
        if imgs:
            return _reply(
                f"Here are images of {topic}, sir (click any to open full size).",
                f"Pulling up images of {topic}, sir.",
                images=imgs,
            )
        return _reply(f"I couldn't fetch clean images for '{topic}' just now, sir.")

    # 2. Memory recall
    if re.search(r"\b(what do you remember about me|what is my name|who am i|show mark x memory)\b", low):
        blk = memory_prompt_block()
        return _reply(blk or "I haven't stored any personal facts yet, sir. Tell me your name, city, or favorites anytime.",
                      "Here is what I remember about you, sir." if blk else None)

    # 3. Weather report
    wm = re.search(r"\bweather(?:\s+report|\s+forecast)?(?:\s+(?:in|for|at)\s+([a-zA-Z .'-]{2,40}))?\b", low)
    if wm and "open" not in low[:10]:
        city = re.sub(r"\b(today|tomorrow|now|right now|this week)\b", "", (wm.group(1) or "").strip(" ?!."), flags=re.I).strip()
        if not city:
            city = (load_memory().get("identity", {}).get("city") or {}).get("value", "")
        if not city:
            return _reply("Which city would you like the weather for, sir?")
        try:
            return _reply(_fetch_weather(city))
        except Exception as e:
            return _reply(f"Weather lookup failed for {city}, sir: {e}")

    # 4. Send message
    sm = re.match(
        r"^(?:(?:hey|ok|okay)\s+)?(?:jarvis\s+)?(?:please\s+)?(?:send\s+(?:a\s+)?message|text|message|whatsapp|telegram)\s+(?:to\s+)?(.+)$",
        text,
        re.I,
    )
    if sm and not re.search(r"\bshadow\b", low):
        rest = sm.group(1).strip()
        TEMP_MEMORY.reset()
        TEMP_MEMORY.pending_intent = "send_message"
        plat = "WhatsApp" if "whatsapp" in low else ("Telegram" if "telegram" in low else ("Email" if "email" in low else ""))
        if plat:
            TEMP_MEMORY.parameters["platform"] = plat
        m_full = re.match(r"^([a-zA-Z0-9 ._-]{1,35}?)(?:\s+on\s+(whatsapp|telegram|email))?\s+(?:saying|that|:)\s+(.+)$", rest, re.I)
        if m_full:
            TEMP_MEMORY.parameters["receiver"] = m_full.group(1).strip()
            if m_full.group(2):
                TEMP_MEMORY.parameters["platform"] = m_full.group(2).strip().title()
            TEMP_MEMORY.parameters["message_text"] = m_full.group(3).strip()
        else:
            rec = re.sub(r"\s+on\s+(whatsapp|telegram|email)\b", "", rest, flags=re.I).strip(" ,:.")
            if rec and rec.lower() not in {"someone", "a message"}:
                TEMP_MEMORY.parameters["receiver"] = rec
        return _advance_send_message()

    # 5. Open external app / website
    om = re.match(
        r"^(?:(?:hey|ok|okay)\s+)?(?:jarvis\s+)?(?:please\s+)?(?:can you\s+)?(?:open(?:\s+up)?|launch)\s+(?:the\s+)?(.+?)\s*$",
        text,
        re.I,
    )
    if om:
        target = om.group(1).strip().lower().rstrip(".!?")
        if target in LOCAL_BINS:
            for b in LOCAL_BINS[target]:
                if shutil.which(b):
                    subprocess.Popen([b], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    return _reply(f"Opening {target}, sir.")
        if target in APP_URLS:
            url = APP_URLS[target]
            if _open_url_safe(url):
                return _reply(f"Opening {target.title()}, sir.")
            return _reply(f"Here is {target.title()}, sir: {url}", f"Could not auto-launch {target}, sir.")

    # 6. Let OpenClaw handle general web lookups natively
    if not NOTE_TOPIC_RE.search(low) and "claude" not in low:
        lm = re.match(
            r"^(?:(?:hey|ok|okay)\s+)?(?:jarvis\s+)?(?:please\s+)?(?:can you\s+)?(?:search(?:\s+the\s+web|\s+online)?(?:\s+for)?|look\s+up|google|find\s+out)\s+(.+?)\s*[.?!]*$",
            text,
            re.I,
        )
        is_fact_q = bool(lm) or bool(re.match(
            r"^(?:(?:hey|ok|okay)\s+)?(?:jarvis\s+)?(?:who|what|when|where|how\s+(?:fast|tall|old|much|many|far|long|big)|tell me about|latest|news|price of|score of)\b",
            low,
        ))
        if is_fact_q and len(low.split()) >= 3:
            query = lm.group(1).strip() if lm else re.sub(r"^(?:hey|ok|okay)?\s*(?:jarvis[,:\s]*)?", "", text, flags=re.I).strip(" ?!.")
            ans = _fast_web_lookup(query, text, cfg=cfg)
            if ans:
                return _reply(ans)

    return None
