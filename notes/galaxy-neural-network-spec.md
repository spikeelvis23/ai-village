# Galaxy Neural Network — Build Spec (v2)

The improved prompt for Page 1's living galaxy. Written 2026-11-14 from Spike's request:
"replace my galaxy background with my 3 videos on a loop, with a sound bar; agents get ships, files are tasks, big files are planets and asteroids; every object is my neural network."

## Goal
Page 1 (`viewer/index.html`) becomes a living map of Spike's AI OS. Every object you see in space stands for something real: a folder, a file, or an agent doing real work. Nothing is decoration pretending to be data.

## 1. Video sky (background layer)
- Play the three clips `assets/galaxy/galaxy-loop-1.mp4`, `-2.mp4` and `-3.mp4` (5 s each, 768×512, with sound) as one endless playlist behind everything.
- Use two stacked `<video>` elements that crossfade (about 0.8 s) from one clip to the next, so the picture and the sound don't hard-cut.
- Load the clips as blob URLs, because the server has no Range support and this keeps looping smooth.
- The existing three.js galaxy (`js/galaxy3d.js`) stays on top with `mix-blend-mode: screen`, so its stars and nebula glow over the video. That's the "integrate into my moving galaxy" part. If WebGL is missing, the video still shows under the old photo fallback.
- A soft vignette and a slight darken keep the chat readable.

## 2. Sound bar
- A glass pill in the top bar with a speaker button (mute/unmute), a volume slider (0–100) and a 🎬 button to pause the video.
- The video starts muted, because browsers block autoplay with sound. The first tap anywhere, or any move of the slider, turns sound on at the saved volume.
- The volume and mute choice are remembered in this browser (`localStorage`).
- `?mute=1` keeps the video silent too.
- **Auto-duck:** while the mic is listening or Jarvis is speaking, the video goes silent so it can't leak into the mic and trigger speech-to-text. It comes back when idle.
- The video pauses when the tab is hidden, and stays paused for people who ask for reduced motion.

## 3. The neural network — what each object means
| Object | Means | Rule |
|---|---|---|
| ☀️ Burning star (blazing core, corona flares, plasma glow) | A **folder** (`root`, `notes`, `references`, `captures`…) | One star per folder. Each file in it is linked to its star. |
| 🪐 Gas giant with a ring | A **big file** (over 20 KB) | Size from the real byte count. |
| 🌍 Planet | A **medium file** (1.5–20 KB) | Rocky or ocean world, colored by folder. |
| ☄️ Asteroid | A **small file** (under 1.5 KB), or a new capture with no size yet | Lumpy rock with a faint glow. |
| 🚀 Starship + energy trail | A **real agent doing a real task** | Shown only when `/village/state` says `connected === true` and `status === 'working'`. Labeled with the agent name and task. It flies from its folder star around the file network. |
| 📦 Cargo beacon | A **finished deliverable** from `/api/dashboard` (newest 6) | Orbits the root star. Click it to open the deliverable card. |
| Links | The real connections between notes (from `build.py`) | Plasma particles flow along them. Clicking a node highlights its links. |

Honesty rule (NOTES.md): if no agent is working, no ships fly, and the HUD says "0 ships in flight". Idle agents are not drawn as working.

## 4. Data
- `build.py` adds `"bytes"` (real file size) to every node in `viewer/graph-data.js`.
- Nodes added later through `/remember` have no size, so they are treated as asteroids.
- Folder stars and ships are extra objects added only in the browser. They never change `GRAPH` indexes, so `flyTo(GRAPH.nodes[i])`, `/remember` and preflight keep working.

## 5. Look and feel
- All textures are drawn by code onto canvases (no downloads, no extra libraries) and shown as three.js sprites and meshes, built from the same THREE instance that 3d-force-graph uses.
- Palette cycling (🎨) recolors stars and planets.
- The "⚡ Fast" quality toggle still controls the galaxy3d layer.
- The layout works on a 1366×768 Chromebook and on a phone over Tailscale. The sound bar shrinks to an icon plus a short slider on narrow screens.

## 6. Don't break
- `server.py` stays on `0.0.0.0:4700`. Gemini stays the active lane. `voice.js` is untouched. `workspaces/shadow/` stays isolated.
- `index.html` (the village) and the building art are untouched.
- `<div id="graph">` stays, because preflight checks for it.

## 7. Verify
- `py_compile` on the Python files, and `preflight.py` passes 9/9.
- Each clip returns 200 `video/mp4`. `/`, `/village`, `/village/state` and `/api/dashboard` all load.

## v3 — Hands-on galaxy, home planet, live-action look (2026-11-15)
1. **Grab and move:** drag any star, planet, beacon or the home planet. It stays where you drop it (remembered per browser). Right-click lets it float again. Dragging pauses the auto-orbit.
2. **Travel:** click anything to fly to it, then click anything else to fly on from there. A background click resumes the orbit.
3. **Home planet Nyota:** the crew's home world (ocean, megacity night lights, clouds, atmosphere, ring station). Click it, or zoom right into it, and Jarvis lands you in the 3D city (/city.html).
4. **Ships:** about 2.5x bigger and detailed (nav lights, twin engine plumes, long ribbon trails). Docked ships orbit Nyota with engines low. Working ships warp out from Nyota and fly home ↔ files for their real task.
5. **Live-action surfaces:** fBm noise textures with normal and roughness maps, fresnel atmospheres, animated plasma star shader. Real photo textures can be dropped into assets/galaxy/textures (see the README there).
