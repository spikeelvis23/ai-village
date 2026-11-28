const GRAPH = {
  "nodes": [
    {
      "id": 0,
      "label": "NOTES",
      "title": "My AI Village \u2014 Notes",
      "group": "root",
      "path": "NOTES.md",
      "bytes": 31262,
      "excerpt": "# My AI Village \u2014 Notes ## Ground rules (set by Spike, 2026-11-11) - Spike is the director and says what he wants in plain words. Claude builds it. - Build it as a web page that runs on Spike's own computer, with everything in a folder called `ai-village`. - Only use Spike's subscriptions: no API keys and no pay-per-use services. Check this and confirm it to Spike before building anything that runs on its own. - Ask before spending Higgsfield credits on a batch, with a rough credit estimate. - Keep this notes file with every decision we make. - Show each finished piece before moving on. - Before creating, overwriting or deleting files, running anything on Spike's computer, or spending anythi..."
    },
    {
      "id": 1,
      "label": "STYLE_GUIDE",
      "title": "My AI Village \u2014 Style Guide",
      "group": "root",
      "path": "STYLE_GUIDE.md",
      "bytes": 1419,
      "excerpt": "# My AI Village \u2014 Style Guide Paste this paragraph word for word into every art prompt. --- My AI Village is drawn in modern HD pixel art with 16-bit SNES qualities, isometric three-quarter view from above, light from the upper left, dark outlines, no text anywhere. The town is a gritty, lived-in cyberpunk neighborhood at dusk: stacked concrete and corrugated-metal buildings, rooftop vents, satellite dishes, tangled cables and exposed pipes, chain-link fences, cracked asphalt paths with glowing curb strips, street lamps, rooftop gardens and scrubby trees in concrete planters. The palette is cyberpunk: obsidian #111114 and charcoal #25252B for the base; antique gold #B89A63, rust orange #A950..."
    },
    {
      "id": 2,
      "label": "blandsheep-next-drop",
      "title": "BLANDSHEEP Next Season Drop",
      "group": "notes",
      "path": "notes/blandsheep-next-drop.md",
      "bytes": 376,
      "excerpt": "# BLANDSHEEP Next Season Drop BLANDSHEEP is SpikeDaDon's clothing brand (see [[NOTES]] and [[STYLE_GUIDE]]). We are preparing the next-season drop. Full SKU tracking lives in Excel (export a copy as `workspaces/town/blandsheep-drop.csv` so [[Malik]] and [[Moneybagyo]] can review timelines, costs, and margins). Creative promo content pairs with [[Media and YouTube Launch]]."
    },
    {
      "id": 3,
      "label": "daily-town-rhythm",
      "title": "Daily Town Rhythm",
      "group": "notes",
      "path": "notes/daily-town-rhythm.md",
      "bytes": 326,
      "excerpt": "# Daily Town Rhythm Morning Agenda: [[Sammie J]] leads the daily briefing at Village Town Hall covering priorities for BLANDSHEEP, Media/YouTube, DirectPlate, and Research. Workday: Each resident works inside their building on assigned tasks. Night Debrief: The crew gathers at the Ramen Shop to review progress and blockers."
    },
    {
      "id": 4,
      "label": "directplate-hustle",
      "title": "DirectPlate Side Hustle",
      "group": "notes",
      "path": "notes/directplate-hustle.md",
      "bytes": 236,
      "excerpt": "# DirectPlate Side Hustle DirectPlate is one of Spike's side-hustle ideas to validate and build. [[Scouty To Hotty]] researches market demand and competitors, [[Moneybagyo]] checks unit economics, and [[Claudy B]] scopes the MVP build."
    },
    {
      "id": 5,
      "label": "galaxy-neural-network-spec",
      "title": "Galaxy Neural Network \u2014 Build Spec (v2)",
      "group": "notes",
      "path": "notes/galaxy-neural-network-spec.md",
      "bytes": 4557,
      "excerpt": "# Galaxy Neural Network \u2014 Build Spec (v2) The improved prompt for Page 1's living galaxy. Written 2026-11-14 from Spike's request: \"replace my galaxy background with my 3 videos on a loop, with a sound bar; agents get ships, files are tasks, big files are planets and asteroids; every object is my neural network.\" ## Goal Page 1 (`viewer/index.html`) becomes a living map of Spike's AI OS. Every object you see in space stands for something real: a folder, a file, or an agent doing real work. Nothing is decoration pretending to be data. ## 1. Video sky (background layer) - Play the three clips `assets/galaxy/galaxy-loop-1.mp4`, `-2.mp4` and `-3.mp4` (5 s each, 768\u00d7512, with sound) as one endles..."
    },
    {
      "id": 6,
      "label": "jarvis-roadmap",
      "title": "Jarvis Roadmap",
      "group": "notes",
      "path": "notes/jarvis-roadmap.md",
      "bytes": 5880,
      "excerpt": "# Jarvis Roadmap Do one part per session. Run `/clear` between parts and start with: \"Do Part N from notes/jarvis-roadmap.md\". ## Current layout (as of 2026-11-14) - `/` and `/jarvis` \u2192 `viewer/index.html`: Jarvis + moving galaxy (talk, voice, screen vision, setup) - `/dashboard` \u2192 `viewer/hud.html`: crew HUD with live telemetry and deliverable approvals - `/village` \u2192 `index.html` (2D town, character art via `js/sims.js`) - `/city.html`: 3D city. All 6 crew are independent agents in `js/city3d.js` (`agents`, `stepAgent`, `syncAgents` polls `/village/state` every 3s: working \u2192 own building, meeting \u2192 meeting spot, idle \u2192 wander). Take control of anyone where they stand (top-bar picker or C k..."
    },
    {
      "id": 7,
      "label": "media-youtube-launch",
      "title": "Media and YouTube Launch",
      "group": "notes",
      "path": "notes/media-youtube-launch.md",
      "bytes": 253,
      "excerpt": "# Media and YouTube Launch SpikeDaDon's media company has not launched its YouTube channel yet. [[SpikeDaDon]] at Creative Studio owns channel positioning, first 5 video concepts, scripts, hooks, and cross-promotion for [[BLANDSHEEP Next Season Drop]]."
    },
    {
      "id": 8,
      "label": "research-idea-rubric",
      "title": "Research Director Idea Rubric",
      "group": "notes",
      "path": "notes/research-idea-rubric.md",
      "bytes": 366,
      "excerpt": "# Research Director Idea Rubric [[Scouty To Hotty]] (Intelligence Bureau) scouts new business ideas to evaluate for building: 1. Real customer pain and clear demand. 2. Fast $0 / low-cost MVP feasibility with [[Claudy B]]. 3. Distribution fit with [[Media and YouTube Launch]] or [[BLANDSHEEP Next Season Drop]]. 4. Healthy profit margin verified by [[Moneybagyo]]."
    },
    {
      "id": 9,
      "label": "building-briefs",
      "title": "My AI Village \u2014 Building Briefs",
      "group": "references",
      "path": "references/building-briefs.md",
      "bytes": 2814,
      "excerpt": "# My AI Village \u2014 Building Briefs Saved 2026-11-11. One look per job, each with its own shape so buildings can be told apart at a glance. Signs are glowing symbols only: no letters, numbers or logos. | # | Job | Building | What makes it unique | Sign | Colors | |---|-----|----------|----------------------|------|--------| | 1 | YouTube | Broadcast Studio | Glass-front recording room with a ring light inside, camera crane on the roof, big rooftop screen showing a play triangle | Play triangle | Magenta, gold | | 2 | Inbox and email | Mail Depot | Wall of small glowing cubbies (lit = unread), drone landing pads with docked delivery drones, conveyor chute down one side | Envelope | Cyan, bone |..."
    },
    {
      "id": 10,
      "label": "higgsfield-prompts",
      "title": "My AI Village \u2014 Higgsfield Art Prompts",
      "group": "references",
      "path": "references/higgsfield-prompts.md",
      "bytes": 8914,
      "excerpt": "# My AI Village \u2014 Higgsfield Art Prompts Updated 2026-11-11 to match our decisions: cyberpunk palette, top-down camera, low-res first (4K later), Moneybagyo instead of Bill Gates, and the empty town already built in code. Higgsfield makes the art only. Claude builds the game and swaps the art in. Recommended model: **Nano Banana 2**, resolution **1k** (low-res stage). It accepts reference images, so it can match the approved sheet and the founders' photos. Attach as references every time: `approved-sheet.png`, plus the founder's photo when drawing a founder. --- ## Style guide (paste word for word into every prompt) My AI Village is drawn in modern HD pixel art with 16-bit SNES qualities, to..."
    }
  ],
  "links": [
    {
      "source": 0,
      "target": 1
    },
    {
      "source": 0,
      "target": 2
    },
    {
      "source": 0,
      "target": 5
    },
    {
      "source": 0,
      "target": 6
    },
    {
      "source": 0,
      "target": 9
    },
    {
      "source": 0,
      "target": 10
    },
    {
      "source": 1,
      "target": 2
    },
    {
      "source": 2,
      "target": 4
    },
    {
      "source": 2,
      "target": 7
    },
    {
      "source": 2,
      "target": 8
    },
    {
      "source": 4,
      "target": 8
    },
    {
      "source": 7,
      "target": 8
    }
  ]
};
