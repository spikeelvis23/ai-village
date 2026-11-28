import json, re, sqlite3, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

def init_tables(db_path: Path):
    with sqlite3.connect(db_path) as c:
        c.execute("""CREATE TABLE IF NOT EXISTS deliverables (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, actor TEXT, title TEXT,
            kind TEXT, summary TEXT, body TEXT, images_json TEXT, status TEXT, feedback TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS schedule_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, kind TEXT, title TEXT,
            due_date TEXT, due_time TEXT, notes TEXT, done INTEGER DEFAULT 0, notified INTEGER DEFAULT 0
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS chat_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, rating TEXT, question TEXT, answer TEXT, note TEXT
        )""")

def norm_time(t: str) -> str:
    m = re.match(r"^(\d{1,2})(?::(\d{2}))?\s*(am|pm)?$", (t or "").strip().lower())
    if not m: return "09:00"
    hh, mm, ap = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if ap == "pm" and hh < 12: hh += 12
    if ap == "am" and hh == 12: hh = 0
    return f"{hh % 24:02d}:{mm % 60:02d}"

def send_ntfy(topic: str, title: str, message: str, click_url: str = "") -> bool:
    topic = (topic or "").strip()
    if not topic: return False
    hdrs = {"Title": title[:80], "Priority": "default", "Tags": "robot"}
    if click_url: hdrs["Click"] = click_url
    req = urllib.request.Request(f"https://ntfy.sh/{urllib.parse.quote(topic)}", data=message.encode("utf-8"), headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=8) as r: return r.status in (200, 201, 204)
    except Exception: return False

def gcal_link(title: str, due_date: str, due_time: str, details: str = "") -> str:
    d = re.sub(r"[^0-9]", "", due_date or "") or datetime.now().strftime("%Y%m%d")
    t = norm_time(due_time).replace(":", "") + "00"
    end_h = str((int(t[:2]) + 1) % 24).zfill(2) + t[2:]
    return "https://calendar.google.com/calendar/render?" + urllib.parse.urlencode({"action": "TEMPLATE", "text": title, "dates": f"{d[:8]}T{t}/{d[:8]}T{end_h}", "details": details})

def save_deliverable(db_path: Path, actor: str, title: str, kind: str, summary: str, body: str, images=None) -> int:
    init_tables(db_path); ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with sqlite3.connect(db_path) as c:
        cur = c.execute("INSERT INTO deliverables (ts, actor, title, kind, summary, body, images_json, status, feedback) VALUES (?,?,?,?,?,?,?,?,?)",
                        (ts, actor, title[:120], kind, summary[:240], body, json.dumps(images or []), "pending_review", ""))
        return cur.lastrowid

def list_deliverables(db_path: Path):
    init_tables(db_path)
    with sqlite3.connect(db_path) as c:
        rows = c.execute("SELECT id, ts, actor, title, kind, summary, body, images_json, status, feedback FROM deliverables ORDER BY id DESC LIMIT 30").fetchall()
    return [{"id": r[0], "ts": r[1], "actor": r[2], "title": r[3], "kind": r[4], "summary": r[5], "body": r[6], "images": json.loads(r[7] or "[]"), "status": r[8], "feedback": r[9]} for r in rows]

def review_deliverable(db_path: Path, item_id: int, status: str, feedback: str = ""):
    init_tables(db_path)
    with sqlite3.connect(db_path) as c:
        c.execute("UPDATE deliverables SET status=?, feedback=? WHERE id=?", (status, feedback, int(item_id)))
        row = c.execute("SELECT actor, title, body FROM deliverables WHERE id=?", (int(item_id),)).fetchone()
    return row

def recent_deliverable_feedback(db_path: Path, actor: str, limit: int = 4) -> str:
    init_tables(db_path)
    with sqlite3.connect(db_path) as c:
        rows = c.execute("SELECT ts, title, status, feedback FROM deliverables WHERE lower(actor)=lower(?) AND (feedback!='' OR status='rejected') ORDER BY id DESC LIMIT ?", (actor, limit)).fetchall()
    if not rows: return ""
    lines = [f"- [{r[2]}] '{r[1]}': {r[3] or '(rejected without comment — be sharper & more concrete)'}" for r in rows]
    return "PAST FEEDBACK FROM SPIKE (apply this):\n" + "\n".join(lines)

def add_chat_feedback(db_path: Path, rating: str, question: str, answer: str, note: str = ""):
    init_tables(db_path)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with sqlite3.connect(db_path) as c:
        c.execute("INSERT INTO chat_feedback (ts, rating, question, answer, note) VALUES (?,?,?,?,?)", (ts, rating, (question or "")[:300], (answer or "")[:500], (note or "")[:500]))

def recent_chat_feedback(db_path: Path, limit: int = 5) -> str:
    init_tables(db_path)
    with sqlite3.connect(db_path) as c:
        rows = c.execute("SELECT rating, question, note FROM chat_feedback WHERE note!='' OR rating='down' ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    if not rows: return ""
    lines = [f"- ({r[0]}) on '{r[1][:80]}': {r[2] or 'User disliked this style/answer'}" for r in rows]
    return "RECENT USER FEEDBACK / CORRECTIONS (follow these):\n" + "\n".join(lines)

def add_schedule(db_path: Path, kind: str, title: str, due_date: str, due_time: str, notes: str = "") -> dict:
    init_tables(db_path)
    d = due_date or datetime.now().strftime("%Y-%m-%d"); t = norm_time(due_time)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with sqlite3.connect(db_path) as c:
        cur = c.execute("INSERT INTO schedule_items (ts, kind, title, due_date, due_time, notes) VALUES (?,?,?,?,?,?)", (ts, kind, title, d, t, notes))
        iid = cur.lastrowid
    return {"id": iid, "kind": kind, "title": title, "due_date": d, "due_time": t, "notes": notes, "done": False, "gcal_url": gcal_link(title, d, t, notes)}

def list_schedule(db_path: Path):
    init_tables(db_path)
    with sqlite3.connect(db_path) as c:
        rows = c.execute("SELECT id, kind, title, due_date, due_time, notes, done FROM schedule_items ORDER BY due_date ASC, due_time ASC").fetchall()
    return [{"id": r[0], "kind": r[1], "title": r[2], "due_date": r[3], "due_time": r[4], "notes": r[5], "done": bool(r[6]), "gcal_url": gcal_link(r[2], r[3], r[4], r[5])} for r in rows]

def check_due_reminders(db_path: Path, ntfy_topic: str):
    if not (ntfy_topic or "").strip(): return
    init_tables(db_path); now_d, now_t = datetime.now().strftime("%Y-%m-%d"), datetime.now().strftime("%H:%M")
    with sqlite3.connect(db_path) as c:
        due = c.execute("SELECT id, title, due_time, notes FROM schedule_items WHERE done=0 AND notified=0 AND due_date<=? AND due_time<=?", (now_d, now_t)).fetchall()
        for iid, title, dtime, notes in due:
            if send_ntfy(ntfy_topic, f"Jarvis Reminder ({dtime})", f"{title}" + (f" — {notes}" if notes else "")):
                c.execute("UPDATE schedule_items SET notified=1 WHERE id=?", (iid,))
