# Jarvis Roadmap

Do one part per session. Run `/clear` between parts and start with: "Do Part N from notes/jarvis-roadmap.md".

## Current layout (as of 2026-11-14)
- `/` and `/jarvis` → `viewer/index.html`: Jarvis + moving galaxy (talk, voice, screen vision, setup)
- `/dashboard` → `viewer/hud.html`: crew HUD with live telemetry and deliverable approvals
- `/village` → `index.html` (2D town, character art via `js/sims.js`)
- `/city.html`: 3D city. All 6 crew are independent agents in `js/city3d.js` (`agents`, `stepAgent`, `syncAgents` polls `/village/state` every 3s: working → own building, meeting → meeting spot, idle → wander). Take control of anyone where they stand (top-bar picker or C key). The one you leave resumes its own goals. Models are in `js/characters3d.js` (`V.LOOKS`)
- Idea for later: agents chatting when they meet, and visible "inside working" (lights on in their building)
- Voice: `js/voice.js` records → `/api/stt` (`jarvis_router.transcribe`, Gemini first, Groq Whisper backup) → `/jarvis/talk`
- Preflight: `python3 preflight.py` must stay 9/9. It checks that `/` contains `<div id="graph">`

## Part 1: Voice works ✅ DONE
- Added the missing `/api/stt` route. Tested: generated speech round-trips to text.
- Optional later: hands-free wake word ("Jarvis…") without pressing Talk.

## Part 2: Claude brain + Iron Man personality ✅ DONE
- `server.py handle_chat` → `core_llm.claude_brain()` runs `claude -p` (Sonnet, signed-in plan), read-only tools: WebSearch, WebFetch, Read, Glob, Grep, with `--add-dir ~`. Gemini is the fallback if Claude fails.
- Persona `JARVIS_CLAUDE_PROMPT` (server.py). Replies start `SAY: …` (spoken), then on-screen details; `split_spoken()` parses them.
- Config: `"brain": "gemini"` in config.json turns Claude off; `"claude_model"` changes the model (default `sonnet`).
- Front page says "Right away, sir" if a reply takes >3s. Web questions take ~30s, chat/notes ~6s.
- Crew routing (`jarvis_router.detect_villager`) now needs the name addressed ("ask Malik…"). Crew villagers still run on Gemini.

## Part 3: Jarvis fixes the computer and himself ✅ DONE
- `~/ai-village` is now its own git repo. `.gitignore` keeps out `config.json` (API keys), `*.db`, `__pycache__/` and `.jarvis/` (job status, backups, logs).
- `jarvis_actions.py` does the work. In `handle_jarvis_talk`, proceed/cancel/undo/restart are checked first, then the crew, then action requests ("fix…", "change…", "can you fix…"). Questions like "how do I fix…" still go to chat.
- Plan: read-only `claude_brain` gives a spoken plan ending "Shall I proceed, sir?" and lists FILES and OUTSIDE. The plan waits 15 minutes for an answer.
- "proceed" / "go ahead" / "do it": Jarvis commits a snapshot, then runs a background job, `claude -p --restricted`, with Read, Edit, Write, Glob, Grep and Bash.
  - File tools are limited to `~/ai-village`.
  - Blocked: sudo, rm -r, git, kill and pkill.
  - The job stops after 10 minutes.
  - The front page polls `/api/action/status` while it runs.
- If a `.py` file changed, Jarvis imports every module first. If that fails he rolls back to the snapshot. If it passes he commits `Jarvis: <request>` and restarts himself (`os.execv`).
- Plans that reach outside the folder (for example `~/.bashrc` for "fix my terminal") need "proceed, home folder allowed". The outside files are copied to `.jarvis/backups/<job>/` first.
- "undo that" reverts the latest Jarvis commit that hasn't been undone yet. "restart yourself" restarts after the import check. "cancel" drops the plan.
- During screen share, these phrases go to `/jarvis/talk` instead of vision.
- Tested on port 4711:
  - plan → proceed → edit → commit → restart
  - undo, then a second undo finds nothing left
  - a change that breaks on import gets rolled back
  - preflight 9/9
- Planning takes ~60s and a small fix ~40s.
- Roadmap parts: "Do Part N from notes/jarvis-roadmap.md" (or "do / build / work on part|step|phase …") reads the notes file and plans the whole part. A part already marked done gets "already done, sir". The job runs up to 30 minutes, follows the file's rules (preflight 9/9) and marks the part ✅ DONE at the end. If it runs out of time, the half-done work is committed so "undo that" can remove it.

## Part 4: Living 3D galaxy + ship migration ✅ DONE
- `js/galaxy3d.js` draws the galaxy on its own WebGL canvas `#galaxy3d` (z-index 0) behind the notes graph `#graph`, using the local `lib/three.bundle.js`.
  - A rotating 4-arm particle spiral with a warm core glow and nebula clouds along the arms
  - A distant star shell
  - Three layers of stars streaming past the camera (near and fast to far and slow)
  - The camera slowly orbits, moving in and out and above and below the disc
- Ship migration: fleets fly in formation on curved, closed CatmullRom lanes. Each ship has a fading engine trail in its fleet's colour.
- HD/Fast button (⚡/✨) in the top bar, saved in localStorage.
  - Fast is the default on small machines: 16k particles, 28 ships, 0.75× resolution, 30 fps.
  - HD: 60k particles, 91 ships, up to 1.5× resolution, 60 fps.
  - The animation pauses when the tab is hidden. With reduced motion turned on it runs at 0.25× speed.
- 🎨 changes the galaxy's colours along with the graph's.
- Fallback: if WebGL is missing, a shader fails or the GPU context is lost, the old photo and twinkle canvas come back instead of a black screen.
- Load order matters: three.js loads AFTER 3d-force-graph, because that library adopts `window.THREE` if it already exists.
- Tested in Node with the real three.js and only the GPU faked: no NaNs, CPU ~1 ms/frame on Fast and ~4 ms on HD, no leaks when switching quality or palette, nothing drawn in a hidden tab. Preflight 9/9.
- Not yet checked: how it looks on a real GPU (there's no browser in the Linux container).
