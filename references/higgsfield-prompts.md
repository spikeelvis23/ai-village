# My AI Village — Higgsfield Art Prompts

Updated 2026-11-11 to match our decisions: cyberpunk palette, top-down camera, low-res first (4K later), Moneybagyo instead of Bill Gates, and the empty town already built in code.
Higgsfield makes the art only. Claude builds the game and swaps the art in.

Recommended model: **Nano Banana 2**, resolution **1k** (low-res stage). It accepts reference images, so it can match the approved sheet and the founders' photos.
Attach as references every time: `approved-sheet.png`, plus the founder's photo when drawing a founder.

---

## Style guide (paste word for word into every prompt)

My AI Village is drawn in modern HD pixel art with 16-bit SNES qualities, top-down three-quarter view, light from the upper left, dark outlines, no text anywhere. The town is a gritty, lived-in cyberpunk neighborhood at dusk: stacked concrete and corrugated-metal buildings, rooftop vents, satellite dishes, tangled cables and exposed pipes, chain-link fences, cracked asphalt paths with glowing curb strips, street lamps, rooftop gardens and scrubby trees in concrete planters. The palette is cyberpunk: obsidian #111114 and charcoal #25252B for the base; antique gold #B89A63, rust orange #A95032, brick red #873E35 and bone #E8E1D5 for materials and trim; and electric cyan #00D9F5, hot magenta #E83FA8 and deep purple #542C75 neon used mainly as light sources in windows, sign panels and lamps. Signs and screens show glowing symbols and abstract shapes, never letters, numbers, watermarks or logos. Every sprite has crisp hard-edged pixels, controlled pixel clusters, two to four shading tones per material, no anti-aliasing, no blur and no gradients, and every building shows a clearly readable front door.

---

## Master brief (adapted from Spike's master build prompt)

**Art benchmark.** The attached approved sheet is the exact look to match: detailed pixel clusters, strong dark outlines, rich shading, the same character proportions, detailed streetwear, and gold, purple, magenta and amber accents on dark charcoal. Not 3D, anime, vector, photo-real or generic cartoon.

**Camera.** Characters: four-direction turnarounds (front, back, left, right). Buildings: top-down three-quarter view with the front door facing the viewer, on a plain dark #111114 background, one building per image.

**Residents (3 men, 3 women):**
1. **SpikeDaDon** (Founder / Creative Director, Creative Studio). Main playable character. His face, skin tone and proportions come from his photo. Blonde-tipped short locs, full beard and mustache. Black luxury cyberpunk streetwear, antique gold hardware and chains, oversized futuristic jacket, techwear trousers, premium futuristic sneakers. Colors: obsidian, antique gold, bone, rust.
2. **Sammie J** (Co-founder / Chief of Staff, Executive Administration). Main playable character. Her face, skin tone and proportions come from her photo. Long blonde hair in a high ponytail with a pink hair accessory. Black and deep-purple cyberpunk streetwear, magenta details, gold jewelry, futuristic utility jacket, techwear trousers, distinctive futuristic sneakers. Colors: obsidian, deep purple, hot magenta, antique gold.
3. **Malik** (Business Strategist, Business Headquarters). Executive cyberpunk streetwear, black and antique-gold jacket, futuristic glasses.
4. **Claudy B** (Software Developer, Development Lab). Cyan and black technical streetwear, utility belt, smart glasses.
5. **Moneybagyo** (Finance Manager, Finance Office). An original character. Refined black and antique-gold executive clothing, smart glasses, finance-tech accessories.
6. **Scouty To Hotty** (Research Agent, Intelligence Bureau). Purple and charcoal techwear, research glasses, utility backpack.

**Identity lock.** SpikeDaDon and Sammie J never change face, hair, skin tone, outfit or proportions between images.

**Buildings:**
- **Creative Studio** (SpikeDaDon): music gear, rooftop speakers, art workshop, display windows, gold and magenta light, glowing headphones symbol. The most distinctive house.
- **Executive Administration** (Sammie J): elegant command center, communications gear, gold and purple light, glowing crown symbol.
- **Business Headquarters** (Malik): multi-level, rooftop comms, strategy-room windows, small courtyard, glowing growth-bars symbol.
- **Development Lab** (Claudy B): server gear, rooftop antennas, cyan windows, glowing bracket symbol.
- **Finance Office** (Moneybagyo): vault-style entrance, gold light, secure rooftop gear, glowing vault symbol.
- **Intelligence Bureau** (Scouty To Hotty): rooftop satellite dishes and observatory dome, purple and cyan light, glowing magnifier symbol.
- **Village Town Hall**: bigger than every house, multi-level, large central entrance, glowing community emblem, rooftop comms dome, gold-lit windows, purple and cyan accents.

**Game sizes (for later downscaling).** Characters about 96×128 px in game. Houses 12–18 tiles wide on a 16 px grid; Town Hall about 24×20 tiles. Keep the larger master images.

**Order.** 1) SpikeDaDon and Sammie J turnarounds, approved first. 2) The other four residents. 3) Six houses and Town Hall. 4) Portraits, idle, walking and working references.

---

## Iteration 1 — the two founders (2 images)

### Image 1: SpikeDaDon
References: `approved-sheet.png` + SpikeDaDon's photo. Model: Nano Banana 2, 1k, 16:9.

> My AI Village is drawn in modern HD pixel art with 16-bit SNES qualities, top-down three-quarter view, light from the upper left, dark outlines, no text anywhere. The town is a gritty, lived-in cyberpunk neighborhood at dusk: stacked concrete and corrugated-metal buildings, rooftop vents, satellite dishes, tangled cables and exposed pipes, chain-link fences, cracked asphalt paths with glowing curb strips, street lamps, rooftop gardens and scrubby trees in concrete planters. The palette is cyberpunk: obsidian #111114 and charcoal #25252B for the base; antique gold #B89A63, rust orange #A95032, brick red #873E35 and bone #E8E1D5 for materials and trim; and electric cyan #00D9F5, hot magenta #E83FA8 and deep purple #542C75 neon used mainly as light sources in windows, sign panels and lamps. Signs and screens show glowing symbols and abstract shapes, never letters, numbers, watermarks or logos. Every sprite has crisp hard-edged pixels, controlled pixel clusters, two to four shading tones per material, no anti-aliasing, no blur and no gradients, and every building shows a clearly readable front door.
>
> Character turnaround sheet of SpikeDaDon, the founder and creative director of My AI Village. Match the attached pixel-art sheet exactly for rendering, proportions and outfit, and match the attached photo for his face, skin tone, blonde-tipped short locs and full beard and mustache. Black luxury cyberpunk streetwear with antique gold hardware and gold chains, oversized futuristic jacket, techwear trousers, premium futuristic sneakers. Four full-body views in one row, evenly spaced and the same size: front, back, left profile, right profile. Plain dark #111114 background. No text.

### Image 2: Sammie J
References: `approved-sheet.png` + Sammie J's photo. Model: Nano Banana 2, 1k, 16:9.

> My AI Village is drawn in modern HD pixel art with 16-bit SNES qualities, top-down three-quarter view, light from the upper left, dark outlines, no text anywhere. The town is a gritty, lived-in cyberpunk neighborhood at dusk: stacked concrete and corrugated-metal buildings, rooftop vents, satellite dishes, tangled cables and exposed pipes, chain-link fences, cracked asphalt paths with glowing curb strips, street lamps, rooftop gardens and scrubby trees in concrete planters. The palette is cyberpunk: obsidian #111114 and charcoal #25252B for the base; antique gold #B89A63, rust orange #A95032, brick red #873E35 and bone #E8E1D5 for materials and trim; and electric cyan #00D9F5, hot magenta #E83FA8 and deep purple #542C75 neon used mainly as light sources in windows, sign panels and lamps. Signs and screens show glowing symbols and abstract shapes, never letters, numbers, watermarks or logos. Every sprite has crisp hard-edged pixels, controlled pixel clusters, two to four shading tones per material, no anti-aliasing, no blur and no gradients, and every building shows a clearly readable front door.
>
> Character turnaround sheet of Sammie J, the co-founder and chief of staff of My AI Village. Match the attached pixel-art sheet exactly for rendering, proportions and outfit, and match the attached photo for her face and skin tone. Long blonde hair in a high ponytail with a pink hair accessory. Black and deep-purple cyberpunk streetwear with magenta details, gold jewelry, futuristic utility jacket, techwear trousers, distinctive futuristic sneakers. Four full-body views in one row, evenly spaced and the same size: front, back, left profile, right profile. Plain dark #111114 background. No text.
