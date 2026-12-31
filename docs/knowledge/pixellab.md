# PixelLab

The account, every recipe with its settings and cost, what was tried.

## How it works

### Image services

- No image model runs inside Claude itself. Images are drawn in code, made by Abdurrahman in a service such as PixelLab from the city skill's building prompts, or, since October 2026, sent to PixelLab by Claude Code. When PixelLab cannot run, Claude stops and asks; it never draws the piece in code instead unless he asks for that (8 November 2026).
- **The account:** Tier 1 (Pixel Apprentice), 2,000 generations a month, refilled on the 5th. A daily bonus of 5, up to 20, is spent only once the monthly pool is empty. The MCP, the API and the web app all draw from the same pool, and animation tools (PixMiniMax, skeleton v3) need Tier 1 or higher.
- **Claude Code and PixelLab:** the PixelLab MCP is connected in Claude Code. It takes images only as URLs or inline base64, so it cannot read a local file; `art/pixellab.py` sends local images to the v2 API (`https://api.pixellab.ai/v2`) instead. Its token comes from the `PIXELLAB_SECRET` environment variable and is never written to a file, and downloads go to `art/out/pixellab/`, which git and the archive leave out.
  - `python art/pixellab.py balance` prints the generations left.
  - `pro "prompt" --style REFERENCE.png --size 256x256 --name NAME` is the recipe for building stills (256x256) and park lots (256x128). It sends Pro (`/generate-image-v2`) the prompt with a local image of the city's own art as its style reference, then downloads the result.
  - `job ID --name NAME` waits for any job and downloads its images.
  - Everything the settled recipes do not use was taken out at 0.1.19: PixMiniMax's `animate`, the `gif` fitting, and a generic `call`.
- **PixMiniMax** (animate with text): animates any image from a motion description. Frames up to 256 by 256, 4 to 40 frames in multiples of 4. It returns the frame count plus one: index 0 is the input unchanged. Priced by generation time: 6 generations for a 40-frame clip; at 64 by 64, 4, 8, 16 and 40 frames cost 1, 1, 2 and 6. Sizes just above 64 or 128 px cost less than just below. Enhance prompt adds 0.05. The docs say 1 to 6 minutes. Subject, pose, view and facing left out are read off the image by a model, which can decline; the job then fails asking for them.
  - The first real run (October 2026): the city hall at 256 by 192, 40 frames, billed 5 generations and took 10 minutes. It redraws the whole building every frame, not only what moves: 5,000 to 13,800 pixels differ from the still in each frame, outlines shimmer, the palette jumps lighter halfway, and a magenta burst appears at the drone pad. The fitted GIF has 173 colors and weighs 385 KB, against 15 KB for the shipped one. It was not installed.
- **Pro Flash:** one image per call, prompts up to 2,000 characters (the Pro tool is recommended for longer ones), with an optional style image.
  - Create: native sizes 16 (experimental), 24, 32, 32 by 48, 48, 64, 96 by 64, 96 and 128; custom sizes from 16 to 256 px in steps of 4 (beta). Provisional cost: 6 generations at 128 by 128, 9 at 256 by 192 or 256 by 256.
  - Edit and inpaint: from 32 to 256 px, at the source's size; the canvas never grows. Inpaint keeps every unmasked pixel exactly. Edit is quoted at 9 generations at 256 by 192.
  - Object and character: up to 256 px, with 1 or 8 directions. Saving an existing image as a one-direction object is free; eight views charge only the rotations.
  - Quotes come free from the MCP's `get_pro_flash_capabilities` with an operation and size; the bill on completion is what counts.
- Bitforge is limited to 200 by 200.

### PixelLab workflow

A testing phase (from October 2026): nothing is made in bulk until each kind of art has a recipe Abdurrahman approved. One small test at a time, each announced with what it tests, the tool, the settings and the quoted cost, with the balance checked before and after. The cheapest settings that answer the question; testing stops at 300 generations unless he raises it. Nothing is installed or added to the app; results are shown beside what they are compared with, and map art also in a city screenshot at 1x and 2x. Each recipe below is marked testing until he approves it, then settled. The tests, in order: building motion, leader portrait, street props, citizen, building still, park lot. When all six are settled, the month's list starts.

The testing phase ended on 6 October 2026: five recipes settled and citizens cancelled, for 135 generations spent on tests.
- Everything the tests made sits in `_extras/pixellab-tests/`, one folder up from the source and outside git, with a note in `_extras/README.txt`.
- The scripts that made the city screenshots, and the two lot fixes, are in its `helpers/` folder.

**1. Building motion (settled, October 2026): the code animation.**
- **The recipe:** a script in `art/buildings/` changes existing pixels of the still: windows, twinkles, rotors, a glint. It costs no generations. The city hall changes about 400 pixels per frame (at most 607) and weighs 15 KB after `art/slim_gifs.py`. The still can come from PixelLab; the motion is drawn in code.
- **Tried and not picked: PixMiniMax with cleanup** (5 generations, test 1):
  - Tool and settings: PixMiniMax (`/animate-pixminimax`, run by a command `art/pixellab.py` dropped at 0.1.19), 40 frames, with all four caption fields (subject, pose, `--view "high top-down"`, `--direction south`) and a seed. Prompt shape: "Calm ambient loop. The building, walls, dome and plot stay perfectly still, with no camera movement and no shaking. Only small lights change:", then each light and what it does.
  - Raw, it was not usable: it redrew the whole building every frame (about 13,500 pixels), the palette jumped lighter halfway, outlines shimmered, and a magenta burst appeared at the drone pad.
  - A local cleanup (keep the still's silhouette, snap pixels within 72 of the still back to it, map the rest to the still's colors) brought it to about 850 changed pixels per frame, but still left stray marks to fix by hand.
  - It cost 5 generations and about 10 minutes for 256 by 192 at 40 frames. The API's `drift_threshold` color de-flicker was not tried.
  - Files: `test1-compare.gif`, `test1-sheet.png`, and the city shots `test1-city-*` in `_extras/pixellab-tests/`.

**2. Leader portrait (settled, October 2026): Pro Flash at 128 px.**
- **The recipe:**
  - Design the leader with the city skill's builder part (the builder skill until 0.1.72).
  - Tool: `create_image_pro_flash` at 128 by 128, transparent background. 128 px only; the tool can show it at half size.
  - Prompt shape: subject only. "Head and shoulders portrait of ... facing the viewer:", then hair, clothing, the one or two props that tie the leader to the building, expression, and "soft light from the top left". Pro Flash has no facing setting, so when the pose matters, say it firmly: "looking straight at the viewer, front view".
  - Cleanup: none needed. The alpha comes back hard.
  - Cost per finished piece: 6 generations and about 30 seconds per try. Each call gives one image, so a miss costs another 6.
- **Why not the others:** Pixen (1 generation) had the city's crisp look but no shoulders. Pro (20 per call, 4 candidates at 128 px, so about 5 each) followed the brief most closely, but costs more per finished piece.
- **Why models differ on one prompt:** only Pixen has a facing setting; Pro Flash and Pro read the pose from the words alone, and a seed does not carry across models.
- **First use of the recipe, Ines redesigned** (6 generations, 20 seconds): Abdurrahman kept the concept but asked for a dark-haired, mysterious woman with a poker face.
  - Prompt: "Head and shoulders portrait of a mysterious woman, a cipher keeper, looking straight at the viewer, front view:", then a sleek dark chin-length bob with a faint violet sheen, a high pale lavender stand-up collar edged with gold glyphs, the keyhole loupe over her left eye, the cloud pin, "an unreadable poker face with calm half-lidded eyes and a closed neutral mouth", and light from the top left.
  - Result: front view as asked, the expression unreadable, and every concept piece kept. 33 colors, hard alpha, the figure about 83 by 95 px on the canvas.
  - File: `test2-ines-redesign.png` (before and after, at 1x and 3x on light and dark), and the `test2-proflash-128-ines2` folder.

**The test, in full:** SwiftCoder's leader, Ines Tumbler, Cipherwright and keeper of the rings, designed with the builder skill to belong to the Ring tower: mint-silver hair swept up like its dome, a lavender collar ringed with gold glyphs, a brass loupe with a keyhole lens, a sky-blue cloud pin for the Gist sync. Signature color lavender, with gold.
- **Pixen, first run** (2 generations):
  - Tool: `create_image_pixen` through the MCP.
  - Settings: 64 by 64 and 128 by 128, transparent background, facing south, single-color black outline, one seed for both.
  - Prompt shape: subject only. "Head and shoulders portrait of a calm cipher keeper facing the viewer:", then hair, collar, loupe, pin and expression, and "soft light from the top left".
  - Cleanup: none needed. The alpha is already hard, with a dark outline; 31 colors at 64 px, 67 at 128 px.
  - Cost per finished piece: 1 generation per size, about 30 seconds each.
  - The 128 px reads well: the keyhole loupe, the glyph collar and the cloud pin all show.
  - Two faults:
    - The collar came out as a deep plum ring the head sits inside, with no shoulders.
    - The 64 px is a different person (long hair, a handled magnifier), so one seed does not hold a leader across sizes.
- **Pro Flash, same prompt and seed** (11 generations):
  - Tool: `create_image_pro_flash` through the MCP, at 64 by 64 and 128 by 128 with a transparent background. It has no outline or facing settings, and a style image is optional; none was used.
  - Cost: 5 generations at 64 px and 6 at 128 px, about 30 seconds each, billed as quoted.
  - The result is a real head and shoulders: a plum coat with a stand-up glyph collar, a brass keyhole loupe, and the cloud pin. 40 colors at 64 px, 75 at 128 px; the alpha is hard.
  - Against Pixen: better composition and more character, but darker and muddier colors, a softer outline that is missing in places, and spiky silver hair instead of the swept mint crest.
  - The 64 px is again a different person: grey hair, a violet eye, a blue coat.
- **Both tools:** one prompt and one seed do not keep a leader the same across sizes. The recipe must make one size from the other, or use a reference image.
- **128 px only:** Abdurrahman dropped the 64 px size after the first two runs. A 128 px portrait can show at 64 the way the map shows 256 px buildings at half size.
- **Pro, same prompt and seed, 128 px** (20 generations):
  - Tool: `create_image_pro` through the MCP, the API's `/generate-image-v2`. One call returns 16 candidates at 43 to 85 px and 4 at 86 to 170 px. It takes up to 4 labelled reference images and a style image; none was used.
  - Cost: quoted 20 to 40 per call, with no quote tool; billed 20 for 4 candidates, about 2 minutes.
  - It followed the brief most closely: a pale lavender stand-up collar with gold glyphs, the swept mint-silver crest, the keyhole loupe, and the cloud pin. All four candidates are the same person, so a pick is about pose and framing.
  - About 30 colors each, close to the city's own count per building; the alpha is hard.
  - Three of the four sit small in the frame (about 65 to 75 px wide); candidate 4 fills it (93 by 126). The look is older and sterner than the other tools'.
- Files: `test2-compare-128.png` (Pixen, Pro Flash and Pro's 4 candidates at 1x and 3x, on light and dark), `test2-compare.png`, `test2-portraits.png`, and the `test2-pixen-*`, `test2-proflash-*` and `test2-pro-128` folders, in `_extras/pixellab-tests/`.

**Leader portraits since 20 October 2026: Pro at 256 in the city's character style.**
- **The style:** every city character follows Lulu's SNES look, as in the installed Proxima and Gus; Abdurrahman turned down a blend of styles. He makes characters in PixelLab only from now on, with his own style text ("Art Style: 16-bit SNES Pixel Art ...") and the installed portraits as style references.
- **How the second set was made** (`leaders/portraits-v2/`, one folder up from the source; its README has the details): PixelLab Pro (`/generate-image-v2`) at 256 by 256, transparent background, seed 2106, one try each, 10 generations a job. `make.py` sends the prompts in `jobs.json`, with the key from `_extras/pixellab.key`, never printed or written; `inpaint.py` sends Pro inpaint (`/inpaint-v3`).
  - Six of the leaders picked in Leaders Round 1 (`wizard-rounds/2026-10-07-leaders-round1.json`): Talal, Omar and Quill from reference images, Cassius Bell, Remy Cartridge and Chef Basil from their concepts, all with Proxima as the style image. Lucian Galade, the seventh, Abdurrahman made himself.
  - Proxima as the style image, with "big head proportions", made Cassius, Remy and Basil come out cute and anime. Gus as the style image and "realistic adult proportions" fixed it: General Cassius Bell in a navy uniform and peaked cap (the name may change), an original diplomat, Ambassador Mirela Voss, Remy redone (`remy-v2`, which Abdurrahman kept over an inpainted friendlier one) and Chef Basil redone with a full beard.
  - Pro inpaint fills the see-through background white, so only the masked boxes are pasted back.
  - None of them is in the app: since 0.1.51 they are uploaded in the leader panel (section 2, Leaders).

**3. Street props (settled, October 2026): a Pixflux front and a Pro Flash back, mirrored for the other two sides.**
- **The recipe:**
  - Front: `create_image_pixflux` with isometric on, high top-down view, transparent background, single-color black outline, and the city's 32 colors forced as the palette. 1 generation.
  - Back: `create_object_pro_flash` with the front as its first frame, 8 directions, high top-down view. 1 generation.
  - Prompt shape: "A small <prop>:", then its parts and colors, then "Pastel sci-fi street furniture, isometric view, light from the top left."
  - Cleanup: pick the true back by eye (the same diagonal, turned around), then `python art/props/props.py`: it snaps both views to the 32 city colors (read from `CITY_PALETTE` in `src/js/30-pixel.js`, nearest by the redmean distance), clears each still's known flaws and any stray speck, adds a 1 px dark outline where Pixflux left none, and sets the back on the front's canvas, standing on the same spot.
  - Sizes: art at double detail, shown at half size, like buildings. Bus stop and billboard 64 by 64, vending machine 32 by 48, bin 32 by 32. Abdurrahman approved the size.
  - Facing: a prop faces the street it stands on. A front faces one of the two near streets as drawn, and its back the opposite one; mirrored, a view faces the other street on the same side of the camera. So look at which way a new front faces and write it in `src/buildings/props.json` as `faces`, `se` or `sw`: the bus stop's and billboard's face the south-east street, the vending machine's and bin's the south-west. A flat prop's long side runs along the street it faces, so its top edge rising to the right means `se`. The tool mirrors each view on the side it does not face.
  - Cost per finished prop: 2 generations, for all four sides.
- **The finished set (approved 7 October 2026, in the missing art round, with the lavender billboard):**
  - The stills are in `art/sources/props/`, a front and a back per prop. `art/props/props.py` writes `art/out/props/<prop>-front.png` and `-back.png`, and `props-sheet.png` with the stills beside the finished four sides on dark and light.
  - The bus stop, vending machine and bin are the test 3 props, finished for free: the vending machine's teal patch and the bench ghost behind the bus stop are gone. The script clears flaws by box and color in each still's own pixels (`FLAWS`), and drops pieces under 8 px, or under a twentieth of the prop.
  - The test billboard had no dark outline at all, and its back was a plain white slab. A second billboard was made with the same recipe (2 generations): seed 2106, the prompt "a slim lavender post on a round pale base, holding a rounded lavender frame around a glowing translucent cyan hologram panel ...". It came out with a lavender frame, a pink top and the cyan screen, still without an outline; its back is the rotation's `north` view. It is outlined in code. Abdurrahman picked it over the test billboard, which is left in `_extras/pixellab-tests/test3/`.
  - City shots, with the props round a park block at 1x and 2x: `props-city-1x.png` and `-2x.png`.
- **Placement on the map:** decided in the street props round; see section 6, Street props. Not built.

**The test, in full:** a bus stop, a vending machine, a holo billboard (icons, no words) and a bin, as one styled set.
- **Scale:** props are drawn like buildings, at double detail and shown at half size. Art sizes: bus stop and billboard 64 by 64, vending machine 32 by 48, bin 32 by 32. People on the map are 5 by 7 px sprites.
- **Prompt shape:** "A small <prop>:", then its parts and colors, then "Pastel sci-fi street furniture, isometric view, light from the top left." The shared phrase ties the set together.
- **Pixflux** (4 generations, 1 each, about 15 to 30 seconds):
  - Settings: `create_image_pixflux` with isometric on, high top-down view, transparent background, single-color black outline, one seed, and the city's 32 colors forced as the palette (`_extras/pixellab-tests/test3/city-palette.png`, read from `CITY_PALETTE`).
  - Every color is a city color (13 to 25 per prop), so the props get the tool's hand-picked night colors, and the angles are true 2:1 isometric.
  - The detail is rough: the bus stop's sign is a red and teal smudge, the billboard's icons blur and it reads as a plain screen rather than a hologram, and the vending machine has a stray teal patch at its foot.
- **Pro Flash** (20 generations, 5 each, 20 seconds to 2 minutes):
  - Settings: `create_image_pro_flash`, transparent background, one seed. The bus stop came first; the billboard used it as its style image (by `source_image_id`), and the vending machine and bin a 32 by 32 crop of it, since a style image must fit inside the target canvas.
  - The result is crisp and charming and reads as one set: the same outline, shading and finish. The billboard is a real hologram showing a star, a heart and an arrow.
  - No color is a city color (29 to 50 per prop), and the angles are front or three-quarter views rather than true 2:1 isometric, which shows beside the buildings.
- **Pro Flash snapped to the city's colors** (free, local): each color mapped to the nearest of the 32. It keeps the Pro Flash look with 12 to 22 colors per prop, and gains the night colors.
- **At real size:** all three sets read at 2x. At 1x the props are small smudges of color, the bus stop and billboard still recognizable. The props come out larger than real life beside 7 px people (the bin stands about two people tall), so smaller canvases may be needed.
- **Abdurrahman's read:** Pixflux leads, since its props look more isometric, and the size is right.
- **The facing rule (decided):** a prop faces the street it stands on. On a block's south and east sides we see its face; on its north and west sides, its back. So each prop needs a front and a back view.
- **Back views, Pro Flash object rotations** (4 generations, 1 per prop, 2 to 2.5 minutes):
  - Tool: `create_object_pro_flash` with the Pixflux image as `first_frame_base64`, `n_directions` 8, view "high top-down", and the prop's prompt. Starting from an existing image charges only the rotations, 1 generation per prop. The 8 views download as a zip from `/mcp/objects/<object id>/download`.
  - The tool takes the given image as its "south" view and draws the other 7. The true back is the original turned around on the same diagonal: the "north" view for the bus stop and billboard, but "north-east" for the vending machine, whose "north" came out flat-on. So the back is picked by eye per prop. The bin is round, so any view serves.
  - The views add colors outside the city's (up to 36 per view), so they are snapped to the 32 city colors after, free and local. The vending machine's stray teal patch carries into every view.
  - **Four sides from two images:** the front faces the south-west street. Mirrored, it faces the south-east street. The back serves the north-east side, and mirrored, the north-west side. (This held only for the vending machine and the round bin. The bus stop's and billboard's fronts face the south-east street, so at 0.1.22 they stood sideways on every side; fixed at 0.1.23 with `faces` in `props.json`.)
  - Mocked round a park block at 1x and 2x, with two props per side: faces on the south sides, backs on the north sides. Every prop reads as facing its own street. Front-side props overlap the lot behind them, the way isometric depth works.
- Files (test 3): `test3-rotations.png` (each prop's 8 views), `test3-backs.png` (the back candidates), `test3-block-1x.png`, `test3-block-2x.png` and `test3-block-2x-close.png` (props round a park block), `test3-props.png` (both sets at 1x and 4x, on light and dark), `test3-city-1x.png`, `test3-city-2x.png` and `test3-city-2x-close.png` (Pixflux, Pro Flash and snapped on the sidewalk by the city hall, pasted onto screenshots), and the prop folders in `_extras/pixellab-tests/test3/`.

**4. Citizen (cancelled, October 2026): citizens stay code-drawn.**
- Abdurrahman loved the courier, but at 16 px on the map they looked like giants walking round the city. The old 5 by 7 px people are the right size, and their abstraction is part of their charm.
- So PixelLab is not used for citizens. Any improvement to the people is drawn in code, at their size.
- **What the test found, for any later sprite work:**
  - 2 directions plus mirrors are enough on this map.
  - `size` is the canvas, not the figure.
  - A citizen with walk, talk and sit costs 7 generations.

**The test, in full:** the courier, a delivery courier in a mint jacket and a pale lavender cap, with a boxy coral parcel pack showing a small glowing cyan screen, and light sneakers.
- **How many directions:** people on the map only move along the two diagonals. Sidewalks, zebra crossings and the walk into a building all run along the plot edges. So only the four diagonal views are ever seen, never straight up, down, left or right. Today's code-drawn people do not face any way at all.
- **The courier** (1 generation, about 1 minute):
  - Tool: `create_character` in standard mode, 8 directions, `size` 48, view "high top-down", single-color black outline, basic shading, medium detail.
  - Standard mode costs 1 generation for 4 or 8 directions alike.
  - `size` sets the canvas, not the figure: it came back on a 68 px canvas with the figure about 46 px tall, about 23 px on the map. Abdurrahman chose about 16 px, so the next try asks for about 32.
  - 25 to 27 colors per view; the alpha is hard.
- **The walk on the 4 diagonals** (4 generations, 1 per direction, 1.5 to 2 minutes each):
  - Tool: `animate_character` with the template `walking-8-frames`, 8 frames.
  - The north-west job failed once ("heavy load") and was not charged. It was retried into the same group with `animation_group_id`.
- **4 real directions against 2 plus mirrors:** the courier is close to symmetric, so a mirrored south-east walk is hard to tell from the real south-west one, and the same holds for north-east and north-west. Walking round a park block at 1x and 2x, the two versions look the same.
  - With mirroring, a walk costs 2 generations instead of 4 (or 8 for every direction).
  - A lopsided design, such as a bag on one shoulder, would swap sides when mirrored.
- **Approved:** 2 directions plus mirrors, at about 16 px tall on the map.
- **The courier at 16 px, with walk, talk and sit** (7 generations):
  - The courier: `create_character` as before, but `size` 32. It came back on a 48 px canvas with the figure 31 to 33 px tall, so 16 px on the map, as chosen. 1 generation, under a minute.
  - Same concept, but without the dark outline (that setting is only a hint) and in softer colors than the first courier.
  - Walk: the `walking-8-frames` template on south-east and north-east, 8 frames. 1 generation each.
  - Talk: `animate_character` in mode "v3" with "standing in place, talking calmly and gesturing with one hand", 8 frames plus the reference frame. 1 generation each, 1 to 3 minutes. One arm sweeps out and back; it reads as talking.
  - Sit: mode "v3" with "sitting down on a low bench and staying seated, hands resting on knees", 8 frames plus the reference. 1 generation each. It is a sit-down move that ends seated, not a loop, so on the map its last frame is held while someone sits.
  - The animations carry 26 to 37 colors.
  - In the city at 1x and 2x on the plaza: a pair talking face to face on a sidewalk (south-east and mirrored north-west), couriers walking two sidewalks, and one sitting on the plaza's bench seat (mirrored to face south-west). Everything reads at 2x; at 1x the figures are small but readable.
- **The recipe it would have been:**
  - The character: standard mode, `size` 32 for a 16 px figure, 1 generation.
  - The walk: the template, 1 per direction.
  - Talk and sit: v3, 1 per direction.
  - 2 directions drawn, 2 mirrored, 7 generations in all.
  - The 16 px courier also lacked the dark outline.
- Files: `test4-courier-views.png` (the first courier's 8 views), `test4-walk-compare.gif` (each real diagonal beside the mirrored other), `test4-city-1x.gif` and `test4-city-2x.gif` (4 real directions against 2 plus mirrors), `test4-courier32-views.png` (the first and the 16 px courier), `test4-courier32-actions.gif` (walk, talk and sit, real and mirrored), `test4-courier32-frames.png` (every talk and sit frame), `test4-life-1x.gif`, `test4-life-2x.gif` and `test4-life-2x-close.png` (life on the plaza), and the courier files in `_extras/pixellab-tests/test4/`.

**5. Building still (settled, October 2026): Pro at 256 px with a reference building, then a lot fix in code.**
- **The recipe:**
  - Tool: Pro at 256 by 256 with a transparent background: `python art/pixellab.py pro "prompt" --style src/buildings/city-hall.png --name NAME`.
  - Reference: one of the city's good buildings as `style_image` (image, size, and a usage line asking to match its palette, outline, shading and detail). The city hall is the standard, and the reference must fit inside the canvas.
  - Prompt shape: the builder's full prompt (the city skill's building part): the hero structure, the supporting pieces and the lot in plain colors, then "Isometric pixel art, 2:1 isometric view, standing on a square isometric plot, light from the top left, 1 px dark outline."
  - Cleanup, the lot check: `art/kit/fixlot.py` measures the lot against the city hall's plot (x 5 to 250). An exact match is kept as drawn; the drone port and Half Cards came out exact. A 2:1 lot of another size or a little off center is redrawn on the city's plot in its own colors, with the original's surface and building laid on it, the ground carried out along the tile joints to the new rim, and the original's rim, slab and outline left out. A lot that is not 2:1 (a turned camera, such as the council hall's at slope 0.59) is refused. Free.
  - Motion: drawn in code on the still, a script per building in `art/buildings/`.
  - Cost per finished building: 20 generations (quoted 20 to 40) and about a minute. Abdurrahman makes few buildings, so 20 each is fine.
- **Why not the others:**
  - Pixflux (1 generation) is clean and cheap but draws at a different scale: big windows and a person-sized door make it read as a small two-room building beside the city hall's tower, and it cannot take a reference.
  - Pro Flash (9) gives Abdurrahman odd results, and here drew the lot with a steeper, turned camera.
- **The first lot fix was a mistake:** it stretched the drone port's plot to the full 256 px, about 5 px wider on each side than every other building, and its two leftovers (a faint double line on the back-left edge, and a strip without tile joints along the new rim) came from that stretch. The Pro lot already matched the city's plot. The old helper, `_extras/pixellab-tests/helpers/fixlot.py`, is replaced by `art/kit/fixlot.py`.
- **The finished drone port (approved 7 October 2026; held out of the app):** `art/buildings/drone_port.py` reads `art/sources/drone-port.png` (the test 5 Pro still), checks its lot, and writes `art/out/drone-port.gif` and `.png`: 256 by 189, 40 frames at 250 ms, 98 colors, 80 KB, up to 835 pixels changed per frame, decoding exactly in the tool. Not slimmed: `art/slim_gifs.py` works only on `src/buildings/`, and the drone port is held out of the app.
  - Motion: a slow uneven chase round the pad's 8 lights, which glow at night; 3 side lights breathe; the drone's 4 rotors spin; its nav lights take turns; the tower's pink beacon blinks 3 times a loop; the hangar door's glow and its light on the paving breathe; 3 locker lights come on now and then. Two wall shades were nudged so the walls do not glow at night.
  - By night the butter-cream walls turn a strong brick brown, the way the tool darkens warm colors.
  - Shown in `art/out/drone-port-sheet.png` (the still, its lot against the city hall's plot, frames by day and by night), `drone-port-preview.gif`, and the city shots `drone-port-city-1x` and `-2x`.
- **The test, in full:**

The drone port, picked from the held buildings (bus depot, drone port, apartment block, cafe, library), none of which had a design on file.
- **The design:** a rounded two-storey hub of pale panels with mint trims, the lead color. A round rooftop landing pad ringed with glowing mint lights holds a small white drone. Around it: a control-tower pod with teal glass and a pink beacon, a glowing hangar door, a lavender parcel-locker wall and coral parcels. The lot is pale paving with two gold-ringed landing pads and a lawn strip with shrubs.
- **The prompt shape:** the builder's full prompt: the hero structure, the supporting pieces and the lot in plain colors, then "Isometric pixel art, 2:1 isometric view, standing on a square isometric plot, light from the top left, 1 px dark outline."
- **Pixflux** (1 generation, about 30 seconds):
  - Settings: 256 by 256, isometric on, the city colors forced, single-color black outline.
  - It ignored the transparent-background setting at this size and came back on solid lavender, which was keyed out afterwards (a free flood fill from the corners).
  - Plainer and boxier, all 30 colors city colors, and its lot is a small square, not the full-width plot.
- **Pro Flash with the city hall as style image** (9 generations, about 30 seconds):
  - Sent with a one-off script (in the extras' `helpers/`) as the API's nested `style_image` (image, size and usage). The MCP's style image takes only a URL, inline base64 or an owned image ID.
  - It reads as part of the city. Every design piece is there, with 54 colors (none of them city colors) and hard alpha.
- **The lot is skewed:** the Pro Flash lot's front corner sits 9 px right of center, its left corner is 13 px higher than its right, its two front edges differ in length (134 and 116 px), and they slope at about 1.6 to 1, not 2 to 1. The image uses a slightly different camera, so warping it cannot fix the lot without smearing the pixels. At 2x in the city the lot reads as slightly turned on its plot.
- **Abdurrahman's read:**
  - He first took Pro Flash for buildings, but on seeing it alone he preferred the Pixflux building's proper look, though he liked the Pro Flash design idea more.
  - Pro Flash often gives him odd results, and he usually makes buildings with Pro (20 to 40 generations), so Pro is tested next.
  - Using a good building as the reference stays: the city hall is the standard. A reference must fit inside the canvas, so at 256 by 256 the data tower (314 px tall) and the comms spire (329) cannot serve.
- **Pro, same prompt, seed and city hall reference** (20 generations, about 1 minute):
  - Tool: the API's `/generate-image-v2`, with the same nested `style_image` as Pro Flash; `art/pixellab.py pro` now sends exactly this request. At 256 px it returns one image; it billed 20 of the quoted 20 to 40.
  - The result is a butter-cream hub with mint trims, the rooftop pad and drone, the control tower with its pink beacon, a glowing hangar door, the lavender lockers, coral parcels, two gold chevron pads on lavender tiles, and shrubs. 57 colors, hard alpha.
  - Its lot is the plot's shape: the front corner at the center, both front edges sloping 0.51, and 245 px wide. The test read that as 5 px short on each side; in fact it is exactly the city hall's plot (see the first lot fix, above).
  - In the city at 2x it sits flat on its plot like the city hall.
  - For comparison, Pixflux's lot slopes 0.54 and is a little lopsided, and Pro Flash's slopes about 0.63 and is turned.
- **Why Pixflux looked plainer:** it is PixelLab's fast 1-generation model, and at 256 px it simplifies. The round hub became a box and the lockers were dropped, it had no reference image, and the forced 32 colors leave little room for glow and shading. Its isometric setting and the city colors give it the clean, proper look.
- **The plot to match:** a 2:1 diamond spanning x 5 to 250 with its outline, a 5 px slab under the two front edges, and the front corner at the bottom center (`art/kit/kit.py`, `art/kit/lot.py`).
- **Next:** a lot fix. Two ways:
  - Free: lift the building off and set it on a lot drawn in code.
  - 9 generations: Pro Flash inpaint over an exact code-drawn lot, so the lot is right from the start.
- Files: `test5-pro-lotfix.png` (Pro before and after the lot fix), `test5-city-pro-fixed-1x/2x` (the fixed drone port in the city), `test5-compare-pro.png` (Pixflux, Pro Flash and Pro), `test5-city-2x-all.png` (the city hall and the three drone ports on one plot at 2x), `test5-city-pro-1x/2x`, `test5-proflash-alone.png` (Pro Flash with the plot outlined), `test5-compare.png` (the city hall, Pixflux and Pro Flash), `test5-city-proflash-1x/2x` and `test5-city-pixflux-1x/2x` (each drone port on the city hall's plot), `test5-city-2x-close.png` (the three plots side by side), and `_extras/pixellab-tests/test5/`.

**6. Park lot (settled, October 2026): Pro at 256 by 128 with a park lot as reference, then an edge fill.**
- **The recipe:**
  - Tool: Pro at 256 by 128 with a transparent background: `python art/pixellab.py pro "prompt" --style <a park lot PNG> --size 256x128 --name NAME`.
  - Reference: the first frame of one of today's park lots (`src/buildings/lot-*.gif`) as `style_image`, asking to match its palette, outline, shading, scale and detail.
  - Prompt shape: the lot's ground, then its pieces in plain colors, then "Everything small and low, seen from above. Isometric pixel art, 2:1 isometric view, flat ground tile, light from the top left, 1 px dark outline."
  - Cleanup: `art/kit/filllot.py`. `fill_lot` fills every empty pixel inside the diamond today's lots cover (columns 0 to 255) from its nearest neighbor; `trim_lot` clears the 1 to 2 px ragged strips outside it, keeping tree tops, as today's lots have them. Free.
  - Motion: drawn in code on the still, 40 frames at 200 ms like the other lots.
  - Cost per finished lot: 20 generations.
- **The finished playground (approved 7 October 2026, in the tool since 0.1.21):** `art/lots/playground.py` reads `art/sources/lot-playground.png` (the test 6 Pro still), fills and trims it, and writes `art/out/lot-playground.gif` and `.png`: 256 by 128, 35 colors, 68 KB, 7 to 45 pixels changed per frame, decoding exactly in the tool.
  - Motion: the carousel's six cyan orbs light one after another so it seems to turn (shifting its pixels was not clean at about 22 px wide); the front swing seat sways a pixel at uneven times; a glint runs down each slide once a loop; a butterfly drifts on a closed path.
  - The orbs now use the city's glow cyan, so they shine at night. The sand and swing-frame cream was made a touch paler, since the tool lit it like a lamp at night.
  - Shown in `art/out/lot-playground-compare.png` and the city shots `lot-playground-city-1x`, `-2x` and `-2x-night`.
  - Installing a park kind reshuffles every park: a plot's kind is a hash of its position modulo the number of kinds (`lotVariant` in `src/js/40-map.js`).
- **The sculpture garden and mini golf concepts (7 October 2026, made as stills for Abdurrahman to pick):** three concepts each from the missing art round, all six made at once with the recipe (120 generations, 20 each, seed 2106), each with the closest of today's lots as its style image: lot-garden for the garden of forms, lot-plaza for the reflecting court, lot-pond for the lagoon course, lot-park for the floating stones, windmill course and planet course.
  - Pro drew no ground under three of them: the floating stones covered 26% of the diamond, the windmill and lagoon courses 57%, with their pieces on transparency. Filling from neighbors would smear the pieces, so they were laid on today's park lawn drawn in code (`ground` in `art/lots/lots.py`), leaving out the dark rim Pro drew round the windmill course's edge. So the recipe's cleanup becomes: when the lot covers less than 90% of the diamond, lay it on the code lawn; otherwise fill the edge.
  - The garden of forms, reflecting court and planet course came out with their own ground (96.6 to 100%). The planet course's ground is dark lavender with stars, the darkest plot in the city.
  - Files in `art/out/parks/`: one PNG per concept, `parks-sheet.png` (today's four lots and the six concepts), and `parks-city-1x.png` and `-2x.png`, a page copy whose park kinds are today's four plus the six. The script that made them was a one-off in the session scratchpad.
  - Abdurrahman picked the floating stones and the lagoon course, installed at 0.1.21 with the playground:
    - `art/lots/sculpture_garden.py` (still `art/sources/lot-sculpture-garden.png`): Pro drew six stones, not five. Each lifts 1 px off its plinth at its own slow pace and drops back, each plinth's glow breathes through four cyan levels on its own curve, and a pink butterfly drifts. The glows use the city's glow cyan, so they stay lit at night, and the gold stone glows too. 38 colors, 39 to 548 pixels changed per frame.
    - `art/lots/mini_golf.py` (still `art/sources/lot-mini-golf.png`): the lighthouse lantern glows warm three times a loop, glints drift on both halves of the pond, and each of the four flags ripples now and then. The flags' pale gold was nudged so the tool's night does not light it. 39 colors, 10 to 48 pixels changed per frame. The tiny windmill stays still: too small to turn cleanly.
    - Both lay Pro's pieces whole on the code lawn; neither needed the dark rim rule or the trim (which would clip the mini golf's flag tips).
- **The test, in full:** the playground, picked from playground, sculpture garden and mini golf.
- **Today's park lots:** flat 256 by 128 diamonds with no slab, filling the canvas, with small things on them (trees about 30 px tall, benches, a shed). They live in `src/buildings/lot-*.gif`, 40 frames each.
- **The design:** lawn with pale paths. In the middle, a patch of mint and coral rubber surface holds a small lavender dome tower with a curving pink slide, a gold swing set, a round sandbox and a little carousel with glowing cyan orbs. Two benches, and small trees and shrubs at the corners. The prompt ends with "Everything small and low, seen from above. Isometric pixel art, 2:1 isometric view, flat ground tile, light from the top left, 1 px dark outline."
- **Pixflux** (1 generation): 256 by 128, isometric on, the city colors forced, dark outline. Cute and bold, but at the bigger scale again: the slide is huge, the paths are yellow, and the lot covers only 77% of the plot diamond. In the city it floats on a smaller lot.
- **Pro with today's park lot as reference** (20 generations, about 1 minute):
  - The canvas is 256 by 128, and the reference is the first frame of `lot-park.gif`.
  - It copied today's lawn, scale and finish: 31 colors, hard alpha, and every design piece present. It covers 97.9% of the diamond, with a 1 to 2 px ragged edge at the corners. The pixels outside the diamond are tree tops, as on today's lots.
  - The fix: fill the empty diamond pixels from their nearest neighbors (then `_extras/pixellab-tests/helpers/filllot.py`, now `art/kit/filllot.py`; free; 352 px here).
  - In the city it blends in with the other parks.
- Files: `test6-compare.png` (today's park lot, Pixflux and Pro), `test6-city-2x-close.png` (both playgrounds on the city hall's plot at 2x), `test6-city-pro-1x/2x`, `test6-city-pixflux-1x/2x`, and `_extras/pixellab-tests/test6/`.

## Decisions

### Decided: PixelLab month

- **PixelLab month (decided 5 October 2026 over two wizard rounds, PixelLab Month 1 and 2; updated by the tests on 6 October):**
  - **Where:** Claude Code generates through PixelLab's MCP, plus `art/pixellab.py` in the art pipeline for what the MCP cannot do, such as sending a local image.
  - **Plots:** PixelLab draws a building and its lot together; the pipeline redraws the lot whenever it misses the plot standard (section 4, the lot fix).
  - **Motion:** PixMiniMax was tested against code animation on the city hall, which Abdurrahman calls Nullovation hall. Code animation won (section 4, building motion).
  - **Priorities:** high for leader portraits and street props. Low for project buildings, new generics, building variants, vehicles, animals, lot props and park kinds. Not this month: micro building icons and UI art. Citizens, planned at medium, were cancelled (below).
  - **New buildings:** bus depot, drone port, apartment block, cafe, library. Made, then held out of the app until Abdurrahman says; he will use them as custom buildings. The drone port is finished from its test 5 still, waiting for approval (section 4, Building still); the other four wait for their designs.
  - **Street props:** bus stop, vending machine, holo billboard (icons, no words), bin. The sprite layer draws them where city life needs them, such as stops where the buses halt; the placement design is the street props decision below.
  - **Citizens:** planned as courier, scientist, engineer, robot citizen, dawn jogger, dusk lamplighter bot, and a street food vendor whose noodle hover-cart parks where crowds gather, with moves matching what people already do (walk, talk in groups, sit on benches). Cancelled after test 4: people stay code-drawn (below).
  - **Park kinds to add:** playground, sculpture garden, mini golf.
  - **Tool work this month:** a sprite layer for people, traffic and street props (people stay code-drawn at their size); the leader card; more park kinds. Later: a variant swap.
  - **Kept, not this month:**
    - pigeons and night fireflies (low priority);
    - The Nullovation Times, the weekly recap as a newspaper front page, which waits on UI art;
    - interiors for the project view;
    - city hall's dome showing the real city;
    - a Saturday parade of last week's busiest buildings, to be reworked;
    - a shy pond creature;
    - for leaders: living portraits, an expression per moment, the map figure, and a coffee break at the plaza.
  - **Dropped:**
    - building variants (brand new, holiday lights, rooftop garden, weather, mural bot);
    - a clinic, an observatory and a walking house;
    - delivery lockers and charging posts;
    - an alien visitor;
    - a skate bowl and a holo cinema;
    - a monorail, rooftop life, window cleaners and a planting moment;
    - a sky whale, UFO tick-off, sky islands and milestone critters;
    - a mayor portrait from a photo;
    - tool work for weather, prop placement and micro icons in the lists.

## Open items

- The month's list: all six PixelLab tests are done, so the bulk work can start.
