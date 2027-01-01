# Nullovation City

A personal project tracker drawn as an isometric pixel-art city. Every project is one building: click it for a quick status bubble, or step inside for everything else. It is one self-contained HTML file that runs offline in the browser.

Open it online at https://abdurrahmankh.github.io/nullovation-city/, where Settings, Saving installs it as an app that opens offline, or build it and open `index.html`. Your city stays in the browser you use it in. Export saves a backup file, Import restores one, and the data file keeps a copy on disk.

## Versions

Tool: 0.1.67. It's shown in small text under the side bar logo, and set in `src/VERSION`. Changes are in `CHANGELOG.md`.

## Build and test

1. `pip install -r requirements.txt`. The build needs only Python; the tests drive Google Chrome through Playwright.
2. `python build.py` writes the page, `index.html`, at the root, and the app's service worker, `sw.js`, beside it. The repo keeps both with the source, so it always holds the current page. `python build.py <path>` writes them somewhere else.
3. `python tests/run_tests.py` builds, runs every test pass, and prints one line per pass. `python tests/run_tests.py 9 16` runs only those two. Logs go to `tests/data/logs/`, screenshots to `tests/shots/`.

GitHub Pages serves `index.html` straight from the branch: in Settings, Pages, pick Deploy from a branch, `main`, `/ (root)`. `.nojekyll` makes Pages serve the files as they are.

## What is where

- `index.html`: the page, built from `src/` by `build.py`.
- `sw.js`: the installed app's service worker, built from `src/app/sw.js`. It sits beside the page, since a worker only looks after the pages in its own folder.
- `src/`: everything the page is built from.
  - `VERSION`, `body.html`, `style.css`, and the modules in `js/`, joined in name order.
  - `buildings/`: the shipped buildings and park lots, with `meta.json` and `lots.json`.
  - `portraits/`: the characters' portraits, Gus's and Proxima's, 256 px PNGs.
  - `air/`: Claude's airship, a strip of nine frames, written by `art/props/airship.py --install`.
  - `fonts/`: Pixelify Sans and Readex Pro, with their licenses.
  - `setup/`: the folder links setup for Windows, which the page hands out.
  - `app/`: the installed app's manifest, icons and the source of its service worker.
- `build.py`: joins `src/` into one HTML file. It also makes four modules in memory: `25-generics.js` from `src/buildings`, `26-extra.js` from `src/VERSION` and `src/setup`, `27-portraits.js` from `src/portraits`, and `28-air.js` from `src/air`.
- `art/`: how the buildings are drawn. Nothing here ships until it is installed into `src/buildings`.
  - `kit/`: the 256 px kit.
  - `buildings/`: one script per building. Each renders into `art/out/`.
  - `lots/`: the park lots: the four drawn in code with the older kit they use, and one script each for the three made with PixelLab.
  - `props/`: the street props, finished from their PixelLab stills; the tool ships the cropped copies in `src/buildings`.
  - `canon/`: the original 128 px designs. `render.py` draws them into `canon/out/` to compare.
  - `sources/`: stills made elsewhere that a script starts from.
  - `app/icons.py`: draws the app's icon from the city hall's dome; `--install` writes it into `src/app/`.
  - `slim_gifs.py`: shrinks the shipped GIFs, keeping each only if it decodes pixel-identical.
  - `projects/`: art for the projects in the city. It stays on this machine; git leaves it out.
- `tests/`: the test passes, `testkit.py` for their shared setup, and `run_tests.py`.
- `tools/pack.py`: the source archive that carries the work to a claude.ai chat and back.
- `tools/pack_skill.py`: the city's skill as the file claude.ai takes, checked against its limits first.
- `.claude-plugin/marketplace.json`: what lets claude.ai take the skill from this repository by itself (`docs/knowledge/skills.md`).
- `docs/nullovation-city-knowledge.md`: the rules that hold everywhere and the list of topics.
- `docs/knowledge/`: everything about the tool, a file for each topic: how it works, its code, its tests, decisions and open items.
- `.claude/rules/`: which topic each piece of code belongs to, shown to Claude Code when it opens that code.
- `tools/knowledge.py`: lists the topics and checks that they hold together.
- `CLAUDE.md`: the working rules for Claude Code. It imports the short knowledge file.
- `.claude/skills/`: the `nullovation-city` skill (tasks, plans, updates and building designs), where Claude Code loads it.

## Art

1. Draw with a script in `art/buildings/`; it renders into `art/out/`.
2. Compare, then install: copy the GIF and PNG into `src/buildings/` and the GIF into `art/unslimmed/`, and update `src/buildings/meta.json`.
3. `python art/slim_gifs.py` shrinks the GIFs. It needs Node on the PATH, and uses gifsicle too when it is there.

## Between a chat and Claude Code

- `python tools/pack.py` writes the source archive one folder up, beside this folder, to attach to a chat.
- `python tools/pack.py --apply <zip>` brings this folder up to an archive a chat delivered. Add `--dry-run` to see the changes first. It refuses an older archive unless `--force` is added.

## Credits

The fonts are Pixelify Sans and Readex Pro, from Fontsource 5.3.0, under the SIL Open Font License; the license texts are in `src/fonts/`.
