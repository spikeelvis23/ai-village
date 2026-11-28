import hashlib, json, threading, time
from datetime import datetime
from pathlib import Path

# NAMED KNOBS (Tune from field numbers only)
TICK_INTERVAL_SEC = 1.0
DRIFT_GRACE_MS = 800
DEFAULT_NAG_CADENCE_SEC = 30
SETTLE_TICKS_REQUIRED = 2
DEFERRED_FALLBACK_SEC = 45
CLEAN_STREAK_MIN_PCT = 85.0
ENABLE_DISTRACTION_NAMING = True
RELIEF_VALVE_SEC = 180

DISTRACTION_HOST_MAP = {
    "instagram.com": "Instagram", "www.instagram.com": "Instagram",
    "youtube.com": "YouTube", "www.youtube.com": "YouTube", "m.youtube.com": "YouTube",
    "x.com": "X", "twitter.com": "X", "reddit.com": "Reddit", "www.reddit.com": "Reddit",
    "tiktok.com": "TikTok", "www.tiktok.com": "TikTok", "netflix.com": "Netflix",
    "mail.google.com": "Gmail", "slack.com": "Slack", "discord.com": "Discord",
}
TIER_POOLS_NAMED = {
    1: ["Sir, {site} can wait.", "I believe {site} is a detour, sir.", "Unless {site} is on the payroll, return to your task.", "Sir, {site} will still be there after the bell."],
    2: ["Twice into {site}, sir. It is starting to look deliberate.", "Another visit to {site}? Momentum is fragile, sir.", "Back to {site}, sir.", "We appear to be orbiting {site} rather closely, sir."],
    3: ["Third time in {site}, sir. The detours are becoming the project.", "At this point {site} deserves a Village house, sir.", "Sir, {site} has claimed most of this block.", "I must insist, sir — step away from {site}."],
}
TIER_POOLS_NAMELESS = {
    1: ["Sir, you have drifted off target.", "That is not your locked target, sir.", "You wandered off target, sir.", "Back to the task at hand, sir."],
    2: ["Drifting again, sir.", "Another detour, sir. Shall we return?", "Your work tab misses you, sir.", "Focus is slipping, sir."],
    3: ["Repeated detours, sir.", "The clock is running while attention is afield.", "Return to your locked target, sir.", "Third escalation, sir — salvage this sprint."],
}
DRILL_SERGEANT_NAMED = ["Drop {site} immediately, sir!", "Eyes front! {site} is unauthorized!", "Close {site} right now!", "Leave {site} and finish the sprint!"]
LEDGER_ALLOWED_KEYS = ("timestamp", "planned_minutes", "active_minutes", "on_target_minutes", "drifts", "seconds_adrift", "percent", "completed")
STATE_ALLOWED_KEYS = (
    "active", "paused", "deferred", "settle_ticks", "has_app_target", "has_tab_target",
    "on_target", "on_target_tab", "on_target_eyes", "planned_sec", "remaining_sec",
    "active_sec", "on_target_sec", "seconds_adrift", "drifts", "nag_cadence_sec",
    "snoozed", "excused", "intent_set", "intent_window_open", "relief_active",
    "eyes_present", "eyes_head_down", "eyes_slouched", "streak", "callout_seq",
)

def hash_identity(raw: str) -> str:
    return hashlib.sha256((raw or "").encode("utf-8")).hexdigest()

def spoken_label_for_host(host: str) -> str:
    h = (host or "").strip().lower().split(":")[0]
    return "" if not h else DISTRACTION_HOST_MAP.get(h, h[4:] if h.startswith("www.") else h)

class FocusSessionEngine:
    def __init__(self, ledger_path: Path):
        self.ledger_path = ledger_path
        self.lock = threading.Lock()
        self._thread = None
        self._stop_evt = threading.Event()
        self._target_app_hash = self._target_tab_hash = self._candidate_app_hash = self._candidate_tab_hash = None
        self._latest_sensor = {"app_hash": None, "tab_hash": None, "is_browser": False, "is_home": True, "app_readable": False, "tab_read_status": "none", "ephemeral_label": "", "ts": 0.0}
        self._last_normal_sensor = {"app_hash": None, "tab_hash": None}
        self._eyes = {"present": True, "head_down": False, "slouched": False, "ts": 0.0}
        self.active = self.paused = self.deferred = self.drill_mode = self.intent_window_open = False
        self.settle_ticks = self.planned_sec = self.remaining_sec = self.active_sec = self.on_target_sec = self.seconds_adrift = self.drifts = 0
        self.nag_cadence_sec = DEFAULT_NAG_CADENCE_SEC
        self._intent_text = ""
        self._on_target_tab = self._on_target_eyes = True
        self._in_drift = self._excused_until_return = False
        self._drift_started_at = self._last_callout_at = self._snooze_until = self._relief_until = self._deferred_started_at = 0.0
        self._last_pixel_diff, self._last_pixel_gate = 0.0, False
        self._pool_idx = self._callout_seq = 0
        self._pending_callout = ""
        self.streak = self._load_streak()

    def _load_streak(self) -> int:
        if not self.ledger_path.is_file(): return 0
        s = 0
        try:
            for r in reversed(json.loads(self.ledger_path.read_text(encoding="utf-8"))):
                if r.get("completed") and float(r.get("percent", 0)) >= CLEAN_STREAK_MIN_PCT: s += 1
                else: break
        except Exception: return 0
        return s

    def start_thread(self):
        if self._thread and self._thread.is_alive(): return
        self._stop_evt.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self):
        while not self._stop_evt.is_set():
            time.sleep(TICK_INTERVAL_SEC)
            self.tick(now=time.time())

    def start_session(self, minutes: int = 30, from_jarvis: bool = True, now: float = None):
        now = now or time.time()
        with self.lock:
            self._target_app_hash = self._target_tab_hash = self._candidate_app_hash = self._candidate_tab_hash = None
            self.active, self.paused = True, False
            self.planned_sec = max(60, int(minutes) * 60)
            self.remaining_sec = self.planned_sec
            self.active_sec = self.on_target_sec = self.seconds_adrift = self.drifts = self.settle_ticks = 0
            self._in_drift = self._excused_until_return = False
            self._snooze_until = 0.0; self._intent_text = ""
            s = self._latest_sensor
            if (not from_jarvis) and (not s["is_home"]) and s["app_hash"] and (not s["is_browser"] or s["tab_hash"]):
                self.deferred = self.intent_window_open = False
                self._target_app_hash, self._target_tab_hash = s["app_hash"], (s["tab_hash"] if s["is_browser"] else None)
                msg = "Focus locked on, sir."
            else:
                self.deferred, self._deferred_started_at, self.intent_window_open = True, now, True
                msg = "Go to what you're working on and I'll lock on there. And what are we focusing on?"
            self._callout_seq += 1; self._pending_callout = msg
            self.start_thread()
            return {"ok": True, "message": msg, "state": self._public_state_unlocked(now)}

    def update_sensor(self, *, app_id: str = "", host: str = "", is_browser: bool = True, is_home: bool = False, app_readable: bool = True, tab_read_status: str = "ok", display_name: str = "", is_normal_window: bool = True, now: float = None):
        now = now or time.time()
        with self.lock:
            app_h = hash_identity(app_id or ("chrome" if is_browser else "desktop")) if app_readable else None
            tab_h = hash_identity(host) if (is_browser and host and not is_home) else None
            label = (spoken_label_for_host(host) if is_browser else (display_name or "").strip()) if (ENABLE_DISTRACTION_NAMING and not is_home) else ""
            self._latest_sensor = {"app_hash": app_h, "tab_hash": tab_h, "is_browser": bool(is_browser), "is_home": bool(is_home), "app_readable": bool(app_readable), "tab_read_status": tab_read_status, "ephemeral_label": label, "ts": now}
            if is_normal_window and is_browser and not is_home and tab_h:
                self._last_normal_sensor = {"app_hash": app_h, "tab_hash": tab_h}

    def update_eyes(self, *, present: bool, head_down: bool, slouched: bool, now: float = None):
        now = now or time.time()
        with self.lock:
            self._eyes = {"present": bool(present), "head_down": bool(head_down), "slouched": bool(slouched), "ts": now}

    def update_diff(self, diff_val: float, gated: bool):
        with self.lock: self._last_pixel_diff, self._last_pixel_gate = float(diff_val), bool(gated)

    def set_intent(self, intent_text: str):
        with self.lock:
            self._intent_text = (intent_text or "").strip()[:120]
            self.intent_window_open = False
            return {"ok": True, "reply": "Noted, sir."}

    def retarget(self, *, from_card: bool = False, app_id: str = "", host: str = "", is_browser: bool = True, is_home: bool = False, now: float = None):
        now = now or time.time()
        with self.lock:
            if not self.active: return {"ok": False, "error": "No active focus session."}
            if from_card:
                if not self._last_normal_sensor["app_hash"]: return {"ok": False, "error": "No normal browser tab observed yet."}
                self._target_app_hash, self._target_tab_hash = self._last_normal_sensor["app_hash"], self._last_normal_sensor["tab_hash"]
            elif is_home:
                self.deferred, self.settle_ticks, self._deferred_started_at = True, 0, now
                self._candidate_app_hash = self._candidate_tab_hash = None
                return {"ok": True, "deferred": True, "reply": "Go to it, sir — I'll lock on where you land."}
            else:
                self._target_app_hash = hash_identity(app_id or ("chrome" if is_browser else "desktop"))
                self._target_tab_hash = hash_identity(host) if (is_browser and host) else None
            self.deferred = self._in_drift = self._excused_until_return = False
            self._on_target_tab = True
            return {"ok": True, "deferred": False, "reply": "Locked on, sir."}

    def command(self, kind: str, value: int = 0, now: float = None):
        now = now or time.time()
        with self.lock:
            if not self.active and kind != "relief": return {"ok": False, "error": "No focus session active."}
            if kind == "snooze": self._snooze_until = now + max(5, int(value or 15)); return {"ok": True, "reply": f"Very well, sir — {int(value or 15)} seconds."}
            if kind == "excuse": self._excused_until_return, self._in_drift = True, False; return {"ok": True, "reply": "Understood, sir. Research excursion noted."}
            if kind == "nag_cadence": self.nag_cadence_sec = max(5, int(value or 30)); return {"ok": True, "reply": f"Cadence set to {self.nag_cadence_sec} seconds, sir."}
            if kind == "pause": self.paused = True; return {"ok": True, "reply": "Focus timer paused, sir."}
            if kind == "resume": self.paused = False; return {"ok": True, "reply": "Resuming focus session, sir."}
            if kind == "extend": add = max(60, int(value or 5) * 60); self.planned_sec += add; self.remaining_sec += add; return {"ok": True, "reply": f"Extended by {int(value or 5)} minutes, sir."}
            if kind == "relief": self._relief_until = now + RELIEF_VALVE_SEC; return {"ok": True, "reply": "Silencing all nudges for three minutes, sir."}
            if kind == "drill": self.drill_mode = bool(value); return {"ok": True, "reply": "Drill mode on." if self.drill_mode else "Butler tone restored, sir."}
            if kind in ("end", "abort"): return self._finish_unlocked(completed=(kind == "end"), now=now)
            return {"ok": False, "error": f"Unknown command: {kind}"}

    def _emit_callout(self, text: str, now: float):
        self._callout_seq += 1; self._pending_callout = text; self._last_callout_at = now

    def _pick_drift_line(self, label: str) -> str:
        tier, idx = min(3, max(1, self.drifts)), self._pool_idx; self._pool_idx += 1
        if self.drifts == 1 and self._intent_text and label and ENABLE_DISTRACTION_NAMING:
            return f"Sir — {label} does not look like '{self._intent_text}' to me."
        if self.drill_mode and label and ENABLE_DISTRACTION_NAMING:
            return DRILL_SERGEANT_NAMED[idx % len(DRILL_SERGEANT_NAMED)].format(site=label)
        if label and ENABLE_DISTRACTION_NAMING:
            p = TIER_POOLS_NAMED[tier]; return p[idx % len(p)].format(site=label)
        p = TIER_POOLS_NAMELESS[tier]; return p[idx % len(p)]

    def tick(self, now: float = None):
        now = now or time.time()
        with self.lock:
            if not self.active or self.paused: return
            s = self._latest_sensor; label = s.get("ephemeral_label", ""); s["ephemeral_label"] = ""
            if self.remaining_sec > 0: self.remaining_sec -= 1; self.active_sec += 1
            if self.deferred:
                if (not s["is_home"]) and s["app_hash"] and (not s["is_browser"] or s["tab_hash"]):
                    if s["app_hash"] == self._candidate_app_hash and s["tab_hash"] == self._candidate_tab_hash: self.settle_ticks += 1
                    else: self._candidate_app_hash, self._candidate_tab_hash, self.settle_ticks = s["app_hash"], s["tab_hash"], 1
                    if self.settle_ticks >= SETTLE_TICKS_REQUIRED:
                        self._target_app_hash, self._target_tab_hash, self.deferred, self._on_target_tab = self._candidate_app_hash, self._candidate_tab_hash, False, True
                        self._emit_callout("Locked on, sir.", now)
                elif now - self._deferred_started_at >= DEFERRED_FALLBACK_SEC and s["app_hash"]:
                    self._target_app_hash, self._target_tab_hash, self.deferred, self._on_target_tab = s["app_hash"], None, False, True
                    self._emit_callout("Locked on to your application, sir.", now)
                return
            on_tab = True if (s["is_home"] or not self._target_app_hash) else (s["app_hash"] == self._target_app_hash and (self._target_tab_hash is None or s["tab_hash"] == self._target_tab_hash))
            self._on_target_tab = on_tab
            self._on_target_eyes = not (self._eyes["head_down"] or self._eyes["slouched"])
            if on_tab:
                self._excused_until_return = self._in_drift = False; self.on_target_sec += 1
            elif not self._excused_until_return:
                if not self._in_drift: self._in_drift, self._drift_started_at = True, now
                else:
                    self.seconds_adrift += 1
                    if (now - self._drift_started_at) * 1000 >= DRIFT_GRACE_MS and now >= self._snooze_until and now >= self._relief_until:
                        if self._last_callout_at < self._drift_started_at or (now - self._last_callout_at >= self.nag_cadence_sec):
                            self.drifts += 1; self._emit_callout(self._pick_drift_line(label), now)
            if self.remaining_sec <= 0: self._finish_unlocked(completed=True, now=now)

    def _finish_unlocked(self, *, completed: bool, now: float):
        pm, am, om = round(self.planned_sec / 60, 1), round(self.active_sec / 60, 1), round(self.on_target_sec / 60, 1)
        pct = round((self.on_target_sec / self.active_sec) * 100, 1) if self.active_sec > 0 else 100.0
        entry = {"timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "planned_minutes": pm, "active_minutes": am, "on_target_minutes": om, "drifts": self.drifts, "seconds_adrift": self.seconds_adrift, "percent": pct, "completed": bool(completed)}
        rows = []
        if self.ledger_path.is_file():
            try: rows = json.loads(self.ledger_path.read_text(encoding="utf-8"))
            except Exception: rows = []
        rows.append(entry)
        self.ledger_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        self.active = False; self.streak = self._load_streak()
        rep = f"Session complete, sir: {om} of {pm} minutes on target ({pct}%), {self.drifts} drifts. Streak: {self.streak}."
        self._emit_callout(rep, now)
        return {"ok": True, "report": rep, "ledger": entry}

    def _public_state_unlocked(self, now: float) -> dict:
        st = {
            "active": self.active, "paused": self.paused, "deferred": self.deferred, "settle_ticks": self.settle_ticks,
            "has_app_target": self._target_app_hash is not None, "has_tab_target": self._target_tab_hash is not None,
            "on_target": bool(self._on_target_tab and self._on_target_eyes), "on_target_tab": self._on_target_tab,
            "on_target_eyes": self._on_target_eyes, "planned_sec": self.planned_sec, "remaining_sec": self.remaining_sec,
            "active_sec": self.active_sec, "on_target_sec": self.on_target_sec, "seconds_adrift": self.seconds_adrift,
            "drifts": self.drifts, "nag_cadence_sec": self.nag_cadence_sec, "snoozed": now < self._snooze_until,
            "excused": self._excused_until_return, "intent_set": bool(self._intent_text), "intent_window_open": self.intent_window_open,
            "relief_active": now < self._relief_until, "eyes_present": self._eyes["present"],
            "eyes_head_down": self._eyes["head_down"], "eyes_slouched": self._eyes["slouched"],
            "streak": self.streak, "callout_seq": self._callout_seq,
        }
        return {k: st[k] for k in STATE_ALLOWED_KEYS}

    def get_state(self):
        with self.lock:
            st = self._public_state_unlocked(time.time())
            c = self._pending_callout; self._pending_callout = ""
            return {"state": st, "callout": c}

    def get_diag(self):
        with self.lock:
            s = self._latest_sensor
            return {
                "app_readable": s["app_readable"], "is_browser": s["is_browser"], "tab_read_status": s["tab_read_status"],
                "front_is_jarvis": s["is_home"], "hash_present": bool(s["tab_hash"]), "lock_deferred": self.deferred,
                "settle_ticks": self.settle_ticks, "has_app_target": self._target_app_hash is not None,
                "has_tab_target": self._target_tab_hash is not None, "on_target_tab": self._on_target_tab,
                "on_target_eyes": self._on_target_eyes, "session_on": self.active,
                "tick_thread_alive": bool(self._thread and self._thread.is_alive()),
                "last_pixel_diff": self._last_pixel_diff, "last_pixel_gate": self._last_pixel_gate,
            }
