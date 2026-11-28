# City v2 — Nyota Sprawl: Build Prompts

Professional, phase-by-phase prompts for growing the 3D city (city.html) into a real cyberpunk city.
Written 2026-11-15 from Spike's direction. Each phase is built, reviewed 3 times (code, look, speed), committed, and shown to Spike before the next one starts.

## Standing rules (apply to every phase)
- **Keep v1.** v1 is frozen at git tag `city-v1`, served at `/city-v1.html` with its own copies in `js/city-v1/`. Every future version stays switchable from the City drop-down.
- **Don't edit shared town data** (`js/buildings.js`, `js/signs.js`, `js/paths.js`). The classic village and v1 read them. New areas get their own data files.
- **Original world.** No names, characters, places or art from existing games, shows or films. The city is Nyota Sprawl and the crew are Ghostline Runners (see the lore in help.html).
- **Honesty (NOTES.md).** City life (NPC crowds, traffic, bots) is ambient and fictional. Agents only say or show *work* that a real agent really did: real tasks from `/village/state`, real deliverables from `/api/dashboard`, and real meeting text from `/api/town/agenda`. No invented progress.
- **Speed budget.** It must run smoothly on a 1366×768 Chromebook. Use instanced or merged meshes, emissive windows instead of real lights, fog for distance, and honor the existing Fast (`quality('low')`) mode. Three.js is `lib/three.bundle.js` r160, so use only that API.
- **3D composure.** Everything stays in the one live 3D scene: walking, flying, riding and going indoors. No cuts to flat pictures, except the existing HD room pictures as a fallback.
- **Three passes before showing:** (1) works and has no console errors, (2) looks right from street level, rooftop and sky, (3) frame rate holds in HD and Fast.

## Phase 0 — Save v1, switcher, names, lore ✅
Freeze v1 (tag, copies, served page). Add the City version drop-down to both city pages. Rename the v2 header to Nyota Sprawl · Ghostline crew. Write the lore into help.html.

## Phase 1 — Spire Row: a second district, connected
> Build a second district, **Spire Row**, beside the Old Village (Lowtown), joined by a lit elevated highway bridge.
> Spire Row is dense, tall and vertical: 20–40 skyscrapers of 3 heights (mid 15–25 u, high 30–45 u, landmark 55–70 u). They have stepped crowns, antenna masts, holo-billboards (English, Japanese, Luganda), emissive window grids, rooftop landing pads and sky-bridges between towers. Street level has low shops and noodle stalls, so it's walkable.
> Add traffic loops that cross the bridge between both districts (cars plus a bus line), and extend the flying-car lanes over Spire Row.
> Add **Jet mode** (J): free flight with WASD, Space or E to rise and Q to drop, so you can fly up to any rooftop. Land on a rooftop pad to walk around it.
> Walking must work in both districts and across the bridge. Widen the camera range and views (Overview, Spire Row, Skyline, Bridge). Grow the fog and shadow area to cover the bigger world.

## Phase 2 — Runners on the move (transport and name tags)
> Every agent is a Ghostline Runner with a floating name tag (name, real status, real task).
> Agents choose how to travel to a destination: walk if it's under 25 u, otherwise take a car, bus or train. A riding agent is parented to the vehicle, gets on and off at stops, and keeps its tag.
> Add a train station in each district on an extended elevated rail loop. Add bus stops on the bridge route.
> Agents walk *into* their building through the door (the door opens, they step inside, and the tag shows "inside").

## Phase 2B — Nyota Spaceport (city ↔ galaxy)
> Build **Nyota Spaceport** on the edge of Spire Row: a terminal with holo departure boards (agent name, real task, destination star), 3 launch pads, a control tower with a beacon, and a road and train stop linking it to both districts.
> When an agent starts a **real** task that touches files or folders, it travels to the spaceport (Phase 2 transport), boards its ship (the same ship design as the galaxy page, js/neural-objects.js), and launches with an engine flare and a climbing trail until it leaves the sky.
> On the galaxy page (Page 1) that ship appears from a warp flash and flies to the matching **folder star**, then the **file planet**. Destination = the files the task mentions; if none, the root star.
> When the task finishes (a deliverable appears), the ship flies home: it leaves the galaxy, lands back at a city pad, and the agent rides home. The departure board shows "Returned · deliverable ready".
> Shared state: the city and the galaxy both read `/village/state` plus `/api/dashboard`. No ship launches unless a real task is running.

## Phase 3 — Street talk, cross-help, executive updates
> When two connected agents pass within 3 u in the street, they stop, face each other and hold a short check-in. A speech bubble pops above each one.
> The words are **real**: one fast-lane LLM call (Gemini) given both agents' real current tasks and their last real deliverable, asking "can either of you help the other?". It returns at most 2 short lines each plus a yes/no for cross-help. A check-in with no real tasks shows only a greeting, never invented work.
> If cross-help is yes, log it as a real deliverable note ("Malik ↔ Scouty: cross-help on …") and send a one-line update to the executive, Sammie J, who appears on the dashboard.
> Rate limit: at most one street talk every 60 s across the city (keeps the free tier safe).

## Phase 4 — The debrief as a movie scene
> Running "town hall meeting" or "night debrief" (the existing `/api/town/agenda` call) triggers a cinematic in 3D:
> 1. an establishing crane shot of the building at dusk,
> 2. runners arriving on foot or by car and walking inside,
> 3. a live 3D interior (Town Hall council table with the 12 chairs and Spike's gold chair; or the ramen diner counter), with letterbox bars and shot-reverse-shot cameras per speaker,
> 4. subtitles showing each agent's **real** agenda or debrief line, read aloud by the browser voice,
> 5. a closing wide shot and a "Debrief saved" card.
> Skippable with Esc. It reuses the existing room builders in `tools/room-render/` for the interiors where possible.

## Phase 5 — Live 3D interiors
> Replace the flat room pictures with live 3D interiors built in the same scene (reusing `tools/room-render` builders). Walking through a door moves you inside with no page change. Agents inside sit at their desks while working.

## Phase 6 — City life and hiring
> Spawn 40–80 instanced NPC citizens with daily routines (walk, wait at crossings, ride buses, enter shops). They're cheap: low-poly, instanced, and only animated near the camera.
> Click an NPC to see "Available for hire". Hiring turns them into a sub-agent recruit attached to a real agent. They only show as working while a real task runs through `/api/town/task`.

## Phase 7 — Weapon wheel and enemy bots
> Hold Tab (or the 🎯 button on a phone) to open a radial weapon wheel with 6 slots: Pulse Pistol, Arc Rifle, EMP Grenade, Mono-Blade, Drone Swarm, Shield. Picking one slows time to 20% while the wheel is open.
> Hostile **Static drones** (rogue bots from the Hollow Grid) patrol alleys and attack in waves. They have hit flashes, EMP stuns and spark particles, and drop "scrap" when destroyed.
> First-person or over-the-shoulder aim in walk mode, with click or tap to fire. A simple HUD shows health, shield, ammo and a scrap counter.
> Combat is only on when you switch to **Run mode**. Agents and NPCs are never targets.
