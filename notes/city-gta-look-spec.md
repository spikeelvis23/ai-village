# Nyota Sprawl — "Cyberpunk meets GTA V" look pass (Sun 2026-11-15)

Goal (Spike): the 3D city should read like Cyberpunk 2077 crossed with GTA V. Crisp, not pixelated. Buildings and cars look 4K.
Scope: city.html and the 3D city JS only. index.html, /village, assets/buildings/*.png, js/city-v1/ and the city-v1 tag are untouched.

## What made it look pixelated (found in code)
1. The bloom pipeline (EffectComposer) renders into its own buffer with no anti-aliasing, so every edge is stair-stepped. `antialias: true` only covers the screen buffer.
2. Window textures are 128x128, stretched and repeated over every building and tower.
3. The wet-road roughness map is 512 px for the whole town, so reflections are blocky. The shadow map is 2048 over a 140-unit area, so shadows are blocky.
4. Cars are 5-6 plain boxes, the bus is a stretched car, and flying cars are scaled cars.
5. Reflections come from a neutral grey studio environment, not from the neon city.

## Fix plan
- HD quality: MSAA (4 samples) inside the composer, 4096 shadows over a tighter area, max anisotropy on every texture.
- Windows at 1024 px with frames, mullions, blinds, interior colour variation and dark/lit floors, plus a facade panel texture.
- Ground at 4096 with a 2048 wet-road roughness map: puddles mirror the neon.
- Real neon reflections: capture the finished city once with a CubeCamera and use it as the environment for car paint, glass and wet roads.
- Grade: deeper magenta/teal fog, AgX or ACES exposure tuned, stronger but tighter bloom on neon.
- Cars: new js/vehicles3d.js (Fable, one call): real sedan, sports coupe, SUV, police/taxi variants, a bus, and a hover car.
- Fast quality keeps today's light settings for weak machines.

## Fable prompt (vehicles)
See the Agent call in the session: one file, js/vehicles3d.js, API Village.Vehicles = { car(color, kind), bus(), flyer(color) }. Forward is +z. Car footprint about 0.42 wide x 0.95 long x 0.42 tall (1 unit = 1 town tile). Bus about 0.62 x 2.6 x 0.75. Only classes the local three r160 bundle exports. Shared geometry and material caches, about 12-16 meshes per car.
