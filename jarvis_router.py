import asyncio, re

VILLAGER_ALIASES = [
    ("sammie", ("sammie", "sammy", "chief of staff")),
    ("malik", ("malik", "maker factory", "blandsheep drop")),
    ("spike", ("spikedadon", "creative studio", "youtube")),
    ("scouty", ("scouty", "research director", "intel bureau")),
    ("claudy", ("claudy", "newsroom", "developer")),
    ("moneybagyo", ("moneybagyo", "finance office", "financial advisor")),
]

RE_REMEMBER = re.compile(r"^(remember\s+that|note\s+to\s+self|don'?t\s+let\s+me\s+forget|log\s+this)\b", re.I)
RE_SWAP = re.compile(r"^(switch\s+to|try\s+on|swap\s+to|change\s+(your\s+)?brain\s+to|go\s+back\s+to\s+(your\s+)?normal\s+brain|reset\s+brain)\b", re.I)
RE_LOCK_TAB = re.compile(r"\b(lock\s+(on\s+)?this\s+tab|keep\s+me\s+in\s+this\s+tab|this\s+is\s+the\s+tab|stay\s+on\s+this\s+tab)\b", re.I)
RE_FOCUS_START = re.compile(r"\b(?:start\s+(?:a\s+)?focus|focus\s+(?:for|session)|(\d+|thirty|twenty|fifteen|ten|five)\s+minutes?\s+on\s+this)\b", re.I)
# "Open the airport", "take me to the village", "show me Shadow"... -> (target, url or panel). Checked in order (airport before city).
_LEAD = r"^\W*(?:(?:hey|ok|okay|yo)\s+)?(?:jarvis\W+)?(?:please\s+)?(?:(?:can|could|would|will)\s+you\s+(?:please\s+)?)?"
RE_OPEN = re.compile(_LEAD + r"(?:open(?:\s+up)?|launch|start|show(?:\s+me)?|go\s+to|take\s+me\s+to|pull\s+up|bring\s+up|navigate\s+to|let'?s\s+go\s+to)\s+(?:the\s+|my\s+|up\s+)?(.+?)\W*(?:please)?\W*$", re.I)
OPEN_TARGETS = [
    ("shadow", r"shadow(?:\s+(?:ai|worker|panel|mode))?", {"panel": "shadow", "label": "the Shadow panel"}),
    ("airport", r"(?:nyota\s+international\s+)?airport|runway|control\s+tower|terminal", {"url": "/city.html#view=ap_airport", "label": "Nyota International airport"}),
    ("city-v1", r"(?:old|classic|first)\s+3d\s+city|city\s+v1|city\s+version\s+one", {"url": "/city-v1.html", "label": "City v1"}),
    ("spire", r"spire\s+row|skyscrapers?|towers", {"url": "/city.html#view=sr_spire", "label": "Spire Row"}),
    ("city", r"(?:3d\s+)?(?:night\s+)?city|nyota(?:\s+sprawl)?|sprawl", {"url": "/city.html", "label": "the 3D city"}),
    ("village", r"(?:classic\s+|pixel\s+|ai\s+)?(?:village|town)", {"url": "/village", "label": "the village"}),
    ("characters", r"character\s+sheet|characters", {"url": "/character-sheet.html", "label": "the character sheet"}),
    ("focus", r"focus\s+card", {"url": "/focus-card", "label": "the focus card"}),
    ("help", r"help(?:\s+page)?|guide|manual|lore", {"url": "/help.html", "label": "the help page"}),
    ("settings", r"settings|lanes|config(?:uration)?|preferences", {"panel": "settings", "label": "settings"}),
    ("galaxy", r"galaxy|neural\s+network|knowledge\s+galaxy|dashboard|cockpit|home\s+screen", {"panel": "galaxy", "label": "the galaxy"}),
]
def detect_open(text: str):
    m = RE_OPEN.match(text or "")
    if not m: return None
    obj = m.group(1).strip().lower()
    for tid, pat, info in OPEN_TARGETS:
        if re.fullmatch(rf"(?:the\s+|my\s+)?(?:{pat})(?:\s+(?:page|view|world|tab|map))?", obj): return {"target": tid, **info}
    return None

# "Ask Shadow …", "Shadow: …", "send this to Shadow: …" -> the prompt goes straight to the isolated Shadow worker.
RE_SHADOW = re.compile(_LEAD + r"(?:(?:ask|tell|have|get|send(?:\s+this)?\s+to|give(?:\s+this)?\s+to)\s+shadow\b|shadow\s*[,:])\s*(?:to\s+)?[,:\-]?\s*(.*)$", re.I | re.S)
def detect_shadow(text: str):
    m = RE_SHADOW.match(text or "")
    return None if not m else m.group(1).strip()

WORDS_TO_MIN = {"five": 5, "ten": 10, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 45, "sixty": 60}

def clean_for_speech(text: str) -> str:
    t = re.sub(r"\[[^\]]*\]", "", text or "")
    t = re.sub(r"[*_`#>]+", "", t)
    return re.sub(r"\s+", " ", t).strip()[:600]

async def _edge_stream(text: str, voice: str) -> bytes:
    import edge_tts
    out = bytearray()
    async for chunk in edge_tts.Communicate(text, voice).stream():
        if chunk.get("type") == "audio":
            out.extend(chunk["data"])
    return bytes(out)

def synth_mp3(text: str, voice: str = "en-GB-RyanNeural") -> bytes:
    clean = clean_for_speech(text)
    if not clean:
        return b""
    return asyncio.run(_edge_stream(clean, voice))

def _gemini_stt(audio: bytes, mime: str, key: str, model: str) -> str:
    import base64, json, urllib.request
    body = {"contents": [{"parts": [
        {"text": "Transcribe this speech exactly as spoken, in English. Return only the words, no commentary. If there is no speech, return nothing. The speaker's AI assistant is named Jarvis; crew names: Sammie J, SpikeDaDon, Claudy B, Moneybagyo, Scouty To Hotty, Malik, BLANDSHEEP, DirectPlate."},
        {"inline_data": {"mime_type": mime, "data": base64.b64encode(audio).decode()}}]}],
        "generationConfig": {"temperature": 0}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read())
    return "".join(p.get("text", "") for p in d["candidates"][0]["content"].get("parts", [])).strip()

def _groq_stt(audio: bytes, mime: str, key: str) -> str:
    import json, urllib.request, uuid
    b = uuid.uuid4().hex; ext = "wav" if "wav" in mime else ("mp4" if "mp4" in mime else "webm")
    parts = [f'--{b}\r\nContent-Disposition: form-data; name="model"\r\n\r\nwhisper-large-v3-turbo\r\n'.encode(),
             f'--{b}\r\nContent-Disposition: form-data; name="language"\r\n\r\nen\r\n'.encode(),
             f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="speech.{ext}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + audio + b"\r\n",
             f"--{b}--\r\n".encode()]
    req = urllib.request.Request("https://api.groq.com/openai/v1/audio/transcriptions", data=b"".join(parts),
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}", "Authorization": f"Bearer {key}", "User-Agent": "MyAIVillage/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return (json.loads(r.read()).get("text") or "").strip()

def transcribe(audio_b64: str, mime: str, cfg: dict):
    """Speech -> text for the Talk button. Fast Groq Whisper first, Gemini backup."""
    import base64
    if "," in audio_b64[:100]: audio_b64 = audio_b64.split(",", 1)[1]
    audio = base64.b64decode(audio_b64 or "")
    if len(audio) < 1000: return "", "audio too short"
    mime = (mime or "audio/webm").split(";")[0]
    t = cfg.get("town", {})
    groq_key = (cfg.get("groq_api_key") or (t.get("api_key") if t.get("provider") == "groq" else "") or "").strip()
    gkey = (cfg.get("gemini_api_key") or (t.get("api_key") if t.get("provider") == "gemini" else "") or "").strip()
    errs = []
    if groq_key:
        try:
            return _groq_stt(audio, mime, groq_key), None
        except Exception as e: errs.append(f"groq: {e}")
    if gkey:
        try:
            return _gemini_stt(audio, mime, gkey, cfg.get("stt_model") or "gemini-2.5-flash"), None
        except Exception as e: errs.append(f"gemini: {e}")
    return "", "; ".join(errs) or "no speech-to-text key configured"

def detect_villager(text: str):
    low = (text or "").lower()
    # Only route to a villager when Spike addresses/assigns them by name ("ask Malik…", "have Claudy…", "Ask SpikeDaDon: …").
    # Topic words like "blandsheep drop" or "youtube" alone no longer hijack normal questions to Jarvis.
    names = {
        "sammie": ("sammie", "sammy", "sammie j", "chief of staff"),
        "malik": ("malik",),
        "spike": ("spikedadon", "spike"),
        "scouty": ("scouty", "scouty to hotty"),
        "claudy": ("claudy", "claudy b"),
        "moneybagyo": ("moneybagyo",),
    }
    for vid, keys in names.items():
        for k in keys:
            if re.search(rf"\b(ask|tell|have|get|delegate|assign|send|give|hey|yo)\b[^.?!]{{0,25}}\b{re.escape(k)}\b", low) or re.match(rf"\s*{re.escape(k)}\b[,:]", low):
                return vid
    return None

def parse_focus_minutes(text: str) -> int:
    m = re.search(r"\b(\d+)\s+min", text.lower())
    if m:
        return max(1, int(m.group(1)))
    for w, val in WORDS_TO_MIN.items():
        if re.search(rf"\b{w}\b", text.lower()):
            return val
    return 30
