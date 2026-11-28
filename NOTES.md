# My AI Village — Notes

## Ground rules (set by Spike, 2026-11-11)
- Spike is the director and says what he wants in plain words. Claude builds it.
- Build it as a web page that runs on Spike's own computer, with everything in a folder called `ai-village`.
- Only use Spike's subscriptions: no API keys and no pay-per-use services. Check this and confirm it to Spike before building anything that runs on its own.
- Ask before spending Higgsfield credits on a batch, with a rough credit estimate.
- Keep this notes file with every decision we make.
- Show each finished piece before moving on.
- Before creating, overwriting or deleting files, running anything on Spike's computer, or spending anything: say in plain words what's about to happen and wait for a yes.

## Build log rules
- For every session, log: date, start and end time, Higgsfield balance before and after (Claude checks it), Claude usage before and after (Spike reads it off his usage screen), and what we built.
- At the start and end of each session, Claude reminds Spike to check his Claude usage screen.
- Log any usage limit hit and any extra usage paid for.
- When the build is done, total it all up: hours, Higgsfield credits used and what they cost at the price per credit, Claude plan, and any extra usage.

## Decisions
- 2026-11-11: Claude plan is Pro (from Spike's usage screen).
- 2026-11-11: Project name is My AI Village. Folder name is `ai-village`.
- 2026-11-11: Higgsfield images and videos are made in the Higgsfield app, because the connector can't generate media. Claude plans batches and estimates their credit cost.

- 2026-11-11: The village is a top-down 16-bit RPG town. Each AI agent will live and work in its own house.
- 2026-11-11: First build is the empty town, with no characters or agents: houses, paths, trees, a town square and a town hall. Every house can be walked into.
- 2026-11-11: Build everything at low resolution until Spike says he's ready, then move up to 4K.
- 2026-11-11: Town buildings get a cyberpunk look, inspired by the vibe Spike likes. Art prompts describe that look in plain words and don't name any show, studio or brand.
- 2026-11-11: Style guide saved in STYLE_GUIDE.md and pasted word for word into every art prompt. It's built from Spike's style: 16-bit SNES pixel art, warm colors, top-down three-quarter view, light from the upper left, dark outlines, no text anywhere.
- 2026-11-11: ChatGPT (Spike's subscription) helps design the characters and houses, and Spike brings the results back here. The prompt is saved in this file under "ChatGPT design prompt".
- 2026-11-11 (5:34 PM): Style guide colors changed from warm to the cyberpunk palette in Spike's master build prompt: obsidian #111114, charcoal #25252B, antique gold #B89A63, rust orange #A95032, brick red #873E35, bone #E8E1D5, electric cyan #00D9F5, hot magenta #E83FA8, deep purple #542C75. The look is now "modern HD pixel art with 16-bit SNES qualities", and shading is two to four tones per material.
- 2026-11-11: Spike's ChatGPT character and house sheet is approved as is and is the art benchmark: Sammie J and SpikeDaDon four-way turnarounds, a crown house (Sammie J's) and a headphones and speakers creative studio (SpikeDaDon's).
- 2026-11-11: From Spike's master build prompt, the six residents are: SpikeDaDon (Founder / Creative Director, Creative Studio), Sammie J (Co-founder / Chief of Staff, Executive Administration), Malik (Business Strategist, Business HQ), Claudy B (Software Developer, Development Lab), Bill Gates (an original fictional character, Finance Manager, Finance Office) and Scouty To Hotty (Research Agent, Intelligence Bureau). There's also one central Village Town Hall. SpikeDaDon and Sammie J are the main playable characters.
- 2026-11-11 (5:38 PM): Camera is top-down, using Spike's style and approved sheet for the art. The style guide keeps "top-down three-quarter view". The town page lets you zoom in and out.
- 2026-11-11 (5:38 PM): Resident "Bill Gates" is renamed Moneybagyo (Finance Manager, Finance Office).
- 2026-11-11 (5:39 PM): Spike sent the full master build prompt (sections 1–10). Key build specs from it:
  - Sizes: characters about 96x128 px; houses 12x12 to 18x18 tiles; Town Hall about 24x20 tiles; 16 px base tile grid.
  - Camera: top-down three-quarter view, smooth zoom, pan, clickable buildings and hover highlights.
  - Clicking a house highlights it and shows the resident, department, activity and an "enter workspace" button.
  - Town Hall is the admin hub: resident directory, activity overview, tasks, notifications, village status and founder controls.
  - Founder select lets the player choose SpikeDaDon or Sammie J.
  - Code is modular: world, buildings, residents data, UI and agents are kept separate. Resident data drives everything, and art files can be swapped for better versions later.
  - Never show an agent as working unless it's really connected.
  - Its production order starts with the characters, but Spike asked for the empty town first. The empty town is a code-drawn placeholder, so it doesn't conflict with the art order.
  - Where it says "Bill Gates", use Moneybagyo.
- 2026-11-11 (6:03 PM): Spike isn't a fan of the code-drawn town look. He shared five isometric cyberpunk pixel-art screenshots as the look he's going for: a detailed street corner with market stalls, a neon multi-level building, a dense city block, a night market and a voxel tower.
- 2026-11-11 (6:03 PM): New camera direction: the town is viewed at an angle (isometric) so the buildings look their best, and you can look around it like Google Maps. Clicking an agent switches to a top-down view. The village is built from Spike's own images, starting with the approved sheet.
- 2026-11-11 (6:03 PM): Spike wants 5 low-res draft looks in the new style until he picks one. This replaces the "top-down only" camera decision from 5:38 PM.
- 2026-11-11 (6:05 PM): The 5 drafts are whole-town scenes, made in Higgsfield (Spike checks the cost on the Generate button first).
- 2026-11-11 (6:05 PM): Look-around includes slide, zoom and spin (4 angles), so each building eventually needs 4 images, one per side.
- 2026-11-11 (6:05 PM): Hold the angled rebuild until Spike picks one of the 5 drafts.
- 2026-11-11 (6:12 PM): Spike wants to look all around with the mouse and left the camera choice to Claude. Plan: isometric pixel art with mouse drag to slide, scroll to zoom, and spin in 4 steps. Smooth 360° spin would need 3D and lose the pixel-art look.
- 2026-11-11 (6:12 PM): Spike wants his 5 screenshots used as references for the look, after Claude raised the copying concern. Prompts tell the model to use them as mood references only and design original buildings.
- 2026-11-11 (6:12 PM): Nano Banana options checked. There's no Nano Banana connector in the directory. The Figma connector (Spike's starter plan) can generate images with Google's Gemini 3.1 Flash Image model using Figma AI credits, prompt only, no reference images. Figma Weave could run Nano Banana 2 with references, but Spike hasn't linked his Figma account to Weave yet.
- 2026-11-11 (6:14 PM): Run the drafts in both places separately. Higgsfield: Spike generates in the app, using the screenshots and the sheet as references. Figma: Claude generates prompt-only. Figma file: https://www.figma.com/design/kXlVPc2CFowTWTfM9rlrZB
- 2026-11-11 (6:22 PM): Add a BLANDSHEEP store to the map for Spike's virtual clothing store. References: the BLANDSHEEP CREW logo (a silver-and-green infinity-loop monogram) and the BLANDSHEEP CREW oni-mask graffiti poster. In art it shows as a glowing emblem and mural, with no lettering, to follow the no-text rule.
- 2026-11-11 (6:22 PM): Spike approved running Figma drafts 1–4, each one clearly different.
- 2026-11-11 (7:27 PM): Picked look: Figma drafts 2 (rainy night diorama) and 3 (dense stacked block) are the models for the town.
- 2026-11-11 (7:27 PM): Add more cyberpunk stuff, like robots and cyber cars.
- 2026-11-11 (7:29 PM): Spike approved both: one combined Figma draft (2+3 with robots and cyber cars), and rebuilding the town in the angled view (with a backup of the old files).
- 2026-11-11 (7:30 PM): Store signs and images must be editable and able to change every season.
- 2026-11-11 (7:31 PM): Seasonal and holiday events like fireworks.
- 2026-11-11 (7:32 PM): Music plays through the town from a speaker, and the speaker can broadcast messages.
- Later idea: a weather feature (for example rain like draft 2). Parked for now.

## ChatGPT design prompt
This is the first version from 2026-11-11. Its style guide quote is out of date: use STYLE_GUIDE.md for the current wording.

You're my concept artist for a game-like web page called My AI Village. It's a top-down town where each of my AI agents lives and works in its own house. We're making low-resolution concept art now and will redo the finals in high resolution later.

Style guide (follow it exactly in every image):
"My AI Village is drawn in 16-bit SNES pixel art, warm colors, top-down three-quarter view, light from the upper left, dark outlines, no text anywhere. The town is a gritty, lived-in cyberpunk neighborhood at dusk: stacked concrete and corrugated-metal buildings, rooftop vents, tangled cables, pipes and satellite dishes, chain-link fences, cracked asphalt paths with glowing curb strips, and scrubby trees growing out of planters. The palette is built on warm ambers, rust oranges, brick reds and dusty golds, with small accents of hot magenta and electric cyan neon used only for light sources such as window glow, sign panels and street lamps. Signs and screens show glowing shapes, icons and stripes, never letters, numbers or logos. Every sprite sits on a 16x16 pixel grid with crisp hard-edged pixels, two to three shading tones per color, no anti-aliasing, no blur and no gradients, and every building shows a clearly readable front door."

Step 1: Before drawing anything, ask me how many agents I have, plus each one's name and job.
Step 2: For each agent, design one house that shows their job from the outside, and one character that lives in it. Also design one town hall.
Step 3: For each design, make one image on a plain flat background: houses in the top-down three-quarter view, characters as a front, back, left and right sheet. Keep everything original: no existing characters, brands or logos.
Step 4: After the images, give me one text block I can copy back to my builder. For each design it should list the name, a short description, the main colors as hex codes, and the size in tiles (houses) or pixels (characters).

Show me one house and one character first so I can approve the look before you do the rest.

- 2026-11-11: The town page has no AI in it and runs nothing on its own, so the subscriptions-only rule isn't affected yet.
- 2026-11-11: Higgsfield Iteration 1 is the two founder turnarounds (SpikeDaDon and Sammie J) on Nano Banana 2 at 1k, using the approved sheet and the founders' photos as references. Spike generates it in the Higgsfield app after approving the cost.

- 2026-11-11 (8:51 PM): Workflow: one builder and one folder. Claude builds and keeps the notes; other AI tools only make art and prompts. Spike lets Claude pick skills at its discretion.
- 2026-11-11 (9:13 PM): Batch 1 art (Town Hall right, back, left; store left redo) is made in Gemini, because Spike is out of ChatGPT usage and Higgsfield credits.
- 2026-11-11 (9:27 PM): Spike approved adding four Gemini buildings. The eye-sign building is the Intelligence Bureau front. The repair workshop replaces the code-drawn garage. The arcade and ramen shop are new town spots. The ramen sign keeps its writing for now.
- 2026-11-11 (9:27 PM): Daily rhythm: mornings, everyone meets at the Town Hall for the day, week and month agenda. Nights, everyone meets at the Ramen Shop to debrief.
- 2026-11-11 (9:27 PM): Build the town like The Sims: agents move around freely and go wherever their day takes them. Not built yet.
- 2026-11-11 (9:32 PM): Agent jobs: YouTube, inbox and email, money, research, products, family, trading, AI news, outreach, plus the Town Hall for the chief of staff. Building looks for each are saved in references/building-briefs.md.
- 2026-11-11 (9:35 PM): The six residents take six of the jobs. The other three are hired later by the agents, based on what the village needs. Which resident gets which job is not settled yet.
- 2026-11-11 (9:35 PM): Spike wants the rest of the city built in Claude from the images already on hand.
- 2026-11-11 (9:40 PM): Core roles come from what Spike's businesses need: SpikeDaDon is Creative Director, Sammie J is Chief of Staff, Moneybagyo is Financial Advisor. Claude's working assumption for the rest (not confirmed by Spike): Scouty To Hotty does research, Malik does products, Claudy B does AI news, Sammie J handles the inbox from the Town Hall, and SpikeDaDon's studio covers YouTube. Family, trading and outreach are hired later.
- 2026-11-11 (9:45 PM): Spike asked Claude to iterate on the whole town and fix everything it can. STYLE_GUIDE.md now says "isometric three-quarter view from above" to match the camera.
- 2026-11-11 (9:46 PM): Spike's direction: where something can't be fixed with the art on hand, Claude creates something new and original instead of stopping.
- 2026-11-11 (9:53 PM): The BLANDSHEEP building stays exactly as it is. Claude redesigns the rest as it sees fit.
- 2026-11-11 (9:53 PM): Background towers get cyberpunk detail, plus floating blimps and New York / Tokyo style billboards in a mix of Luganda, Japanese and English, carrying BLANDSHEEP ads. This means code-drawn billboards may show words; the "no text" rule still applies to generated building art.
- 2026-11-11 (9:53 PM): Save the methods learned on this build as reusable skills.
- 2026-11-11 (10:19 PM): Every front door must have a clear path. Nothing may sit in front of a door; blocking trees or objects are removed.
- 2026-11-11 (10:22 PM): Camera is now free: it can turn to any angle and tilt up and down with the mouse, not just snap to four views.
- 2026-11-11 (10:31 PM): Room art rules: one image per building interior; a standing person is one twelfth of the image height; the room fills the image; thin back wall at the top; one door centered in a thin wall at the bottom; expensive fit-out; no people; one desk and chair for the owner; each room clearly fits its job. Low-res drafts come before any real credit spend.
- 2026-11-11 (10:35 PM): Every room, building and car is usable by the public and by the agents when they need to get somewhere. Not built yet.

## Open items
- Art still needed for true 4-sided buildings: every building except the BLANDSHEEP store shows borrowed or flipped art on some sides.
- Sims-style agents (walking, morning meeting at the Town Hall, night debrief at the Ramen Shop) are not built yet.
- Higgsfield price per credit: not given yet.
- Higgsfield credit cost per image: the connector doesn't show it, so Spike reads it off the Generate button in the app.
- Move this folder to Spike's computer once the chat is opened in the Claude desktop app.
- Figma draft images can't be downloaded from this workspace (figma.com is blocked here). Spike can download them from the Figma file if he wants copies.

## Build log

### Day 1 — Wed 2026-11-11
- **Start:** 4:44 PM Pacific
- **Higgsfield balance (start):** 10 credits, free plan (Claude checked at 4:44 PM)
- **Claude usage (start):** from Spike's usage screen at 4:50 PM: current session 10% used (resets 8:10 PM), weekly all models 32% used (resets Sun 2:00 AM). Usage credits (extra usage) are off.
- **End:** —
- **Higgsfield balance (end):** —
- **Claude usage (end):** —
- **Built (evening):**
  - backed up the first top-down town to backup/topdown-v1
  - rebuilt the town in the angled (isometric) view: index.html, style.css, js/buildings.js, js/signs.js, js/iso.js, js/interiors.js, js/audio.js, js/world.js, js/ui.js
  - The town has the Town Hall, six resident houses, the BLANDSHEEP store (oni mural, infinity sign, display windows), 16 background towers, a workshop garage, an elevated rail with a moving train, hover cyber cars, delivery robots, security drones, a repair mech, a vending bot, a hologram and a speaker tower.
  - Controls: drag to move, scroll to zoom, spin 4 ways (Q/E, the ⟲ ⟳ buttons, or right-drag). Clicking a building opens its panel, then the top-down view inside.
  - Editable signs: symbol, neon color, sign picture and window display picture, saved in the browser for every season or one season. Defaults are in js/signs.js.
  - Seasons: Auto by date, or pick one. Trees, ground details, winter snow and lights, and per-season sign colors change with it.
  - Holiday events in js/signs.js, with automatic fireworks on New Year, the Fourth of July and New Year's Eve, plus a fireworks button.
  - Town speaker: a built-in synthwave loop (browser audio, no files) or your own songs, volume that fades with distance, and broadcasts shown as a bubble and ticker and read aloud by the browser's built-in voice.
  - Nothing uses an API key or a paid service. The speaker voice and music are built into the browser.
- **Built (8:55 PM): real building art**
  - Spike made 5 building images in Higgsfield (BLANDSHEEP Store front, right, back, left; Town Hall front) and approved adding them.
  - Backed up the code-drawn angled town to backup/iso-v1.
  - Saved the images, trimmed, in assets/buildings as <id>-<view>.png. Two store files were renamed to match what they show (right = mural wall, back = rear door wall). Filled see-through holes in the corner of the right view.
  - js/buildings.js: each building can list its art views; unlisted views are drawn by code. Store lot is now 5x5 with the mural on its north wall; Town Hall lot is now 6x8 to fit the art. Hologram, benches and one robot path moved to make room.
  - js/world.js: draws art fitted to each lot, renders at up to 4x detail when zoomed in, zoom range is 0.4x to 8x.
  - To add more art later: save assets/buildings/<id>-<view>.png and add the view name to that building's art list.
  - Known limits: the store's left view is a different-looking building than the other three; the Town Hall has only a front; art buildings ignore the sign editor, seasons and snow because the sign is painted in.
  - "Option A" from the other tool's handoff was never defined here, so it wasn't applied.
- **Built (9:30 PM): four more buildings**
  - Backed up to backup/iso-v2. Cut the dark backgrounds off four Gemini images and saved them in assets/buildings: scouty-front, workshop-front, arcade-front, ramen-front. Flipped copies serve as a second view (-left) for all but the ramen shop.
  - New clickable town spots with top-down rooms: Arcade, Ramen Shop (night debrief table), Repair Workshop. Removed one background tower and the old garage to make room.
  - Town Hall panel now lists the morning meeting, marked as not running.
- **Built (9:50 PM): every agent house has art**
  - Backed up to backup/iso-v3.
  - SpikeDaDon's Creative Studio and Sammie J's house now use the headphones studio and crown house cut from the approved sheet.
  - Remixed from art on hand (recolored, with a new painted sign): Moneybagyo's Finance Office (from the Intelligence Bureau, coin sign), Claudy B's Newsroom (from the workshop, signal sign), Malik's Maker Factory (from the store's back view, cube sign).
  - Each has a front and a flipped second view; other angles are still drawn by code.
- **Built (9:55 PM): polish pass**
  - Backed up to backup/iso-v4.
  - No building falls back to a plain code-drawn box when the town spins: a missing side borrows the opposite side's art. Town Hall and Ramen Shop got flipped second views.
  - Background towers are 40% shorter so the art buildings stand out.
  - Building images capped at 1000 px wide to keep the folder smaller.
  - The Edit sign button only shows on code-drawn buildings.
- **Built (10:00 PM): three original buildings**
  - Backed up to backup/iso-v5.
  - Drawn by code in js/world.js, so they are correct from all four sides: Trading Tower (thin glass tower, candlestick band, spire), The Home (pitched roof, warm windows, string lights, chimney), Signal Station (megaphone horns, ringed mast, paper planes).
  - They stand on three old background-tower lots and are listed as open positions for trading, family and outreach.
- **Built (10:10 PM): originals, billboards and blimps**
  - Backed up to backup/iso-v6.
  - Three remixed houses replaced with original code-drawn buildings, correct from all four sides: Finance Office (black-and-gold vault, round vault door, coin stacks), Newsroom (wall of screens, ticker band, globe hologram, mast), Maker Factory (zigzag glass roof, loading dock, conveyor window, chimneys). The remix images were removed.
  - Background towers: stepped tops, water tanks, fire escapes, tall narrow signs and rooftop billboards.
  - Ads live in js/signs.js (Village.ADS and Village.VERTICAL_SIGNS): English, Japanese and Luganda, with BLANDSHEEP ads. Two blimps carry ads across the sky.
  - Code-drawn buildings now render at 3x detail so sign text stays readable when zoomed in.
- **Built (10:25 PM): clear paths to every door**
  - Backed up to backup/iso-v7. New file js/paths.js finds a walking route from each of the 14 front doors to a street or the town square, going around buildings, towers and rail pillars.
  - Anything on a doorstep, on the tile straight out from it, or on a route is removed automatically (trees, lamps, benches, containers, parked cars). This re-runs every time the page loads, so it stays true when buildings move.
  - Routes are paved as visible walkways and saved in Village.doorPaths for the agents to walk later.
  - Workshop and Trading Tower moved half a tile so they sit on whole tiles.
- **Built (10:40 PM): free camera**
  - Backed up to backup/iso-v8. js/iso.js rewritten: every shape is placed through one camera with a turn angle and a tilt angle. Walls are painted in flat space and slanted to fit, so code-drawn buildings, the ground, roads, walkways, cars, robots and the train follow the camera at any angle.
  - Controls: right-drag or Shift-drag to look around (side to side turns, up and down tilts), the ◎ button makes plain drag do the same, Q/E glide a quarter turn, R/F tilt, ⌂ resets.
  - Picture buildings (store, Town Hall, Intelligence Bureau, workshop, arcade, ramen shop, the two founders' houses) are flat pictures: they stand upright and swap to their nearest side as the camera turns.
  - Rooftop billboards always face the viewer. The edge fence was removed.
  - Measured about 30 frames a second in the test browser.
- **Built (10:35 PM): how-to guide.** New page help.html covering moving, the camera, buildings, seasons, the speaker, editing ads and signs, adding art, the files and fixes. A ? button in the town's top bar opens it.
- **Figma AI credits:** 2 more images at 10:36 PM (room drafts: Town Hall command hall, Creative Studio), approved by Spike. That's 8 Figma images total today. Higgsfield was still at 0 credits at 10:31 PM.
- **Higgsfield balance:** 0 credits at 8:50 PM (Claude checked). All 10 starting credits were spent on the building images.
- **Usage limits hit / extra usage:** none so far
- **Figma AI credits:** 1 image generated at 6:15 PM (draft #5, Gemini 3.1 Flash Image, 1024×1024), in the new Figma file "My AI Village Drafts". The credit amount is still unknown until Spike checks his Figma credits.
- **Figma AI credits:** 4 more images at 6:23 PM (drafts 1–4: dusk market, rainy night, dense stacked block, rooftop gardens), all with the BLANDSHEEP store. That's 5 Figma images total today.
- **Figma AI credits:** 1 more image at 7:33 PM (draft 6, combined: draft 2's diorama + draft 3's dense block + robots, drones, cyber cars, speaker tower). That's 6 Figma images total today.
- **Built:**
  - created the `ai-village` folder, this notes file and STYLE_GUIDE.md
  - created the references folder: approved-sheet.png, master-build-prompt-original.txt and higgsfield-prompts.md (the master prompt adapted to our decisions, plus the Iteration 1 prompts)
  - built the empty town (low-res, art drawn by code): index.html, style.css, js/buildings.js, js/world.js, js/ui.js. It has six houses, a Town Hall, streets, the town square, parks, a market, a parking lot and a container yard. You can pan, zoom, hover, click for info panels and go inside every building. Nobody lives there yet and no agents are connected.

## Rooms built in-house (Wed 2026-11-11, about 10:30 to 11:15 PM)
- Decision (Spike): the insides of the houses are made in-house, drawn by code. No Higgsfield or Figma credits spent on them.
- Decision (Spike): iterate 5 times before showing him. Done: 5 passes on all 14 rooms.
- Room rules applied: person = one twelfth of room height (27 px in a 320 px room); thin back wall at top; one centered door in a thin bottom wall; expensive fit-out; NO people; one owner's desk and chair per room; each room shows its job.
- Passes: 1 layout to the rules. 2 lighting, floors, bigger plants. 3 job fit-out in every room. 4 brighter rooms, rugs, wall art, fixes. 5 call-pod fix and checked inside the real page on desktop and phone sizes (no errors).
- File: js/interiors.js (ROOMS = base layout, EXTRAS = fit-out). Backup of the version before: backup/iso-v9. This version: backup/iso-v10-js.
- Spent: 0 Higgsfield credits (balance was already 0). No new Figma images for rooms. Note: an interrupted Figma call earlier may have made 1 extra image (possible total 9, not confirmed).
- Still open: rooms/buildings/cars usable by the public and agents; agents walking; Day 1 end-of-session Claude usage numbers from Spike.

## Rooms redone as HD 3D pictures (Wed 2026-11-11, about 11:17 to 11:40 PM)
- Decision (Spike): do NOT use Higgsfield right now. Use what we have. He will pay for and use Higgsfield later; these rooms are the filler until then.
- Decision (Spike): rooms must look modern, 3D and HD, not 16-bit. Each room worth at least $100,000 and fit for its owner's career.
- Built: all 14 rooms as real 3D scenes (lights, shadows, glow), rendered in the workspace to 1920x1280 pictures in assets/rooms/<id>.jpg. 5 passes before showing.
- The page shows the HD picture; if a picture is missing it falls back to the pixel room in js/interiors.js.
- Room-making tools saved in tools/room-render (needs the free three.js library to re-run; the page itself needs nothing).
- Spent: 0 Higgsfield credits, 0 Figma credits.

## Agents and citizens (Spike, 11:26 PM) - DIRECTION ONLY, NOT BUILT
- Add skyscrapers so it reads as a cyber city. Agents (everyone who works for the chief of staff) work in the tall towers.
- Citizens = sub-agents. Anyone an agent hires as a sub-agent appears as a citizen.
- A citizen's visible town job (store clerk, cook, laundry) IS their sub-agent work shown as an action: one thing, two meanings.
- Spike asked for 10 new ideas to consider before moving on to the Town Hall. Given in chat; waiting for his picks.
- Standing rule still applies: never show anyone as working unless a real agent or sub-agent is really doing work.

## View menu, room switcher, 4K rooms, new Town Hall (Wed 2026-11-11, about 11:42 PM to midnight)
- Spike said yes to: room switcher, a drop-down View menu, shortcuts.
- Built: View menu in the top bar (town angles + every room by name). Keys 1-4 = town sides, T = top-down, G = street level, Home = whole town. In a room: buttons, Left/Right arrows or swipe to change rooms. Help page updated.
- Built: Town Hall room redesigned around a council table with 12 chairs and one gold chair at the head for Spike.
- Built: all 14 rooms re-rendered at 4K (3840x2560). They load one at a time, when you first walk in. Backup before this: backup/iso-v11-js.
- Spent: 0 Higgsfield, 0 Figma.

## Direction from Spike (11:42 PM) - NOT BUILT YET, waiting on one decision
- He wants to move through the city himself as the viewer, follow any agent or sub-agent (their point of view in the View menu), and follow them into buildings to see what they are doing.
- His own avatar is "SpikeDaDon". He walks around; agents and citizens tell him what they are thinking or what they need help with. Agents also ask each other what they need.
- Rule (Spike): never supersede, never build your own thoughts. Meaning: characters only say what a real agent really reported. Nothing invented.
- Props: benches, street lamps, barrels, crates, flower beds, bushes, fences, the fountain, a retro pop vending machine. Placed so the town feels lived in, paths clear. He asked for Higgsfield, but Claude cannot generate in Higgsfield and the balance is 0, so these would be made in-house in the room style.
- Redo the whole village with the updated buildings in the same crisp 3D style as the rooms. Do 4 passes before giving him the full version.
- Open decision: live 3D town (one bundled three.js file, breaks the "no libraries" choice, replaces the approved building art) vs. keeping the current town and only adding 3D-rendered props and characters.

## 3D Night City and the two characters (Thu 2026-11-12, about 11:50 PM Wed to 12:25 AM)
- Direction (Spike): "look like cyberpunk the video game", "more life like", redo the whole village in the same crisp style as the rooms, add small props, keep paths clear.
- Decision (Claude, to protect approved work): built as a NEW page, city.html. The classic town (index.html) and all its building art, including the BLANDSHEEP store art, are untouched. A "3D" button links the two.
- This breaks the earlier "no libraries" choice in one way: city.html needs lib/three.bundle.js (one local file, the free three.js 3D library). No internet, no keys, no paid service.
- Built (4 passes before showing): wet neon streets, all 14 buildings as 3D with name signs, side signs in English / Japanese / Luganda, skyline of skyscrapers with BLANDSHEEP ads, rain, cars, flying cars, blimps.
- Props made in-house (Higgsfield cannot be driven by Claude, balance 0): 51 street lamps, 20 benches, 26 barrels, 26 crates, 20 flower beds, 46 bushes, 22 fences, 11 "BLAND POP" vending machines (invented brand), 1 fountain. None placed on roads, door paths or doorsteps. Fountain moved so it is clear of the Town Hall door.
- Movement: orbit camera, View menu (views, rides, buildings, rooms), walk mode as SpikeDaDon (V), E at a door opens that room, follow a car / flying car / blimp.
- Characters: built in 3D from Spike's approved pixel character sheet (saved as references/character-sheet-approved.png). Sammie J = Chief of Staff, SpikeDaDon = Creative Director. Sheet page: character-sheet.html (Sammie left, Spike right). The message said "photo" and "prompt below" but the attachment was the pixel sheet and no prompt text arrived.
- Honesty rule kept: Sammie stands idle outside the Town Hall; no one is shown working. No other citizens yet because no agents are connected.
- Files: city.html, character-sheet.html, js/city3d.js, js/city-ui.js, js/characters3d.js, lib/three.bundle.js. Spent: 0 Higgsfield, 0 Figma.
- Not tested: speed on Spike's own computer (only tested in a slow test browser), phone touch controls.

## Galaxy video sky + neural network objects (Sat 2026-11-14, about 11:30 PM to midnight)
- Reminder for Spike: check your Claude usage screen (start and end of session). Fable (Claude Fable 5.2) was used once, for one small file (js/neural-objects.js, about 53k tokens), as Spike asked: "a limited amount".
- Git repair: 8 object files were empty (likely an interrupted write). The newest commit was lost, but the files on disk were fine. main was pointed back at the last good commit (0bba946) and the work was re-committed. Backup of the damaged .git: backup/polish-2026-11-14/dot-git-before-repair.tgz. backup/ is now git-ignored. Repo is local only (no remote), and config.json stays git-ignored.
- Spec: notes/galaxy-neural-network-spec.md (the improved prompt). Built from it:
  - Video sky: the 3 clips (renamed galaxy-loop-1/2/3.mp4, because the server can't serve names with spaces) crossfade on an endless loop under the three.js galaxy (screen blend). js/video-sky.js.
  - Sound bar in the top bar: mute, volume slider, pause video. Remembered per browser. Starts muted until the first tap (a browser rule). ?mute=1 keeps it silent. Auto-ducks to silent while the mic listens or Jarvis speaks.
  - Neural network: folders = burning stars, files over 20 KB = ringed giants, 1.5–20 KB = planets, under 1.5 KB = asteroids, newest 6 deliverables = cargo beacons (click to open). Starships appear ONLY for agents that are connected AND working, labeled with their real task.
  - build.py now records each note's real file size ("bytes").
- Spent: 0 Higgsfield, 0 Figma.
- Added after (about 11:50 PM to 12:10 AM, Sun 2026-11-15):
  - Music player (js/music-bar.js) in the galaxy header and the village header: play/pause, skip, song title, volume. 9 songs from assets/music (renamed to web-safe names; titles in assets/music/playlist.json). The song and volume carry over between pages. The village's old ♪ town-speaker button is hidden (still in the code so ui.js keeps working), and index.html is untouched (the bar is added by village_bridge.js).
  - The music slider is the master volume. The galaxy clips' own sound has a 🔊 on/off button and drops to 35% while music plays. Both duck while the mic listens or Jarvis talks.
  - 🌌 Theme drop-down on the galaxy page: v1 Classic Galaxy, v2 Video Galaxy (all clips), each clip alone, plus "+ Upload video…" (saved in this browser only) and "Remove this upload".
  - A 4th clip that Spike added became galaxy-loop-4.mp4 (no sound track). galaxy-backdrop.webp was deleted by Spike, so the no-video fallback is now a code-drawn nebula gradient.
  - Ships: every connected agent now shows as a ship. Idle = docked in orbit by Jarvis's star, labeled with its status. Working = flies through the files, labeled with its real task. Planets and ships are drawn 1.6x bigger.
  - Fix: the neural objects are built with three.js r186 (the same version 3d-force-graph uses), loaded from the CDN. The local r160 copy broke the graph's renderer.
  - Fable: one call only (js/neural-objects.js). The planets and ships are drawn by code, not generated images: no image-generation tool is available, and Higgsfield is at 0.
- Jarvis speed fix (about 12:30 AM, Sun 2026-11-15):
  - Problem: every chat went through Claude Code (claude -p, Sonnet): "how are you" took 38 s and a notes question 47 s. Preflight's /chat check timed out.
  - Fix: everyday chat and note questions now go to the fast Gemini lane (gemini-3.5-flash-lite): about 2–4 s. Claude is used only when a question needs the live web, news, prices or weather, files or code, research, or when Spike says "ask Claude". Set "brain_mode": "claude" in config.json to always use Claude. Brain chip: "GEMINI FAST + CLAUDE SONNET".
  - Jarvis now speaks the first 1–2 sentences of a fast-lane answer, so his voice starts sooner. The full answer still shows on screen.
  - Backup lanes now give up after 15 s each instead of 45 s. Fixed the wrong OpenAI address (/api/v1 → /v1).
  - Claude web questions can still take 60–150 s (that's claude -p doing the search). Setting "claude_model": "haiku" would be faster but less thorough.
  - Preflight: 9 pass, 0 fail, 0 warn.
  - Still to fix by Spike: the Groq and OpenRouter keys in config.json are garbled (pasted several times), so those backup lanes fail.

## City v2 — Nyota Sprawl (Sun 2026-11-15, from about 12:45 AM)
- Phase 0 done. City v1 is frozen: git tag city-v1, page /city-v1.html, code copies in js/city-v1/. A City drop-down on both city pages switches between versions.
- Original names, because "Night City" and "Edgerunners" belong to an existing game and show: the city is **Nyota Sprawl** (Lowtown = the Old Village, Spire Row = the towers, the Bridge of Lanterns), the crew are the **Ghostline Runners**, the enemy is **the Static** (rogue drones of the Hollow Grid Corporation). The lore is in help.html#lore (📜 button).
- Build prompts for all phases: notes/city-v2-build-prompts.md (Phase 1 Spire Row → Phase 7 weapon wheel). Spike's additions are included: name tags, street check-ins for cross-help with real tasks only, updates to the Executive (Sammie J), and the debrief as a movie scene at Town Hall or the ramen diner.
- Galaxy upgrade (Fable, about 80k tokens): js/blackhole.js puts a supermassive black hole at the galactic core with an accretion disk, a photon ring, and data particles spiraling in. Planets and asteroids are now lit by their folder star (day and night sides, city lights on the night side). The background galaxy's camera mirrors the neural network camera, so everything turns together.
- Phase 1 (Fable for js/district-spire.js, about 72k tokens; wiring by Claude): **Spire Row** east of Lowtown, across the **Bridge of Lanterns** (arched deck, lantern posts, river). 32 towers (3 landmarks), 6 sky-bridges, holo-billboards, rooftop pads, low shops at street level. 3 car loops and a bus loop cross the bridge. Walking works across the bridge and in Spire Row. **Jet mode** (✈ or J): fly anywhere. Space/E up, Q down, Shift boost, drag to look, L to land on a rooftop or the street. New views: Whole sprawl, Spire Row, Bridge, Spire skyline.
- Not tested in a browser: the test machine has no graphics card and the bigger city didn't finish loading there. Spike checks on the Chromebook.

## Villagers walk the roads + name tags (Sun 2026-11-15)
- js/sims.js only. Villagers now find a route over road, plaza and door-walkway tiles (breadth-first search on the 48x48 grid) and walk it tile by tile. No more cutting across buildings. Goals use each building's real door tile from paths.js.
- Small pixel name tag (name + WORKING or MEETING) floats above a villager only while /village/state says connected === true AND status is working or meeting. Idle villagers have no tag. Anyone not connected is not drawn.
- Checked: all 121 spot-to-spot routes exist, stay on walkable tiles, no diagonal steps. py_compile OK. Preflight 9 pass, 0 fail, 0 warn. /village, /village/state, /api/dashboard load with no console errors (headless browser). The cockpit page still shows the old "Multiple instances of Three.js" warning (a warning, not an error).
- Not seen yet: the tags on screen, because no agent was working or meeting during the test. Shows up at the next Morning Agenda / Night Debrief or real task.
- Still open from the polish list: cockpit spacing for 1366x768 and phone, and the stage cards (Maps/Reviews, Deliverables grid, Calendar/Tasks).
- Spent: 0 Higgsfield, 0 Figma.

## City "Cyberpunk meets GTA V" pass + airport + real galaxy (Sun 2026-11-15)
- Fable: ONE call, about 86k tokens, for js/vehicles3d.js (sedan, coupe, SUV, taxi, police with flashing bar, gold bus, hover car). Everything else by Claude. Spent: 0 Higgsfield, 0 Figma.
- Why the city looked pixelated: the bloom pipeline drew into a buffer with no anti-aliasing; windows were a 128 px texture; wet-road shine map was 512 px; cars were boxes.
- Fixed: 4x MSAA inside the bloom pipeline (HD), 4096 shadows, max texture sharpening, 4096 ground + 2048 wet-road map, new 1024 px office windows (floors, mullions, blinds, mostly warm/cool white, a few neon), roughness map so glass reflects. The finished city is photographed once from the plaza and used as the reflection, so roads, glass and paint reflect the neon. New quality option "Ultra 4K" (up to 2x pixels). Fast keeps the old light settings.
- Window textures are shared (about 10) to stay kind to Chromebook graphics memory.
- Airport (new, js/district-airport.js): Nyota International on flat ground west of Lowtown, reached by the west road. Runway 09/27 with markings, edge lights, strobing approach lights; taxiway; apron with floodlights; glass terminal with wave roof, 5 jet bridges and parked airliners; control tower with spinning radar; 3 hangars; car park and a drive loop with cars, a taxi and a bus. One airliner lands, turns and takes off on a loop (background traffic, not an agent). Skyline towers on the airfield and its flight path are left out.
- Honesty: the terminal's departure board lists only agents that are connected AND working, with their real task. Otherwise "NO RUNNER DEPARTURES".
- View menu: Nyota International airport, Airport runway, Airport terminal, Control tower.
- Galaxy: real planet photos in assets/galaxy/textures (Solar System Scope, CC BY 4.0, credits in CREDITS.md; Earth maps based on NASA). manifest.json is now actually read by js/neural-objects.js (the README described it, but no code used it before). Stars use the real Sun surface; planets/giants/asteroids use real surfaces tinted by folder colour; atmosphere rim glow; smoother spheres. Nyota = real Earth: day map, city lights at night, drifting clouds, blue rim.
- Bug fixed: js/galaxy3d.js had its star-dot shaders swallowed by a comment, so background stars drew as solid red squares (three.js default). Now soft coloured stars.
- Checked: headless screenshots of city overview, street and galaxy, no console errors. Backups: backup/city-gta-before, backup/galaxy-real-before.
- Not checked: frame rate on Spike's Chromebook (test machine has no graphics chip).

## Jarvis can open anything + Shadow unlock + keys + skills + click audit (Sun 2026-11-15)
- Jarvis "open …": jarvis_router.detect_open understands open/show/take me to + shadow, airport, city, city v1, spire, village, characters, focus, help, settings, galaxy. Answered in under 1 second, no AI call.
- Shadow: "ask Shadow …", "Shadow: …", "open Shadow" are caught BEFORE any AI lane. The cockpit opens a Shadow window that talks only to /api/shadow/task. Shadow replies are not spoken, not remembered, never sent to Gemini/Claude/town.db.
- Shadow safety: run_python now runs inside a bubblewrap jail (only workspaces/shadow visible, shadow.db read-only, no network, 768 MB / 50 MB / 10 s CPU). Tested: keys hidden, 2 GB grab blocked, escape refused. No bubblewrap → Python is refused, never run loose.
- Free Shadow hosting: tools/shadow-colab/shadow_colab.ipynb + README (Fable, ONE call, about 88k tokens). Colab T4 + Ollama qwen2.5:7b + password proxy + Cloudflare quick tunnel. Not run on real Colab yet; Spike does that (walk-through given). Settings has new "Shadow token" and "Shadow model" fields.
- Keys (Spike said OK): Groq and OpenRouter keys repaired (were pasted several times). /api/config now cleans pasted keys and saves atomically. Backup: backup/config-2026-11-15.json. All lanes test OK. shadow.api_key still holds junk until the Colab token is pasted.
- Skills: 63 skills + 15 agents installed in ~/.claude/skills and ~/.claude/agents (frontmatter fixed). New skill ai-village-playbook = all rules and lessons. skills_index.py lets Jarvis's fast lane and the villagers use ONE matching skill per question (quick versions by default, "full/deep" for the big ones; scroll-cinematic is flagged PAID). "what skills do you have" lists them.
- Click audit: static check of every button/handler/ID on cockpit, city, city v1, focus card, help, character sheet → nothing missing. Fixed: help.html back link (now /village), focus-card buttons too small on phones. The 3D pages could not be clicked through in the headless test browser (no graphics chip, page too slow), so Spike checks those on the Chromebook.
- Checked: py_compile OK, preflight 9 pass 0 fail 0 warn, all pages return 200.
- Spent: 0 Higgsfield, 0 Figma. Free tiers only.
