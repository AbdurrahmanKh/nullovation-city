# Art: the standards

Sizes, the plot, night colors, GIF rules, the pipeline, the generic buildings. PixelLab's recipes are in pixellab.md, his projects' art in art-projects.md.

## How it works

### Standards

- **Size and plot:** building art is 256 px wide; the map shows it at half size. The plot is drawn into the art: a flat 2:1 diamond with its front corner at the bottom edge, centered. On a building the plot, outline included, spans x 5 to 250 of the 256 px (the kit's `TW = 245 / 4`), the same in every shipped building; a park lot fills the full 256 by 128 with no slab. There are no empty margins above or below. (Checked 7 October 2026 against every shipped GIF; until then this file said the building plot spans the full width, which was wrong.)
- **Style:** true pixel art with hard edges, 2:1 isometric, lit from the top left (left faces lit, right faces in shade), a 1 px dark outline round every shape, and a transparent background. The palette is the city's own, with about 18 to 46 colors per building.
- **Character:** pastel sci-fi in SNES-era style. Colorful with one lead color, never white on white, with soft sci-fi shapes and a little strangeness. The city hall is the standard to reach.
- **Lots:** each lot has its own design: paving, lawns, paths, pools, shrubs. Not every lot needs a ring of grey tiles.
- **Motion:** calm. Slow and uneven, with no visibly repeating pattern; only small things may move fast. A typical building is 40 frames at 200 ms. Motion over open sky, such as steam, cranes, drones, or a swinging dish, needs full frames.
- **Night:** the tool computes night colors itself. Lit windows, neon, and glows keep shining, so every building should give some light at night.
  - **The table:** each of the city's 32 colors has a hand-picked night (`NIGHT` in `30-pixel.js`); Gold, Butter and the two neons keep theirs. A color passing the light rule (`isLightColor`: warm and bright, or neon pink, or neon cyan) stays as it is, a lamp.
  - **Any other color:** the same hue, darker (lightness 0.05 + 0.36 of its own) and quieter, turned a quarter of the way toward blue-violet. Right for cool colors, so the city hall keeps it.
  - **Warm colors off the table (0.1.99):** cream, peach, sandstone, pale yellow and pale pink, most of what PixelLab draws, turned crimson and brick under that formula, since from red, orange and yellow the short way to blue-violet goes through red, and a pale color keeps more saturation than its day had. They take their night from the table instead (`nightFromTable`): in Oklab, each table color that is not a light weighs in by 1 over its distance to the fourth power, shifting the color as the table shifts its own peach, coral, blush, wood and pavement, at 0.8 of its strength; the lightness is one scale for every warm color, 0.55, about what the formula leaves the cool colors, so a shaded side stays darker than its lit side (a scale taken from the nearest table colors flipped some walls' shading); too strong a color for the screen has its chroma pulled in until it fits. Full from 0 to 75 degrees, fading toward the formula from 75 to 100 (toward green) and from 360 down to 345 (toward pink), and for the darkest colors (lightness 0.3 down to 0.12), so outlines keep theirs (`nightWarmth`). Creams turn a quiet taupe, peach walls a dusty mauve, coral a muted red, brass a dark brass. The table, the lights and every cool color keep the night they had; the city hall changes in 5% of its pixels, its pink trim a shade lighter. `art/projects/still_motion.py` mirrors it number for number (the same night for 23,197 colors checked: every color of every building and frame in `Buildings/` and the shipped art, and 20,000 random ones).
- **GIF rules:** at most 256 colors per frame. Every GIF must decode pixel-identical in the tool's own decoder (`src/js/35-gif.js`).

### Pipeline

1. Draw with a building script in `art/buildings/` (the kit is in `art/kit/`: `kit.py` with Canvas, Layer, prism, rounded_rect, circle, composite, ramp, save, tree; plus `shapes.py` for domes and vaults, `lot.py` for lots, `parks.py` for benches and lamps). It renders to `art/out/`, made when missing.
2. Show it for approval with side-by-side comparisons: the original, the current version, the new one.
3. Install: copy the GIF and PNG into `src/buildings/` under the building's id, and the GIF into `art/unslimmed/` too. Update its width, height, and frames in `src/buildings/meta.json`.
4. Optimize: `python3 art/slim_gifs.py` (needs Node; uses gifsicle when it is on the PATH) tries gifsicle -O3, a delta written in Python (each frame after the first keeps only its changed pixels, the rest see-through), and since 0.3.29 rectangles, its own GIF writer (each frame only its changed rectangle, in the smallest palette that holds the colors, a frame clearing its rectangle once shown, disposal 2, where the next turns pixels see-through, which the delta cannot), and keeps the smallest result the tool's decoder reproduces exactly, only if it is smaller than the file already there. Name files to slim only those. Since 0.1.21 it works without gifsicle, which is not installed on Abdurrahman's PC.
5. Build, bump the version, and run the tests.

The app's icon (0.1.67) has its own script, `art/app/icons.py`: it draws the three options shown on 24 October into `art/out/app/` with a sheet at every size on light and dark, and `--install` writes the one picked, the dome, into `src/app/` (section 2, The app).

The original 128 px designs, the canon, live in `art/canon/generics.py` with `art/canon/kit.py`. `python3 art/canon/render.py` draws all eleven into `art/canon/out/` with a contact sheet, for the side-by-side comparisons. The park lots come from `art/lots/lots.py`, which still uses the first 256 px kit, `art/lots/lots_kit.py`. At 0.1.17 every code-drawn building and lot re-renders pixel-identical to the shipped art. The city hall animates Abdurrahman's PixelLab still: `art/buildings/city_hall.py` needs scipy and that still in `art/sources/city-hall.png`. Art that starts from a PixelLab still keeps the still in `art/sources/` and its script beside the code-drawn ones: `art/buildings/drone_port.py` (with the lot check in `art/kit/fixlot.py`), `art/lots/playground.py` (with the edge fill in `art/kit/filllot.py`), `art/lots/sculpture_garden.py` and `art/lots/mini_golf.py` (laid on the park lawn from `art/lots/lots.py`, since Pro drew them no ground), and `art/props/props.py` for the street props. Each re-renders byte-identical from its still.

### The generic buildings

| Building | Design |
|---|---|
| City hall | Abdurrahman's own building: pink-trimmed teal glass under a dome holding a tiny city, lit windows. The standard. |
| Worksite | Rising floors with scaffolding, a tower crane with a swinging jib and a red warning light, a site cabin |
| Habitat pod | A lavender banded pod and dome, glowing portholes, airlock, solar panel, flickering hologram, cyan hover glow |
| Research lab | A white block with sky-blue trims and rounded corners, ribbon windows, a neon ticker over the door, a sweeping dish, a rooftop AC unit, and a bench |
| Data tower | A tall glass tower with lit windows and a cyan strip |
| Hangar | A peach and coral vault with a skylight strip, a glowing bay door, chevron lights, a hovering tug |
| Greenhouse dome | The original's tall glass dome with plants and grow lights, a vestibule, and the original lot's water pool |
| Power station | A floating orb in a turning cage with a gold ring, energy arcs, sparks, and steaming vents |
| Comms spire | A tall banded violet needle with beacons, a glowing antenna ring, and an equipment shed |
| Workshop | A white block with a coral band, a half-open bay door with a warm glow, an angled roof crane with a swaying hook, a cart rolling across the yard, and crates |
| Kiosk | A striped awning, a neon sign whose glyphs flicker and half fail, a steaming cup |
| Home | A pink gabled house at the original's size, chimney, lit windows, fence, mailbox, tree, on the original lawns and path |

The seven park lots are `lot-garden`, `lot-park`, `lot-plaza` and `lot-pond`, drawn in code by `art/lots/lots.py`, and since 0.1.21 `lot-playground`, `lot-sculpture-garden` (the floating stones) and `lot-mini-golf` (the lagoon course), made with PixelLab Pro and animated by `art/lots/playground.py`, `sculpture_garden.py` and `mini_golf.py`. The new three weigh 40 to 41 KB each after slimming, against 3 to 7 KB for the code-drawn ones.

Since 0.3.28 the new art style has its own drawings (The art style, section 2): `src/buildings/<id>-new.gif` for the kiosk, worksite and workshop, and since 0.3.29 the home, hangar, research lab, habitat pod, data tower, greenhouse dome and power station, and since 0.3.30 the comms spire (with their PNG stills), drawn by `art/buildings/<id>_new.py` with the shared `art/kit/detail.py` (and `detail3.py` for the data tower, greenhouse, power station and comms spire) (walls and roofs painted pixel by pixel, cones and cylinders, cast shadows, textured plots), and `lot-<id>-new.gif` for the garden, park, plaza and pond, drawn by `art/lots/lots_new.py` with `lots_new_kit.py` (`python lots_new.py [out] [name ...]`). Each writes to `art/out/` as `<id>-new.gif` and re-renders byte for byte; install by copying into `src/buildings/` and slimming. The old scripts and drawings stay for Old.

## Code

| File | Role |
|---|---|
| `35-gif.js` | The tool's GIF decoder |

## Tests

- **test06_generics:** the generic buildings decoding, and the seven park kinds: all decoded at 256 by 128, the new ones animated in 40 frames, and no park repeating its neighbor.
- **test64_night (0.1.99):** night colors. The table keeps every hand-picked night; windows, neon pink, neon cyan and gold keep shining; every cool color from 100 to 345 degrees, and near-black warm colors, keep the night of the formula until 0.1.98; a cream plaza no longer brick red, a peach wall dusty mauve, not crimson, a pale yellow not red; a coral's lit side lighter than its shade, and four warm ramps' shades in order; round the hue circle a night changes by at most 12 a half degree (58 until 0.1.98, at 70 degrees); the city hall as it was but for under 6% of its pixels; a warm building drawn as PixelLab draws, uploaded, drawn by night in the new colors, its lit window shining and its shading kept, and by day as drawn. Writes `640-night-sweep.png` (by day, until 0.1.98 and now, round the hue circle) and `641-night-city.png`.

## Decisions

### Decided: Art fidelity

- **Art fidelity:** refining keeps the original design, size, and proportions, and adds detail and character. All 12 generics are now ported from their originals at 256 px.

### Decided: Lots

- **Lots:** every lot is its own design, not a grey tile ring.

### Decided: The missing art round

- **The missing art round (7 October 2026, `wizard-rounds/2026-10-07-missing-art-round1.json`, one folder up from the source):**
  - Approved: the street props with the new lavender billboard, the drone port, and the playground.
  - Park kinds: the sculpture garden is the floating stones, and the mini golf is the lagoon course. All three new kinds go into the tool together, so the parks reshuffle once.
  - Held buildings, designs picked: the bus depot is the charging arcade, the apartment block the balcony stack, the cafe the neon cup corner, the library the book stack. Not made yet: Abdurrahman said no buildings for now. The prompts are in the round file.
  - Project buildings: Decision Wizard, Omar Khallouf Website, Game Analysis Frameworks, Local AI, Trips App, Sync and My Home keep their generic buildings; Shop Town Dooter, Congratulations You Exist, My Talks and Give and Grow get theirs later.
  - Leaders now for seven projects: Nullovation City Hall, My Retro Life, Generals and Diplomats, Half Cards, Council of Fun Masters, Decision Wizard and Omar Khallouf Website; the rest later. Concepts are in `leaders/2026-10-07-leader-concepts.md`, one folder up from the source; they are picked through a wizard round before any portrait is made.

## Open items

- Buildings at night (section 4): the warm colors' night built at 0.1.99 and waits for his look in the city at night, the buildings already there included; the Slot Machine's lit sign waits for his yes with the rest of the task's buildings, none of them installed or uploaded.
- The stills behind three animations are not in the source: `art/sources/city-hall.png` for the city hall, and the handheld and ring tower stills in `art/projects/sources/`. Those scripts cannot run until Abdurrahman adds them.
