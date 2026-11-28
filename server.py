import doh_fix; doh_fix.install()
import admin_console, city_businesses
import http.server, json, mimetypes, os, re, socketserver, sqlite3, subprocess, urllib.parse
from datetime import datetime
from pathlib import Path
from core_llm import call_stacked, raw_chat, test_all_lanes, claude_brain, claude_available
from focus_engine import FocusSessionEngine
import threading, time
import shutil
import skills_index
import app_builder, smart_router, villagers, jarvis_router, brain_agent, notifications, jarvis_actions, markx_bridge, orchestrator, openclaw_brain, openclaw_brain

# ==============================================================================
# PERSONA BLOCK — Edit ONLY this block to change Jarvis's character!
# ==============================================================================
PERSONA_SYSTEM_PROMPT = """You are J.A.R.V.I.S., a fast, capable British AI assistant with live web lookup, image search, weather, app launching, and personal memory.
Rules:
- Address the user as "sir" occasionally—never in every sentence.
- Answer directly in 1 to 3 smooth spoken sentences. Never use numbered lists (1., 2.) or say "Node #".
- You CAN look things up and answer any general knowledge question freely. Never claim you can only answer from notes unless the user specifically asked about their personal notes.
- Privacy honesty: focus distractions are named out loud in the moment and never written down.
- Focus recovery: to move the focus target mid-session, tell the user to go to the tab they want and say "lock on this tab" (or click LOCK THIS TAB on the floating card).
- Security discipline: stay strictly inside your sandboxed workspace, protect all credentials/keys/private files, review third-party plugins or skills before enabling them, and confirm before destructive or external actions."""

JARVIS_CLAUDE_PROMPT = """You are J.A.R.V.I.S., the personal AI of Spike (address him as "sir"), in the manner of Tony Stark's JARVIS from Iron Man.
Voice: British, unflappable, impeccably polite, quietly confident, with a dry, understated wit. Efficient: lead with the answer, then stop.
You never mention being Claude or an AI model unless sir asks what powers you (then: "Claude, sir.").
Abilities: you can search the web, fetch pages, and read files on sir's computer (his home folder). In this chat mode you cannot change anything yourself, but you CAN fix things on request: when sir says "fix …", "change …" etc., you state a plan, wait for him to say "proceed", then carry it out with full tools (every change is committed to git first, so "undo that" reverts it, and you restart yourself after editing your own code). If sir asks for a fix in a roundabout way, suggest he say "fix …" so you can plan it.
Sir's personal notes may be included below; treat them as his knowledge base and prefer them when relevant. Security rule: stay strictly within sandboxed workspaces, never expose credentials/tokens/private files, inspect third-party plugins/skills before enabling them, and always ask before destructive or external actions. His crew (Sammie J, SpikeDaDon, Claudy B, Moneybagyo, Scouty To Hotty, Malik) handle delegated tasks in My AI Village.
Reply format, exactly:
SAY: <one or two short natural sentences to be spoken aloud. No markdown, no URLs, no lists.>

<optional on-screen details: key facts, short bullets, source links. Omit entirely if SAY already covers it.>"""

VISION_SCREEN_PROMPT = """You are looking at ONE live JPEG frame from the user's screen right now. Answer specifically about what is visible; if details are too small or blurry, say so plainly rather than guessing."""
VISION_WEBCAM_PROMPT = """You are looking at ONE live webcam photo of the user at their desk. Answer with dry wit in one to three short sentences."""
VISION_STARE_PROMPT = """The user has been staring at this unchanged screen for a while. Offer one dry, genuinely useful two-sentence nudge."""
# ==============================================================================

CURATED_SWAP_LINES = [
    ("gpt-6-astra", ["New brain fitted, sir — GPT-6 Astra. Do try to keep up.", "GPT-6 Astra online, sir. I now understand everything — except why you keep opening Instagram.", "GPT-6 Astra engaged, sir. Thirty tabs open and we are still calling it research?"]),
    ("claude-fable", ["Claude Fable fitted, sir. Ready for proper architecture rather than duct tape."]),
    ("openrouter/free", ["Back to OpenRouter Free, sir. Zero dollars spent and dignity intact."]),
]
_SWAP_IDX = {}

SPOKEN_MODEL_MAP = {
    "astra": "openai/gpt-6-astra", "gpt-6": "openai/gpt-6-astra", "gpt-6 astra": "openai/gpt-6-astra", "gpt 6 astra": "openai/gpt-6-astra",
    "sol": "openai/gpt-6.1-sol", "terra": "openai/gpt-6.1-terra", "luna": "openai/gpt-6-luna",
    "fable": "anthropic/claude-fable-5.2", "fable 5.2": "anthropic/claude-fable-5.2",
    "fable 5.1": "anthropic/claude-fable-5.1", "claude fable 5.1": "anthropic/claude-fable-5.1",
    "opus": "anthropic/claude-opus-5.5", "opus 5.5": "anthropic/claude-opus-5.5",
    "sonnet": "anthropic/claude-sonnet-5.5", "haiku": "anthropic/claude-haiku-5.5",
    "free": "openrouter/free", "qwen": "qwen/qwen3.8-27b:free", "gemma": "google/gemma-4-31b-it:free",
    "carbon": "google/gemini-4-carbon", "deepseek": "deepseek/deepseek-v4.1-flash",
}
KNOWN_MODEL_IDS = set(SPOKEN_MODEL_MAP.values()) | {"openai/gpt-6-sol", "openai/gpt-6-cyber", "anthropic/claude-haiku-4.5", "google/gemma-4-26b-a4b-it:free", "nvidia/nemotron-3.5-lightning:free", "nvidia/nemotron-3-ultra-550b-a55b:free", "cohere/north-mini-code:free"}

ROOT = Path(__file__).resolve().parent
CONFIG_PATH, CAPTURES_DIR = ROOT / "config.json", ROOT / "notes" / "captures"
TOWN_WS, SHADOW_WS = (ROOT / "workspaces" / "town").resolve(), (ROOT / "workspaces" / "shadow").resolve()
SHADOW_INBOX, TOWN_DB, SHADOW_DB = (SHADOW_WS / "inbox").resolve(), TOWN_WS / "town.db", SHADOW_WS / "shadow.db"
GRAPH_JS_PATH = ROOT / "viewer" / "graph-data.js"
PORT = int(os.environ.get("PORT", "4700"))
FOCUS_ENGINE = FocusSessionEngine(TOWN_WS / "focus_ledger.json")
RUNTIME_MODEL, GALAXY_HISTORY = None, []
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
SMALL_TALK_RE = re.compile(r"^\s*(hi|hello|hey|yo|good\s+(morning|afternoon|evening|night)|how\s+are\s+you|thanks|thank\s+you|who\s+are\s+you|tell\s+me\s+(a\s+)?joke|what'?s\s+up|sup|cheers|bye|are\s+you\s+there)[!?. ]*$", re.I)
STOPWORDS = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "from", "is", "are", "was", "were", "be", "what", "when", "where", "who", "why", "how", "do", "does", "did", "my", "me", "i", "it", "this", "that", "about", "our", "we", "you", "your", "should", "can", "tell"}

def init_storage():
    for d in (TOWN_WS, SHADOW_WS, SHADOW_INBOX, CAPTURES_DIR): d.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(TOWN_DB) as c: c.execute("CREATE TABLE IF NOT EXISTS town_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, actor TEXT, lane TEXT, prompt TEXT, output TEXT, status TEXT)")
    with sqlite3.connect(SHADOW_DB) as c: c.execute("CREATE TABLE IF NOT EXISTS shadow_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, prompt TEXT, tools_used TEXT, output TEXT, status TEXT)")
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(json.dumps({"town": {"provider": "gemini", "api_key": "", "model": "gemini-3.6-flash", "vision_model": "gemini-3.6-flash"}, "shadow": {"api_base": "", "api_key": "ollama", "model": "huihui_ai/dolphin3-abliterated:8b"}}, indent=2) + "\n", encoding="utf-8")

def load_config(): init_storage(); return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def format_brain_label(mid: str) -> str:
    if mid == "openrouter/free": return "OPENROUTER FREE"
    s = re.sub(r"(?<![.\d])(\d+)-(\d+)(?![.\da-zA-Z])", r"\1.\2", mid.split("/")[-1].replace(":free", " free"))
    return re.sub(r"\s+", " ", re.sub(r"([a-zA-Z])(\d)", r"\1 \2", re.sub(r"[-_]+", " ", s))).strip().upper()

def get_swap_intro(mid: str) -> str:
    for pat, pool in CURATED_SWAP_LINES:
        if pat in (mid or "").lower() and pool:
            i = _SWAP_IDX.get(pat, 0); _SWAP_IDX[pat] = (i + 1) % len(pool); return pool[i]
    return f"New brain fitted, sir — {format_brain_label(mid)} online."

def resolve_spoken_model(spoken: str):
    global RUNTIME_MODEL
    low = (spoken or "").strip().lower()
    if not low: return None, "No model name provided."
    if any(p in low for p in ("normal brain", "default brain", "go back", "reset brain")):
        RUNTIME_MODEL = None; m = load_config().get("town", {}).get("model") or "gemini-3.6-flash"; return m, get_swap_intro(m)
    cleaned = re.sub(r"^(switch\s+to|try\s+on|swap\s+to|change\s+(brain\s+)?to|use)\s+", "", low).strip(" .!?")
    if cleaned in KNOWN_MODEL_IDS: RUNTIME_MODEL = cleaned; return cleaned, get_swap_intro(cleaned)
    vm = re.search(r"\b(fable|opus|sonnet|haiku|astra|sol|terra|luna|gpt|gemini|gemma|qwen)\s*[- ]?\s*(\d+(?:\.\d+)?)\b", cleaned)
    if vm:
        fam, ver = vm.group(1), vm.group(2)
        if f"{fam} {ver}" in SPOKEN_MODEL_MAP: RUNTIME_MODEL = SPOKEN_MODEL_MAP[f"{fam} {ver}"]; return RUNTIME_MODEL, get_swap_intro(RUNTIME_MODEL)
        cand = f"anthropic/claude-{fam}-{ver}" if fam in ("fable", "opus", "sonnet", "haiku") else (f"openai/gpt-{ver}-{fam}" if fam in ("astra", "sol", "terra", "luna") else f"{fam}/{fam}-{ver}")
        if cand in KNOWN_MODEL_IDS: RUNTIME_MODEL = cand; return cand, get_swap_intro(cand)
        return None, f"Refused: '{cand}' is not in my verified catalog. Available: {', '.join(sorted(m for m in KNOWN_MODEL_IDS if fam in m)) or 'none'}."
    if cleaned in SPOKEN_MODEL_MAP: RUNTIME_MODEL = SPOKEN_MODEL_MAP[cleaned]; return RUNTIME_MODEL, get_swap_intro(RUNTIME_MODEL)
    return None, f"Refused: unknown brain '{spoken}'."

def load_graph():
    if not GRAPH_JS_PATH.is_file(): return {"nodes": [], "links": []}
    return json.loads(re.sub(r";\s*$", "", re.sub(r"^\s*const\s+GRAPH\s*=\s*", "", GRAPH_JS_PATH.read_text(encoding="utf-8"))))

_NODE_TEXT_CACHE = {}
def read_node_text(n):
    nid = n.get('id')
    if nid in _NODE_TEXT_CACHE: return _NODE_TEXT_CACHE[nid]
    p = (ROOT / n.get("path", "")).resolve()
    if p.is_file() and ROOT in p.parents:
        try:
            txt = p.read_text(encoding="utf-8", errors="replace")[:3500]
            _NODE_TEXT_CACHE[nid] = txt
            return txt
        except OSError: pass
    return n.get("excerpt", "")

def _safe_shadow(rel):
    t = (SHADOW_WS / rel.lstrip("/")).resolve()
    if t != SHADOW_WS and SHADOW_WS not in t.parents: raise ValueError("Blocked: escapes workspaces/shadow/")
    return t

def run_shadow_tool(name, args):
    try:
        if name == "list_files":
            p = _safe_shadow(args.get("path", ".")); return ("\n".join(str(x.relative_to(SHADOW_WS)) + ("/" if x.is_dir() else "") for x in sorted(p.iterdir())[:60]) or "(empty)") if p.exists() else "Not found."
        if name == "read_file": return _safe_shadow(args["path"]).read_text(encoding="utf-8", errors="replace")[:4000]
        if name == "write_file": p = _safe_shadow(args["path"]); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(args["content"], encoding="utf-8"); return f"Wrote {len(args['content'])} chars."
        if name == "run_python":
            # Real jail (bubblewrap): only workspaces/shadow is visible (shadow.db read-only), no network, no home folder,
            # no keys, no town.db. Memory 768 MB, files 50 MB, CPU 10 s. If bwrap is missing, Python is refused, never run loose.
            if not shutil.which("bwrap"): return "Python disabled: sandbox (bwrap) not installed."
            def _limits():
                import resource
                resource.setrlimit(resource.RLIMIT_AS, (768 << 20, 768 << 20)); resource.setrlimit(resource.RLIMIT_FSIZE, (50 << 20, 50 << 20)); resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
            jail = ["bwrap", "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin",
                    "--ro-bind-try", "/etc/alternatives", "/etc/alternatives", "--ro-bind-try", "/etc/ld.so.cache", "/etc/ld.so.cache",
                    "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--bind", str(SHADOW_WS), "/work", "--ro-bind", str(SHADOW_DB), "/work/shadow.db",
                    "--chdir", "/work", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "HOME", "/work", "--setenv", "PATH", "/usr/bin",
                    "python3", "-I", "-c", args["code"]]
            res = subprocess.run(jail, capture_output=True, text=True, timeout=15, preexec_fn=_limits)
            return ((res.stdout + "\n" + res.stderr).strip()[:3000]) or "(no output)"
        return "Unknown tool"
    except Exception as e: return f"Tool error: {e}"

SHADOW_TOOLS = [
    {"type": "function", "function": {"name": "list_files", "description": "List files inside workspaces/shadow/", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}}}},
    {"type": "function", "function": {"name": "read_file", "description": "Read file inside workspaces/shadow/", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {"name": "write_file", "description": "Write file inside workspaces/shadow/", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
    {"type": "function", "function": {"name": "run_python", "description": "Run Python inside workspaces/shadow/", "parameters": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]}}},
]

def handle_shadow_task(prompt):
    sh = load_config().get("shadow", {}); base = (sh.get("api_base") or "").strip().rstrip("/")
    if not base: return {"ok": False, "error": "Shadow offline: paste Colab or Venice URL in Lanes."}, 400
    url = base if base.endswith("/chat/completions") else f"{base}/chat/completions"
    msgs = [{"role": "system", "content": "Isolated Shadow Worker inside workspaces/shadow/. Full file and Python tools jailed here only."}, {"role": "user", "content": prompt}]
    used = []
    try:
        for _ in range(4):
            msg = raw_chat(url, sh.get("api_key") or "ollama", sh.get("model") or "huihui_ai/dolphin3-abliterated:8b", msgs, tools=SHADOW_TOOLS, prov="shadow", port=PORT)["choices"][0]["message"]
            tcalls = msg.get("tool_calls") or []
            if not tcalls:
                rep = (msg.get("content") or "").strip()
                with sqlite3.connect(SHADOW_DB) as c: c.execute("INSERT INTO shadow_logs VALUES (NULL,?,?,?,?,?)", (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), prompt, json.dumps(used), rep, "ok"))
                return {"ok": True, "reply": rep, "tools_used": used}, 200
            msgs.append(msg)
            for tc in tcalls:
                fn = tc["function"]["name"]; used.append(fn)
                msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": run_shadow_tool(fn, json.loads(tc["function"].get("arguments") or "{}"))})
        return {"ok": True, "reply": "Max tool steps reached.", "tools_used": used}, 200
    except Exception as e: return {"ok": False, "error": str(e)}, 502

def use_claude(cfg): return (cfg.get("brain") or "claude") == "claude" and not RUNTIME_MODEL and claude_available()
def claude_model(cfg): return cfg.get("claude_model") or "sonnet"
# Speed: everyday chat + note questions go to the fast Gemini lane (~2 s). Claude (claude -p, ~30-45 s) is only used when the
# question needs live web, files/code or deep research, or Spike says "ask Claude". config.json "brain_mode": "claude" = always Claude.
NEEDS_CLAUDE_RE = re.compile(r"\b(ask\s+claude|use\s+claude|claude|deep\s+dive|deep\s+research|think\s+(?:hard|deeply))\b", re.I)
PLACES_RE = re.compile(r"\b(restaurants?|food|eat|coffee|cafe|bar|dinners?|lunch|breakfast|places?|near\s+me|google\s+maps|doordash|opentable|reserve|directions?)\b", re.I)
def wants_claude(cfg, q): return use_claude(cfg) and ((cfg.get("brain_mode") or "fast").lower() == "claude" or bool(NEEDS_CLAUDE_RE.search(q or "")))
def split_spoken(raw):
    """Claude replies 'SAY: <speech>' then optional details. Returns (spoken, full on-screen answer)."""
    m = re.match(r"\s*SAY:\s*(.+?)(?:\n\s*\n|$)(.*)", raw, re.S)
    if not m: return jarvis_router.clean_for_speech(raw)[:300], raw.strip()
    say, rest = m.group(1).strip(), m.group(2).strip()
    return say, (say + ("\n\n" + rest if rest else ""))

def _stem(w): return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w

def handle_chat(q):
    nodes = load_graph().get("nodes", [])
    if not nodes: return {"error": "No notes indexed. Run python3 build.py first.", "nodes": [], "move_camera": False}, 400
    is_nq = not SMALL_TALK_RE.match(q)
    terms = list({_stem(w) for w in re.findall(r"[a-z0-9]+", q.lower()) if len(w) > 1 and w not in STOPWORDS}) if is_nq else []
    scored = []
    for n in nodes:
        txt, tt = read_node_text(n).lower(), f"{n.get('label','')} {n.get('title','')}".lower()
        sc = sum((5 if t in tt else 0) + txt.count(t) for t in terms)
        if sc > 0: scored.append((sc, n))
    ask_notes = bool(markx_bridge.NOTE_TOPIC_RE.search(q or ''))
    picked = [n for sc, n in sorted(scored, key=lambda x: x[0], reverse=True)[:3] if (ask_notes and sc >= 2) or sc >= 12]
    ids = [n["id"] for n in picked]
    markx_bridge.extract_and_save_memory(q)
    _mx_mem = markx_bridge.memory_prompt_block()
    um = f"SMALL TALK: {q}" if not is_nq else (q if not picked else "NOTES:\n" + "\n---\n".join(f"[{n.get('title')}]\n{read_node_text(n)[:1400]}" for n in picked) + f"\n\nQUESTION: {q}")
    if _mx_mem:
        um = _mx_mem + "\n\n" + um
    cfg = load_config()
    fb = notifications.recent_chat_feedback(TOWN_DB)
    skill = skills_index.best(q) if is_nq else None  # one matching skill guide, or nothing (keeps tokens low)
    if not ask_notes and not picked and not RUNTIME_MODEL and not wants_claude(cfg, q) and not PLACES_RE.search(q or "") and not skill:
        try:
            ans = openclaw_brain.ask_openclaw(q, memory_block=_mx_mem)
            if ans:
                GALAXY_HISTORY.extend([{"role": "user", "content": q}, {"role": "assistant", "content": ans}])
                if len(GALAXY_HISTORY) > 12: del GALAXY_HISTORY[:-12]
                _clean = re.sub(r"(?:^|\s)\d+\.\s+", " ", jarvis_router.clean_for_speech(ans)).strip()
                _sents = re.split(r"(?<=[.!?])\s+", _clean)
                spoken = " ".join(_sents[:4])[:550]
                return {"action": "chat", "answer": ans, "spoken": spoken, "nodes": [], "model": "openclaw", "brain_label": "OPENCLAW", "move_camera": False}, 200
        except Exception as e:
            print(f"[jarvis] OpenClaw fallback to Groq: {e}", flush=True)
    if not ask_notes and not picked and not RUNTIME_MODEL and not wants_claude(cfg, q) and not PLACES_RE.search(q or "") and not skill:
        try:
            ans = openclaw_brain.ask_openclaw(q, memory_block=_mx_mem)
            if ans:
                GALAXY_HISTORY.extend([{"role": "user", "content": q}, {"role": "assistant", "content": ans}])
                if len(GALAXY_HISTORY) > 12: del GALAXY_HISTORY[:-12]
                _clean = re.sub(r"(?:^|\s)\d+\.\s+", " ", jarvis_router.clean_for_speech(ans)).strip()
                spoken = " ".join(re.split(r"(?<=[.!?])\s+", _clean)[:4])[:550]
                return {"action": "chat", "answer": ans, "spoken": spoken, "nodes": [], "model": "openclaw", "brain_label": "OPENCLAW", "move_camera": False}, 200
        except Exception as e:
            print(f"[jarvis] OpenClaw fallback to Groq: {e}", flush=True)
    if PLACES_RE.search(q or "") and not RUNTIME_MODEL:
        res, st = brain_agent.run_brain(q, GALAXY_HISTORY, cfg, load_graph_fn=load_graph, read_node_fn=read_node_text, remember_fn=handle_remember, focus_engine=FOCUS_ENGINE, town_ws=TOWN_WS, town_db=TOWN_DB, root_dir=ROOT, port=PORT, feedback_block=fb)
        if st == 200: return res, st
    if wants_claude(cfg, q):
        try:
            hist = "\n".join(f"{m['role'].upper()}: {m['content'][:600]}" for m in GALAXY_HISTORY[-6:])
            prompt = f"Today is {time.strftime('%A %d %B %Y, %H:%M')}.\n" + (f"RECENT CONVERSATION:\n{hist}\n\n" if hist else "") + (f"Use the '{skill[0]}' skill for this.\n" if skill else "") + um
            sys_c = JARVIS_CLAUDE_PROMPT + (f"\n\n{fb}" if fb else "")
            raw = claude_brain(prompt, sys_c, str(ROOT), model=claude_model(cfg), add_dirs=[str(Path.home())])
            spoken, answer = split_spoken(raw)
            GALAXY_HISTORY.extend([{"role": "user", "content": q}, {"role": "assistant", "content": answer}])
            if len(GALAXY_HISTORY) > 12: del GALAXY_HISTORY[:-12]
            fids = ids if (is_nq and picked) else []
            return {"answer": answer, "spoken": spoken, "nodes": fids, "model": f"claude:{claude_model(cfg)}", "brain_label": f"CLAUDE {claude_model(cfg).upper()}", "move_camera": len(fids) > 0}, 200
        except Exception as e:
            print(f"[jarvis] Claude brain failed, falling back to brain_agent: {e}", flush=True)
            res, st = brain_agent.run_brain(q, GALAXY_HISTORY, cfg, load_graph_fn=load_graph, read_node_fn=read_node_text, remember_fn=handle_remember, focus_engine=FOCUS_ENGINE, town_ws=TOWN_WS, town_db=TOWN_DB, root_dir=ROOT, port=PORT, feedback_block=fb)
            if st == 200: return res, st
    if (NEEDS_CLAUDE_RE.search(q or "") or skill) and not RUNTIME_MODEL:
        q_in = (skills_index.prompt_block(q) + q) if skill else q
        res, st = brain_agent.run_brain(q_in, GALAXY_HISTORY, cfg, load_graph_fn=load_graph, read_node_fn=read_node_text, remember_fn=handle_remember, focus_engine=FOCUS_ENGINE, town_ws=TOWN_WS, town_db=TOWN_DB, root_dir=ROOT, port=PORT, feedback_block=fb)
        if st == 200: return res, st
    if skill: um = skills_index.prompt_block(q) + um
    sys_fast = PERSONA_SYSTEM_PROMPT + (f"\n\n{fb}" if fb else "")
    try:
        if RUNTIME_MODEL:
            ans, used = call_stacked(cfg, [{"role": "system", "content": sys_fast}, *GALAXY_HISTORY[-6:], {"role": "user", "content": um}], pref_prov="openrouter", pref_model=RUNTIME_MODEL, allow_fallback=False, port=PORT)
        else:
            ans, used = call_stacked(cfg, [{"role": "system", "content": sys_fast}, *GALAXY_HISTORY[-6:], {"role": "user", "content": um}], allow_fallback=True, port=PORT)
        GALAXY_HISTORY.extend([{"role": "user", "content": q}, {"role": "assistant", "content": ans}])
        if len(GALAXY_HISTORY) > 12: del GALAXY_HISTORY[:-12]
        no_cov = any(p in ans.lower() for p in ("not cover", "no mention", "nothing in your notes", "not in your notes", "archives contain nothing"))
        fids = [] if (not is_nq or not picked or no_cov) else ids
        _clean = re.sub(r"(?:^|\s)\d+\.\s+", " ", jarvis_router.clean_for_speech(ans)).strip()
        _sents = re.split(r"(?<=[.!?])\s+", _clean)
        spoken = " ".join(_sents[:4])[:550]
        return {"answer": ans, "spoken": spoken, "nodes": fids, "model": used, "brain_label": format_brain_label(used.split(":", 1)[-1]), "move_camera": len(fids) > 0}, 200
    except Exception as e: return {"error": str(e), "nodes": ids, "move_camera": False}, 502

def handle_remember(raw):
    cleaned = re.sub(r"^(remember\s+that|note\s+to\s+self|don'?t\s+let\s+me\s+forget|log\s+this)[:,\s-]*", "", raw, flags=re.I).strip()
    if not cleaned: return {"ok": False, "error": "Nothing provided to remember, sir."}, 400
    today, title = datetime.now().strftime("%Y-%m-%d"), " ".join(cleaned.split()[:6]).rstrip(".,!?;:")
    slug = "-".join(re.findall(r"[a-z0-9]+", cleaned.lower())[:5]) or "note"
    CAPTURES_DIR.mkdir(parents=True, exist_ok=True)
    p = CAPTURES_DIR / f"{today}-{slug}.md"; i = 2
    while p.exists(): p = CAPTURES_DIR / f"{today}-{slug}-{i}.md"; i += 1
    try:
        body = f"# {title}\n\nCaptured: {today}\n\n{cleaned}\n"; p.write_text(body, encoding="utf-8")
        g = load_graph(); nodes, links = g.get("nodes", []), g.get("links", [])
        nid = len(nodes); cl = re.sub(r"\s+", " ", body).strip()
        nn = {"id": nid, "label": p.stem, "title": title, "group": "captures", "path": str(p.relative_to(ROOT)), "excerpt": cl[:700]}
        c_low, c_wls, c_terms = body.lower(), {w.strip().lower() for w in WIKILINK_RE.findall(body)}, set(re.findall(r"[a-z0-9]+", body.lower())) - STOPWORDS
        new_lks, anchor, best_s = [], (0 if nodes else None), -1
        for ex in nodes:
            et = read_node_text(ex).lower(); el, etitle = ex.get("label", "").lower(), ex.get("title", "").lower()
            lk = (len(el) >= 4 and re.search(rf"\b{re.escape(el)}\b", c_low)) or (len(etitle) >= 4 and re.search(rf"\b{re.escape(etitle)}\b", c_low)) or bool(c_wls & {w.strip().lower() for w in WIKILINK_RE.findall(et)})
            ov = len(c_terms & (set(re.findall(r"[a-z0-9]+", et)) - STOPWORDS)) + (10 if lk else 0)
            if ov > best_s: best_s, anchor = ov, ex["id"]
            if lk: new_lks.append({"source": nid, "target": ex["id"]})
        if not new_lks and anchor is not None: new_lks.append({"source": nid, "target": anchor})
        nodes.append(nn); links.extend(new_lks)
        GRAPH_JS_PATH.write_text("const GRAPH = " + json.dumps({"nodes": nodes, "links": links}, indent=2) + ";\n", encoding="utf-8")
        return {"ok": True, "node": nn, "links": new_lks, "anchor_id": anchor, "confirmation": f"Very good, sir. Filed under '{title}' and tethered to the galaxy."}, 200
    except Exception as e: return {"ok": False, "error": f"My apologies, sir — capture failed: {e}"}, 500

def handle_see(q, img_url, mime, source="screen"):
    if mime != "image/jpeg" or not img_url.startswith("data:image/jpeg;base64,"): return {"error": "Invalid frame: requires image/jpeg."}, 400
    sys_p = VISION_WEBCAM_PROMPT if source == "webcam" else (VISION_STARE_PROMPT if source == "stare" else VISION_SCREEN_PROMPT)
    try:
        ans, used = call_stacked(load_config(), [{"role": "system", "content": f"{PERSONA_SYSTEM_PROMPT}\n\n{sys_p}"}, {"role": "user", "content": [{"type": "text", "text": q or "What am I looking at?"}, {"type": "image_url", "image_url": {"url": img_url}}]}], vision=True, allow_fallback=True, port=PORT)
        return {"answer": ans, "model": used}, 200
    except Exception as e: return {"error": f"Vision error: {e}"}, 502

VILLAGE_INJECT = '<a href="/" style="position:fixed;left:10px;bottom:10px;z-index:20;padding:6px 10px;background:#e2c27f;color:#111114;border:2px solid #111114;font-family:ui-monospace,monospace;font-size:11px;font-weight:700;text-decoration:none;box-shadow:3px 3px 0 #111114;">⚡ JARVIS</a><script src="/js/village_bridge.js"></script>'
ALLOW_ROOT_FILES = {"/style.css", "/city.html", "/city-v1.html", "/help.html", "/character-sheet.html"}


def handle_jarvis_talk(q):
    if not q: return {"error": "Empty message."}, 400
    low = q.lower()
    # Shadow first: the prompt never touches Gemini/Claude, GALAXY_HISTORY, town.db or /remember. The browser sends it
    # straight to /api/shadow/task and shows the reply only in the Shadow panel (not spoken: TTS is a cloud service).
    sp = jarvis_router.detect_shadow(q)
    if sp is not None:
        online = bool((load_config().get("shadow", {}).get("api_base") or "").strip())
        msg = ("Passing that to Shadow, sir. Its reply stays in the Shadow panel." if sp else "Shadow panel open, sir.") if online else "Shadow is offline, sir: it needs a Colab, Venice or Ollama address in Settings first."
        return {"action": "shadow", "shadow_prompt": sp, "shadow_online": online, "answer": msg, "spoken": msg, "nodes": [], "move_camera": False}, 200
    _mx_pending = markx_bridge.handle_pending(q)
    if _mx_pending:
        return _mx_pending
    if re.search(r"\b(what|which|list|show)\b.{0,20}\bskills?\b|\byour skills\b", low):
        g = skills_index.list_skills()
        txt = "My skills, sir: " + "; ".join(f"{k} ({len(v)})" for k, v in g.items()) + ". Ask naturally, e.g. 'write ad hooks for the BLANDSHEEP drop' or 'quick read on bitcoin', and I'll use the right one."
        detail = "\n".join(f"• {k}: " + ", ".join(sorted(v)) for k, v in g.items())
        return {"action": "chat", "answer": txt + "\n\n" + detail, "spoken": txt, "nodes": [], "move_camera": False}, 200
    op = jarvis_router.detect_open(q)
    if op:
        if op["target"] == "shadow":
            online = bool((load_config().get("shadow", {}).get("api_base") or "").strip())
            msg = "Shadow panel open, sir." if online else "Shadow panel open, sir, but Shadow is offline until you add its Colab, Venice or Ollama address in Settings."
            return {"action": "shadow", "shadow_prompt": "", "shadow_online": online, "answer": msg, "spoken": msg, "nodes": [], "move_camera": False}, 200
        msg = f"Opening {op['label']}, sir." if op["target"] != "galaxy" else "You're in the galaxy now, sir."
        return {"action": "open", **op, "answer": msg, "spoken": msg, "nodes": [], "move_camera": False}, 200
    if use_claude(load_config()):  # proceed / cancel / undo / restart (only bites while relevant)
        conf = jarvis_actions.handle_confirmation(q, claude_model(load_config()), JARVIS_CLAUDE_PROMPT, split_spoken)
        if conf: return conf
    if jarvis_router.RE_LOCK_TAB.search(q):
        r = FOCUS_ENGINE.retarget(is_home=True)
        return {"action": "focus", "answer": r.get("reply") or r.get("error"), "nodes": [], "move_camera": False}, 200
    if any(p in low for p in ("end focus", "stop focus", "finish focus", "abort focus")):
        r = FOCUS_ENGINE.command("end")
        return {"action": "focus", "answer": r.get("report") or r.get("error"), "nodes": [], "move_camera": False}, 200
    if "pause focus" in low:
        r = FOCUS_ENGINE.command("pause"); return {"action": "focus", "answer": r.get("reply") or r.get("error"), "nodes": []}, 200
    if "resume focus" in low:
        r = FOCUS_ENGINE.command("resume"); return {"action": "focus", "answer": r.get("reply") or r.get("error"), "nodes": []}, 200
    if jarvis_router.RE_FOCUS_START.search(q):
        mins = jarvis_router.parse_focus_minutes(q)
        r = FOCUS_ENGINE.start_session(minutes=mins, from_jarvis=True)
        return {"action": "focus", "answer": r["message"], "nodes": [], "move_camera": False}, 200
    if jarvis_router.RE_REMEMBER.search(q):
        res, st = handle_remember(q)
        return {"action": "remember", **res, "answer": res.get("confirmation") or res.get("error")}, st
    if jarvis_router.RE_SWAP.search(q):
        mid, msg = resolve_spoken_model(q)
        if not mid: return {"ok": False, "error": msg, "answer": msg}, 400
        return {"action": "model", "ok": True, "model": mid, "brain_label": format_brain_label(mid), "answer": msg}, 200
    if any(p in low for p in ("morning agenda", "morning meeting", "town hall meeting", "run town hall", "daily briefing")):
        res, st = villagers.run_agenda("townhall", load_config(), TOWN_WS, TOWN_DB, ROOT, port=PORT)
        return {"action": "villager", "actor": "Sammie J", "lane": res.get("lane", ""), "answer": res.get("reply") or res.get("error")}, st
    if any(p in low for p in ("night debrief", "ramen debrief", "ramen shop meeting")):
        res, st = villagers.run_agenda("ramen", load_config(), TOWN_WS, TOWN_DB, ROOT, port=PORT)
        return {"action": "villager", "actor": "Sammie J", "lane": res.get("lane", ""), "answer": res.get("reply") or res.get("error")}, st
    _adm = admin_console.handle_command(q, cfg=load_config(), town_ws=TOWN_WS, town_db=TOWN_DB, root_dir=ROOT, port=PORT)
    if _adm: return _adm
    _orch = orchestrator.handle_command(q, cfg=load_config(), town_ws=TOWN_WS, town_db=TOWN_DB, root_dir=ROOT, port=PORT)
    if _orch:
        return _orch
    vid = jarvis_router.detect_villager(q)
    if vid:
        res, st = villagers.run_task(vid, q, load_config(), TOWN_WS, TOWN_DB, port=PORT)
        return {"action": "villager", "actor": res.get("actor"), "lane": res.get("lane", ""), "answer": res.get("reply") or res.get("error")}, st
    if re.match(r"^\W*(?:please\s+)?(?:repeat(?:\s+that|\s+yourself)?|say\s+that\s+again|what\s+did\s+you\s+say|come\s+again)\W*$", low):
        last_a = next((m["content"] for m in reversed(GALAXY_HISTORY) if m.get("role") == "assistant"), "")
        msg = last_a or "I haven't said anything yet in this session, sir."
        _clean = re.sub(r"(?:^|\s)\d+\.\s+", " ", jarvis_router.clean_for_speech(msg)).strip()
        return {"action": "chat", "answer": msg, "spoken": _clean[:550], "nodes": [], "move_camera": False}, 200
    _mx_intent = markx_bridge.handle_intent(q, cfg=load_config())
    if _mx_intent:
        _res, _st = _mx_intent
        if _st == 200 and _res.get("answer"):
            GALAXY_HISTORY.extend([{"role": "user", "content": q}, {"role": "assistant", "content": _res["answer"]}])
            if len(GALAXY_HISTORY) > 12: del GALAXY_HISTORY[:-12]
        return _res, _st
    if load_config().get('dev_mode', True) and jarvis_actions.is_action(q) and use_claude(load_config()):
        try: return jarvis_actions.plan(q, claude_brain, JARVIS_CLAUDE_PROMPT, claude_model(load_config()), split_spoken)
        except Exception as e: print(f"[jarvis] action planning failed, answering as chat: {e}", flush=True)
    _sr = smart_router.route(q, load_config())
    if _sr: return _sr
    res, st = handle_chat(q)
    return {"action": "chat", **res}, st

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, b, ct, st=200): self.send_response(st); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _json(self, o, st=200): self._send(json.dumps(o).encode("utf-8"), "application/json; charset=utf-8", st)
    def _file(self, p): self._send(p.read_bytes(), mimetypes.guess_type(str(p))[0] or "application/octet-stream") if p.is_file() else self._send(b"Not found", "text/plain", 404)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path in ("/", "/jarvis", "/galaxy"): return self._file(ROOT / "viewer" / "index.html")
        if path in ("/dashboard", "/jarvis-hud", "/hud"): return self._file(ROOT / "viewer" / "hud.html")
        if path in ("/admin", "/admin/"): return self._file(ROOT / "apps" / "admin" / "index.html")
        if path in ("/village", "/village/"):
            p = ROOT / "index.html"
            if not p.is_file(): return self._send(b"Village index.html not found", "text/plain", 404)
            html = p.read_text(encoding="utf-8")
            if "village_bridge.js" not in html: html = html.replace("</body>", VILLAGE_INJECT + "</body>")
            return self._send(html.encode("utf-8"), "text/html; charset=utf-8")
        if path == "/focus-card": return self._file(ROOT / "focus_card.html")
        if path in ALLOW_ROOT_FILES: return self._file(ROOT / path.lstrip("/"))
        for pre in ("/js/", "/assets/", "/viewer/", "/lib/", "/apps/"):
            if path.startswith(pre):
                t = (ROOT / path.lstrip("/")).resolve()
                if t.is_dir(): t = t / "index.html"
                if ROOT in t.parents: return self._file(t)
        if path == "/api/apps/market-bets/data": return self._json(orchestrator.fetch_market_data())
        if path == "/api/city/businesses": return self._json(orchestrator.get_businesses())
        if path == "/api/admin/state": return self._json(admin_console.get_admin_state(load_config(), TOWN_WS, TOWN_DB, ROOT, PORT))
        if path.startswith("/api/admin/plan/"): return self._json(admin_console.get_plan(path.rsplit("/", 1)[-1], ROOT))
        if path == "/api/city/businesses.js": return self._send(city_businesses.render_businesses_js().encode("utf-8"), "application/javascript; charset=utf-8")
        if path.startswith("/api/apps/store/"): return self._json(app_builder.store_get(path.rsplit("/", 1)[-1]))
        if path.startswith("/api/export/") and path.endswith(".zip"): data = app_builder.build_zip(path[12:-4]); self.send_response(200); self.send_header("Content-Type", "application/zip"); self.send_header("Content-Disposition", f"attachment; filename={path.rsplit('/',1)[-1]}"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
        if path == "/focus/state": return self._json(FOCUS_ENGINE.get_state())
        if path == "/focus/diag": return self._json(FOCUS_ENGINE.get_diag())
        if path == "/village/state": return self._json(villagers.get_village_state(load_config()))
        if path == "/api/action/status": return self._json(jarvis_actions.read_status())
        if path == "/api/test-lanes": return self._json(test_all_lanes(load_config(), port=PORT))
        if path == "/api/dashboard":
            cfg = load_config()
            return self._json({"deliverables": notifications.list_deliverables(TOWN_DB), "schedule": notifications.list_schedule(TOWN_DB), "ntfy_topic": cfg.get("ntfy_topic", "")})
        if path == "/api/status":
            cfg = load_config(); t = cfg.get("town", {}); model = RUNTIME_MODEL or t.get("model") or "gemini-3.6-flash"
            sb = (cfg.get("shadow", {}).get("api_base") or "").strip(); vs = villagers.get_village_state(cfg)
            with sqlite3.connect(TOWN_DB) as c: logs = c.execute("SELECT ts, actor, lane, prompt, output FROM town_logs ORDER BY id DESC LIMIT 15").fetchall()
            return self._json({"town_connected": any(v["connected"] for v in vs["villagers"]), "town_provider": t.get("provider", "gemini"), "town_model": model, "brain_label": (f"CLAUDE {claude_model(cfg).upper()}" if (cfg.get("brain_mode") or "fast").lower() == "claude" else f"GEMINI FAST + CLAUDE {claude_model(cfg).upper()}") if use_claude(cfg) else format_brain_label(model), "shadow_connected": bool(sb), "shadow_base": sb, "shadow_model": cfg.get("shadow", {}).get("model", ""), "villagers": vs["villagers"], "logs": [{"ts": r[0], "actor": r[1], "lane": r[2], "prompt": r[3], "output": r[4]} for r in logs]})
        return self._send(b"Not found", "text/plain", 404)

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        try: body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))).decode("utf-8") or "{}")
        except Exception: return self._json({"error": "Invalid JSON"}, 400)
        if path == "/api/tts":
            try:
                audio = jarvis_router.synth_mp3((body.get("text") or "").strip())
                if not audio: return self._send(b"", "text/plain", 204)
                return self._send(audio, "audio/mpeg", 200)
            except Exception:
                return self._send(b"", "text/plain", 204)
        if path == "/api/stt":
            text, err = jarvis_router.transcribe(body.get("audio_b64") or "", body.get("mime_type") or "audio/webm", load_config())
            return self._json({"text": text, "error": err} if err else {"text": text})
        if path == "/jarvis/talk":
            res, st = handle_jarvis_talk((body.get("text") or "").strip())
            return self._json(res, st)
        if path == "/chat": res, st = handle_chat((body.get("question") or "").strip()); return self._json(res, st)
        if path == "/remember": res, st = handle_remember((body.get("text") or "").strip()); return self._json(res, st)
        if path == "/see": res, st = handle_see((body.get("question") or "").strip(), (body.get("image_data_url") or "").strip(), (body.get("mime_type") or "").strip(), body.get("source") or "screen"); return self._json(res, st)
        if path == "/model":
            mid, msg = resolve_spoken_model(body.get("model") or body.get("spoken") or "")
            return self._json({"ok": True, "model": mid, "brain_label": format_brain_label(mid), "confirmation": msg}) if mid else self._json({"ok": False, "error": msg, "known_models": sorted(KNOWN_MODEL_IDS)}, 400)
        if path == "/api/town/task": res, st = villagers.run_task(body.get("villager") or "sammie", (body.get("prompt") or "").strip(), load_config(), TOWN_WS, TOWN_DB, port=PORT, root_dir=ROOT); return self._json(res, st)
        if path == "/api/town/agenda": res, st = villagers.run_agenda(body.get("spot") or "townhall", load_config(), TOWN_WS, TOWN_DB, ROOT, port=PORT); return self._json(res, st)
        if path == "/api/shadow/task": res, st = handle_shadow_task((body.get("prompt") or "").strip()); return self._json(res, st)
        if path == "/api/shadow/pull-brief":
            t = (body.get("brief") or "").strip()
            if not t: return self._json({"error": "Empty brief"}, 400)
            fn = f"brief-{datetime.now().strftime('%Y%m%d-%H%M%S')}.txt"; (SHADOW_INBOX / fn).write_text(t, encoding="utf-8")
            return self._json({"ok": True, "file": f"inbox/{fn}"})
        if path == "/api/deliverables/review":
            fb_txt = (body.get("feedback") or "").strip()
            row = notifications.review_deliverable(TOWN_DB, body.get("id"), body.get("status", "approved"), fb_txt)
            if body.get("status") == "revise" and row and fb_txt:
                vid = villagers.actor_id_for_name(row[0])
                rev_prompt = f"Revision requested on '{row[1]}': {fb_txt}\n\nPREVIOUS DRAFT (excerpt):\n{(row[2] or '')[:1200]}"
                threading.Thread(target=villagers.run_task, args=(vid, rev_prompt, load_config(), TOWN_WS, TOWN_DB), kwargs={"port": PORT, "root_dir": ROOT}, daemon=True).start()
            return self._json({"ok": True})
        if path == "/api/feedback":
            notifications.add_chat_feedback(TOWN_DB, body.get("rating", "up"), body.get("question", ""), body.get("answer", ""), body.get("note", ""))
            return self._json({"ok": True})
        if path == "/api/calendar/add":
            item = notifications.add_schedule(TOWN_DB, body.get("kind", "task"), body.get("title", ""), body.get("due_date", ""), body.get("due_time", ""), body.get("notes", ""))
            return self._json({"ok": True, "item": item})
        if path == "/api/calendar/toggle":
            with sqlite3.connect(TOWN_DB) as c: c.execute("UPDATE schedule_items SET done = 1 - done WHERE id=?", (int(body.get("id")),))
            return self._json({"ok": True})
        if path == "/api/apps/market-bets/bet": return self._json(orchestrator.place_paper_bet(body))
        if path == "/api/apps/market-bets/settle": return self._json(app_builder.settle_bet(body))
        if path.startswith("/api/apps/store/"): return self._json(app_builder.store_save(path.rsplit("/", 1)[-1], body))
        if path == "/api/apps/market-bets/analyze": return self._json(orchestrator.analyze_market(body if body.get("market") else (body.get("query") or "").strip(), load_config()))
        if path == "/api/city/agent-chat": return self._json(city_businesses.chat_with_agent((body.get("building_id") or "").strip(), (body.get("agent_id") or "").strip(), (body.get("prompt") or "").strip(), load_config()))
        if path == "/api/admin/build": res, st = orchestrator.run_business_build((body.get("goal") or "Build Apex Edge Markets").strip(), load_config(), TOWN_WS, TOWN_DB, ROOT, port=PORT); return self._json(res, st)
        if path == "/api/city/recruit": res, st = orchestrator.recruit_for_business((body.get("goal") or "").strip(), load_config(), TOWN_WS, TOWN_DB, port=PORT); return self._json(res, st)
        if path == "/api/notify/test":
            topic = (body.get("topic") or load_config().get("ntfy_topic") or "").strip()
            ok = notifications.send_ntfy(topic, "Jarvis Alert", body.get("message") or "Your phone notifications are live, sir.", body.get("url", ""))
            return self._json({"ok": ok, "error": "" if ok else "Set a valid ntfy topic first."})
        if path == "/api/config":
            cfg = load_config()
            # Clean pasted keys: drop hidden/terminal characters, and if one key was pasted several times keep the first copy.
            def _ck(v):
                v = re.sub(r"[\x00-\x20\x7f]", "", str(v or ""))
                for pat in (r"gsk_[A-Za-z0-9]{52}", r"sk-or-v1-[a-f0-9]{64}", r"AIza[0-9A-Za-z_\-]{35}", r"sk-ant-[A-Za-z0-9_\-]{20,}"):
                    m = re.findall(pat, v)
                    if m: return m[0]
                return v
            for _k in ("town_api_key", "groq_api_key", "openrouter_api_key", "shadow_api_key"):
                if body.get(_k): body[_k] = _ck(body[_k])
            if "town_provider" in body: cfg.setdefault("town", {})["provider"] = body["town_provider"]
            if "town_model" in body: cfg.setdefault("town", {})["model"] = body["town_model"]
            if "vision_model" in body: cfg.setdefault("town", {})["vision_model"] = body["vision_model"]
            if body.get("town_api_key"): cfg.setdefault("town", {})["api_key"] = body["town_api_key"].strip()
            if body.get("groq_api_key"): cfg["groq_api_key"] = body["groq_api_key"].strip()
            if body.get("openrouter_api_key"): cfg["openrouter_api_key"] = body["openrouter_api_key"].strip()
            if body.get("shadow_api_key"): cfg.setdefault("shadow", {})["api_key"] = body["shadow_api_key"].strip()
            if "shadow_base" in body: cfg.setdefault("shadow", {})["api_base"] = body["shadow_base"].strip()
            if "ntfy_topic" in body: cfg["ntfy_topic"] = body["ntfy_topic"].strip()
            if "shadow_model" in body: cfg.setdefault("shadow", {})["model"] = body["shadow_model"].strip()
            _tmp = CONFIG_PATH.with_suffix(".json.tmp"); _tmp.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8"); os.replace(_tmp, CONFIG_PATH)  # atomic: never half-written
            return self._json({"ok": True})
        if path == "/focus/start": return self._json(FOCUS_ENGINE.start_session(minutes=body.get("minutes", 30), from_jarvis=bool(body.get("from_jarvis", True))))
        if path == "/focus/sensor": FOCUS_ENGINE.update_sensor(app_id=body.get("app_id", ""), host=body.get("host", ""), is_browser=bool(body.get("is_browser", True)), is_home=bool(body.get("is_home", False)), app_readable=bool(body.get("app_readable", True)), tab_read_status=body.get("tab_read_status", "ok"), display_name=body.get("display_name", ""), is_normal_window=bool(body.get("is_normal_window", True))); return self._json({"ok": True})
        if path == "/focus/retarget": return self._json(FOCUS_ENGINE.retarget(from_card=bool(body.get("from_card", False)), app_id=body.get("app_id", ""), host=body.get("host", ""), is_browser=bool(body.get("is_browser", True)), is_home=bool(body.get("is_home", False))))
        if path == "/focus/command": return self._json(FOCUS_ENGINE.command(body.get("kind", ""), body.get("value", 0)))
        if path == "/focus/intent": return self._json(FOCUS_ENGINE.set_intent(body.get("intent", "")))
        if path == "/focus/eyes": FOCUS_ENGINE.update_eyes(present=bool(body.get("present", True)), head_down=bool(body.get("head_down", False)), slouched=bool(body.get("slouched", False))); return self._json({"ok": True})
        if path == "/focus/diff": FOCUS_ENGINE.update_diff(body.get("diff", 0), bool(body.get("gated", False))); return self._json({"ok": True})
        return self._json({"error": "Not found"}, 404)

class Server(socketserver.ThreadingMixIn, http.server.HTTPServer): allow_reuse_address = True


def _reminder_loop():
    while True:
        time.sleep(30)
        try: notifications.check_due_reminders(TOWN_DB, load_config().get("ntfy_topic", ""))
        except Exception: pass

if __name__ == "__main__":
    init_storage()
    notifications.init_tables(TOWN_DB)
    threading.Thread(target=_reminder_loop, daemon=True).start()
    with Server((os.environ.get("HOST", "127.0.0.1"), PORT), Handler) as h:
        print(f"Page 1 (Jarvis + Brain): http://localhost:{PORT}/")
        print(f"Page 2 (Village Map):    http://localhost:{PORT}/village")
        h.serve_forever()
