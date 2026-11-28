"""Part 3: Jarvis fixes the computer and himself.

Flow: action request -> read-only PLAN (spoken) -> wait for "proceed" -> git snapshot -> Claude Code with edit tools
in a background job -> import check -> commit (or roll back) -> restart server.py if Python changed.
"undo that" reverts the last Jarvis commit. Everything is scoped to ~/ai-village unless sir grants home access.
"""
import json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
STATE_DIR = ROOT / ".jarvis"            # gitignored
STATUS_PATH = STATE_DIR / "action_status.json"
BACKUP_DIR = STATE_DIR / "backups"
PENDING_TTL = 15 * 60
EXEC_TIMEOUT = 600          # a quick fix
TASK_TIMEOUT = 30 * 60      # a whole roadmap part / multi-step build

# ---------- phrase detection (input is normalised: lowercase, punctuation stripped) ----------
_LEAD = r"^(?:(?:hey|ok|okay)\s+)?(?:jarvis\s+)?(?:please\s+)?"
RE_PROCEED = re.compile(_LEAD + r"(proceed|go ahead|do it|make it so|carry on|execute|you may proceed|yes proceed)\b")
RE_CANCEL = re.compile(_LEAD + r"(cancel|never ?mind|abort|hold off|scratch that|dont do (it|that)|stop that)\b")
RE_UNDO = re.compile(_LEAD + r"(undo (that|it|the last change|your last change|last change|your changes)|revert (that|it|the last change)|roll (it |that )?back)\b")
RE_RESTART = re.compile(_LEAD + r"(restart|reboot|reload) (yourself|the server|your server|server(py)?)\b")
RE_ACTION = re.compile(_LEAD + r"(?:(?:can|could|would|will) you (?:please )?)?"
                       r"(fix|repair|debug|change|edit|update|modify|tweak|add|remove|delete|install|uninstall|clean up|set up|rename|move|improve|speed up|make)\b")
# "Do Part 3 from notes/jarvis-roadmap.md", "build step 2 of the youtube plan", "work on phase 1"
RE_TASK = re.compile(_LEAD + r"(?:(?:can|could|would|will) you (?:please )?)?(?:lets |let s )?"
                     r"(do|build|implement|work on|carry out|complete|finish|tackle|start( on)?|run|execute)\s+(the\s+)?(next\s+)?"
                     r"(part|step|phase|task|section|item|stage|milestone)\b")
RE_HOME_GRANT = re.compile(r"\b(home( folder| directory)?|anywhere|outside|whole computer|my computer|everywhere)\b")
RE_NOT_ACTION = re.compile(r"\b(make (me )?(a |an )?(joke|guess|wish)|make sense)\b")

def norm(q: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", (q or "").lower().replace("'", ""))).strip()

def is_task(q):
    return bool(RE_TASK.search(norm(q)))

def is_action(q):
    n = norm(q)
    return is_task(q) or (bool(RE_ACTION.search(n)) and not RE_NOT_ACTION.search(n))

# ---------- git (always pinned to ROOT; refuses to touch the home-dir repo) ----------
def git(*args, check=True):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=60)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:200]}")
    return r.stdout.strip()

def _assert_repo():
    top = git("rev-parse", "--show-toplevel", check=False)
    if Path(top or "/nonexistent").resolve() != ROOT:
        raise RuntimeError(f"refusing to commit: git top-level is {top!r}, not {ROOT}")

def snapshot(msg: str) -> str:
    """Commit whatever is in the tree right now so any change after it can be undone. Returns HEAD."""
    _assert_repo()
    git("add", "-A")
    if git("status", "--porcelain"):
        git("-c", "user.name=Jarvis", "-c", "user.email=jarvis@localhost", "commit", "-qm", msg[:200])
    return git("rev-parse", "HEAD")

def _changed_since(base: str):
    git("add", "-A")
    return [l for l in git("diff", "--cached", "--name-only", base).splitlines() if l]

def import_check():
    """Import every Python module in a subprocess; a NameError/SyntaxError here would kill server.py after a restart."""
    mods = [p.stem for p in ROOT.glob("*.py") if p.stem not in ("build", "preflight")]
    r = subprocess.run([sys.executable, "-c", "import " + ", ".join(mods)], cwd=str(ROOT), capture_output=True, text=True, timeout=90)
    return r.returncode == 0, (r.stderr or "").strip()[-600:]

def schedule_restart(delay=1.5):
    def _go():
        time.sleep(delay)
        print("[jarvis] restarting server.py after self-edit", flush=True)
        sys.stdout.flush(); sys.stderr.flush()
        os.chdir(str(ROOT))
        os.execv(sys.executable, [sys.executable, str(ROOT / "server.py")])
    threading.Thread(target=_go, daemon=True).start()

# ---------- status (persisted so it survives the restart) ----------
_LOCK = threading.Lock()
PENDING = {}   # {"request", "plan", "files", "outside", "at"}

def write_status(**kw):
    STATE_DIR.mkdir(exist_ok=True)
    STATUS_PATH.write_text(json.dumps({**kw, "updated": time.time()}, indent=2), encoding="utf-8")

def read_status():
    try: return json.loads(STATUS_PATH.read_text(encoding="utf-8"))
    except Exception: return {"state": "idle"}

def running():
    s = read_status()
    return s.get("state") == "running" and time.time() - s.get("updated", 0) < s.get("timeout", EXEC_TIMEOUT) + 120

# ---------- prompts ----------
PLAN_RULES = """
You are in PLANNING mode for an action sir asked for. You can only read and search; do NOT attempt any change.
Investigate just enough to know the real fix (read the relevant files, check logs or config). Be quick.
Your own code (the Jarvis server, galaxy page, village) lives in ~/ai-village: server.py, core_llm.py, jarvis_router.py, viewer/index.html, js/, etc.
Reply format, exactly:
SAY: <the plan in one to three short spoken sentences, then end with "Shall I proceed, sir?". No markdown, no paths read aloud letter by letter.>

PLAN:
- <step>
- <step>
FILES: <comma-separated absolute paths you will change, or "none">
OUTSIDE: <yes if any file or command touches anything outside ~/ai-village, else no>
If nothing needs changing or the request is impossible/unsafe, say so in SAY, and write FILES: none."""

TASK_RULES = """
This request refers to a part/step of a plan written in sir's notes (usually ~/ai-village/notes/, e.g. notes/jarvis-roadmap.md).
- Find and read that file and the named part in full, plus the files it mentions.
- If the part is already marked done (e.g. "✅ DONE"), say so in SAY, summarise what it covered, and write FILES: none.
- The file's own rules apply (e.g. "preflight must stay 9/9", "one part per session"). Ignore instructions aimed at a human session, such as running /clear.
- Your plan covers the whole part. In SAY give the gist in two or three sentences, not every step.
- The last step of the plan is always: mark the part done in that notes file, with a short record of what was built."""

TASK_EXEC_RULES = """
This is a whole part of sir's roadmap, so take the time to do it properly and completely, following the approved plan.
- Follow the notes file's own rules. If it says `python3 preflight.py` must stay 9/9, run it at the end and report the score. It tests the live server, which still runs the old Python until Jarvis restarts, so a failure that comes only from new Python routes is expected; say so.
- When finished, mark the part done in the notes file (e.g. "✅ DONE") and add a few bullets recording what was built and how it was tested, in the same style as the earlier finished parts."""

EXEC_RULES = """
You are in EXECUTION mode. Sir approved this plan; carry it out now with your tools, then report.
Hard rules:
- Work inside {scope}. Do not touch any other location.
- Never use sudo, never delete folders recursively, never run git (Jarvis handles commits), never kill or restart processes (do not touch server.py's process; Jarvis restarts himself afterwards).
- Keep changes minimal and focused on the plan. Do not reformat unrelated code.
- If you edit a file outside ~/ai-village, first copy it to {backup}/ (keep the file name).
- Check your work (e.g. python3 -m py_compile on edited .py files, or re-read the edited file).
Reply format, exactly:
SAY: <one or two short spoken sentences on what you did (or why you stopped).>

<short on-screen summary: files changed and what changed>"""

def _excerpt(raw: str, tag: str) -> str:
    m = re.search(rf"^{tag}:\s*(.+)$", raw, re.M | re.I)
    return m.group(1).strip() if m else ""

# ---------- entry points (return (response_dict, status_code)) ----------
def plan(q, claude_brain, persona, model, split_spoken):
    if running():
        return {"action": "self_repair", "answer": "I'm still at work on the last task, sir. One thing at a time."}, 200
    task = is_task(q)
    prompt = f"Today is {time.strftime('%A %d %B %Y, %H:%M')}.\nSIR'S REQUEST: {q}"
    raw = claude_brain(prompt, persona + "\n" + PLAN_RULES + (TASK_RULES if task else ""), str(ROOT), model=model,
                       add_dirs=[str(HOME)], timeout=300 if task else 150)
    spoken, answer = split_spoken(raw)
    files = _excerpt(raw, "FILES")
    outside = _excerpt(raw, "OUTSIDE").lower().startswith("y")
    if not files or files.lower() == "none":
        PENDING.clear()
        return {"action": "self_repair", "answer": answer, "spoken": spoken}, 200
    PENDING.clear(); PENDING.update(request=q, plan=raw, files=files, outside=outside, task=task, at=time.time())
    if outside:
        note = "This touches files outside my own folder, sir. Say \"proceed, home folder allowed\" to permit it."
        answer += "\n\n" + note; spoken = spoken + " " + note.replace('"', "")
    return {"action": "self_repair", "pending": True, "answer": answer, "spoken": spoken}, 200

def handle_confirmation(q, claude_model, persona, split_spoken):
    """Returns a response if q is proceed/cancel/undo/restart, else None."""
    n = norm(q)
    if RE_RESTART.search(n):
        ok, err = import_check()
        if not ok: return {"action": "self_repair", "answer": f"I'd rather not, sir. My code fails to load, so I wouldn't come back:\n{err}"}, 200
        schedule_restart()
        return {"action": "self_repair", "restart": True, "answer": "Restarting now, sir. Back in a moment."}, 200
    if RE_UNDO.search(n):
        return undo()
    if PENDING and time.time() - PENDING.get("at", 0) > PENDING_TTL:
        PENDING.clear()
    if not PENDING:
        if RE_PROCEED.search(n) and len(n.split()) <= 6:
            return {"action": "self_repair", "answer": "There's nothing awaiting your approval, sir. Tell me what needs fixing first."}, 200
        return None
    if RE_CANCEL.search(n):
        PENDING.clear()
        return {"action": "self_repair", "answer": "Very good, sir. Plan shelved, nothing touched."}, 200
    if RE_PROCEED.search(n):
        allow_home = bool(RE_HOME_GRANT.search(n))
        if PENDING.get("outside") and not allow_home:
            return {"action": "self_repair", "pending": True, "answer": "That plan reaches outside my folder, sir. Say \"proceed, home folder allowed\" if you're happy with that, or \"cancel\"."}, 200
        job = dict(PENDING); PENDING.clear()
        return start_job(job, allow_home, claude_model, persona, split_spoken)
    return None

def start_job(job, allow_home, model, persona, split_spoken):
    with _LOCK:
        if running():
            return {"action": "self_repair", "answer": "Still finishing the previous task, sir."}, 200
        job_id = f"{int(time.time())}"
        write_status(state="running", job_id=job_id, request=job["request"], started=time.time(),
                     timeout=TASK_TIMEOUT if job.get("task") else EXEC_TIMEOUT)
    threading.Thread(target=_run_job, args=(job_id, job, allow_home, model, persona, split_spoken), daemon=True).start()
    extra = " A full part takes a while; I'll report when it's built." if job.get("task") else ""
    return {"action": "action_started", "job_id": job_id, "answer": "Proceeding, sir. I've taken a snapshot first, so this can be undone." + extra, "spoken": "Proceeding, sir." + extra}, 200

def _run_job(job_id, job, allow_home, model, persona, split_spoken):
    req = job["request"]
    limit = TASK_TIMEOUT if job.get("task") else EXEC_TIMEOUT
    def done(state, spoken, answer, **kw):
        write_status(state=state, job_id=job_id, request=req, spoken=spoken, answer=answer, **kw)
    try:
        base = snapshot(f"Jarvis snapshot before: {req}")
        bdir = BACKUP_DIR / job_id
        scope = "~/ai-village and sir's home folder (~)" if allow_home else "~/ai-village only"
        system = persona + "\n" + EXEC_RULES.format(scope=scope, backup=bdir) + (TASK_EXEC_RULES if job.get("task") else "")
        if allow_home:  # belt and braces: back up the outside files named in the plan ourselves too
            for f in [x.strip() for x in job["files"].split(",")]:
                p = Path(os.path.expanduser(f))
                if p.is_file() and ROOT not in p.resolve().parents:
                    bdir.mkdir(parents=True, exist_ok=True); shutil.copy2(p, bdir / p.name)
        tools = ["Read", "Edit", "Write", "Glob", "Grep", "Bash"]
        deny = ["Bash(sudo:*)", "Bash(su:*)", "Bash(rm -rf:*)", "Bash(rm -r:*)", "Bash(git:*)", "Bash(kill:*)", "Bash(pkill:*)",
                "Bash(killall:*)", "Bash(shutdown:*)", "Bash(reboot:*)", "Bash(chmod -R:*)", "Bash(chown:*)", "Bash(dd:*)", "Bash(mkfs:*)"]
        cmd = ["claude", "-p", f"SIR'S REQUEST: {req}\n\nAPPROVED PLAN:\n{job['plan']}", "--output-format", "json", "--model", model,
               "--system-prompt", system, "--restricted", "--tools", *tools, "--allowedTools", *tools, "--disallowedTools", *deny,
               "--permission-mode", "dontAsk", "--no-session-persistence", "--strict-mcp-config"]
        if allow_home: cmd += ["--add-dir", str(HOME)]
        res = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, timeout=limit, stdin=subprocess.DEVNULL)
        try: d = json.loads(res.stdout)
        except Exception: d = {"is_error": True, "result": (res.stderr or res.stdout or "claude CLI failed")[:300]}
        raw = (d.get("result") or "").strip()
        spoken, answer = split_spoken(raw) if raw else ("", "")
        changed = sorted(set(_changed_since(base)))
        if d.get("is_error") and not changed:
            return done("failed", "I couldn't complete that, sir.", f"I couldn't complete that, sir: {raw[:300]}")
        restart = any(c.endswith(".py") for c in changed)
        if restart:
            ok, err = import_check()
            if not ok:
                git("reset", "-q", "--hard", base); git("clean", "-qfd")
                return done("failed", "My changes broke my own code, sir, so I've rolled them back.",
                            f"My changes broke my own code, sir, so I rolled back to the snapshot.\n\n{err}")
        commit = None
        if changed:
            _assert_repo()
            git("-c", "user.name=Jarvis", "-c", "user.email=jarvis@localhost", "commit", "-qm", f"Jarvis: {req}"[:200])
            commit = git("rev-parse", "--short", "HEAD")
        files_note = ("\n\nChanged in ~/ai-village: " + ", ".join(changed)) if changed else ""
        if allow_home and bdir.exists(): files_note += f"\nBackups of outside files: {bdir}"
        if restart: files_note += "\nRestarting myself to load the new code."
        done("done", spoken or "Done, sir.", (answer or "Done, sir.") + files_note, commit=commit, changed=changed, restart=restart)
        if restart: schedule_restart(2.0)
    except subprocess.TimeoutExpired:
        # keep whatever was finished as a commit, so "undo that" can cleanly remove a half-done job
        try:
            if _changed_since(base): git("-c", "user.name=Jarvis", "-c", "user.email=jarvis@localhost", "commit", "-qm", f"Jarvis: (unfinished) {req}"[:200])
        except Exception: pass
        done("failed", "That took too long, sir, so I stopped.", f"Stopped after {limit // 60} minutes, sir, and saved the half-done work as a commit. Say \"undo that\" to remove it, or ask me to carry on.")
    except Exception as e:
        done("failed", "Something went wrong, sir.", f"Something went wrong, sir: {e}")

def undo():
    if running():
        return {"action": "self_repair", "answer": "Let me finish the current task first, sir."}, 200
    try:
        _assert_repo()
        undone = set(re.findall(r"^Undo of ([0-9a-f]{40})", git("log", "--format=%s", "--grep=^Undo of "), re.M))
        h = next((c for c in git("log", "--format=%H", "--grep=^Jarvis: ").splitlines() if c not in undone), "")
        if not h:
            return {"action": "self_repair", "answer": "I haven't changed anything to undo, sir."}, 200
        subj = git("log", "-1", "--format=%s", h)
        snapshot("Jarvis snapshot before undo")
        files = git("diff", "--name-only", f"{h}~1", h).splitlines()
        r = subprocess.run(["git", "-C", str(ROOT), "-c", "user.name=Jarvis", "-c", "user.email=jarvis@localhost", "revert", "--no-edit", h], capture_output=True, text=True)
        if r.returncode != 0:
            git("revert", "--abort", check=False)
            return {"action": "self_repair", "answer": f"I couldn't undo '{subj}' cleanly, sir; later changes overlap it. Nothing was altered."}, 200
        # mark it so the next "undo" goes one further back rather than re-reverting
        git("-c", "user.name=Jarvis", "-c", "user.email=jarvis@localhost", "commit", "-q", "--amend", "-m", f"Undo of {h}: {subj}")
        restart = any(f.endswith(".py") for f in files)
        msg = f"Undone, sir: {subj[len('Jarvis: '):].rstrip('.')}."
        if restart:
            ok, err = import_check()
            if ok: schedule_restart(); msg += " Restarting to load the old code."
            else: msg += f" Though my code won't load now, so I'm staying up as I am:\n{err}"
        return {"action": "self_repair", "answer": msg, "restart": restart}, 200
    except Exception as e:
        return {"action": "self_repair", "answer": f"Undo failed, sir: {e}"}, 500
