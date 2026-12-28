"""The coffee place, The Bend, animated in place from its PixelLab still (Pro at 256, the city hall as the style image,
seed 2108; picked in Coffee Place Art, Round 1, 28 December 2026). PixelLab drew its lot on the city's plot exactly.
art/sources/coffee-place.png is that still with only its lights set for the city's night: the neon cup and its steam, the
lamps, the warm wall and the roof's yellow rim pass the tool's light rule, and the cream walls do not.

A 12-second loop. The light in the cup's three neon curls of steam goes out from the foot up and climbs back, one curl
after another, so the steam rises; the cup's neon stutters once and its handle once; behind the glass a barista makes a
coffee by the machine, carries it along the bar, sets it down, wipes the bar while it steams, and takes the cup back;
and once a loop a sheen crosses the big window on the right.
Nothing moves over the sky, so the silhouette never changes and the first frame is whole.
Writes art/out/coffee-place.gif and .png, checked frame by frame against the tool's own GIF decoder (through node)."""
import json, pathlib, subprocess, tempfile
from collections import deque
import numpy as np
from PIL import Image

NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
SRC = NC / 'art' / 'sources' / 'coffee-place.png'
OUT = NC / 'art' / 'out'
DECODER = (NC / 'src' / 'js' / '35-gif.js').as_posix()
N, DELAY = 80, 150
base = np.array(Image.open(SRC).convert('RGBA')).astype(float)
H, W = base.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
op = base[..., 3] > 0
R, G, B = base[..., 0], base[..., 1], base[..., 2]


def is_light(r, g, b):
    """The colors the tool keeps lit at night (isLightColor in src/js/30-pixel.js)."""
    return (r > 220 and g > 190 and b < 205) or (r > 220 and g < 110 and b > 120) or (g > 200 and b > 220 and r < 120)


def toward(px, target, t):
    return px * (1 - t) + np.array(target, float) * t


# ---- the neon: the tubes' own five colors ----
TUBE = np.zeros((H, W), bool)
for c in ((238, 76, 147), (255, 109, 186), (255, 199, 204), (255, 216, 204)):
    TUBE |= (base[..., :3] == c).all(-1)
TUBE &= (xx >= 105) & (xx <= 157) & (yy <= 52)
CUP = TUBE & (yy >= 20)
HANDLE = CUP & (xx >= 145)


def curl(x0, x1):
    """A curl's pixels, each with how far along the tube it is from the foot, 0 to 1."""
    mask = TUBE & (yy < 20) & (xx >= x0) & (xx <= x1)
    foot = yy[mask].max()
    far = {(y, x): 0 for y, x in zip(*np.nonzero(mask & (yy == foot)))}
    q = deque(far)
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            p = (y + dy, x + dx)
            if 0 <= p[0] < H and mask[p] and p not in far:
                far[p] = far[y, x] + 1; q.append(p)
    top = max(far.values())
    along = np.full((H, W), -1.0)
    for p, d in far.items():
        along[p] = d / top
    return along


CURLS = [curl(113, 121), curl(123, 131), curl(132, 140)]
OFF_AT = [(6, 46), (12, 53), (19, 60)]                    # when each curl starts to go out, twice a loop
CLIMB, GAP = 8, 9                                          # frames the dark takes to climb, and how far behind the light is


def unlit(px):
    """A tube with no light in it: a dull plum of its own shade, which the night darkens."""
    return px * 0.42 + np.array((52, 24, 52), float)


CUP_DIM = {33: 0.45, 34: 0.1, 35: 0.35}                  # the whole cup stutters, softly
HANDLE_DIM = {70: 0.6, 72: 0.7, 73: 0.35}                 # and later its handle alone

# ---- the room behind the glass: what a figure at the bar is drawn on, between the window's bars and over the counter ----
PANES = ((92, 101), (105, 115), (119, 126))
bar_top = lambda x: 96 - (np.asarray(x) - 92) // 2        # the counter's back edge, 2 across for 1 up
ROOM = np.zeros((H, W), bool)
for x0, x1 in PANES:
    ROOM |= (xx >= x0) & (xx <= x1)
ROOM &= op & (yy >= 70) & (yy < bar_top(xx)) & (base[..., :3].sum(-1) > 90)
ON_BAR = np.zeros((H, W), bool)
for x0, x1 in PANES:
    ON_BAR |= (xx >= x0) & (xx <= x1)
ON_BAR &= op & (yy >= 72) & (yy < 98)

INK = {'h': (78, 48, 74), 's': (240, 184, 150), 'e': (60, 36, 56), 'c': (222, 214, 232), 'a': (226, 106, 92),
       'b': (186, 78, 82), 'o': (82, 50, 62)}
HEAD = ["..hhhh..",
        ".hhhhhh.",
        ".hhsss..",
        ".hhses..",
        "..hsss.."]
BODY = {                                                   # facing right; mirrored to face left
    'carry': [".ccaac..", ".ccaacc.", ".cccccss", ".ccaaa..", ".cbaaa.."],
    'work0': [".ccaacc.", ".ccaaccs", ".ccaaa.s", ".cbaaa..", ".cbaaa.."],
    'work1': [".ccaac..", ".ccaacc.", ".ccaaacs", ".cbaaa.s", ".cbaaa.."],
    'rest': [".ccaac..", ".ccaac..", ".ccaacc.", ".cbaacc.", ".cbaaas."],
}


def figure(pose, left):
    rows = HEAD + BODY[pose]
    return [r[::-1] for r in rows] if left else rows


# the barista, frame by frame: (middle, pose, faces left, a pixel up, carries the cup)
X_MACHINE, X_BAR, CUP_AT = 122, 97, 93
STORY = []
for k in range(N):
    if k < 18:
        STORY.append((X_MACHINE, 'work1' if (k // 3) % 2 else 'work0', False, 0, False))
    elif k < 34:
        STORY.append((round(X_MACHINE + (X_BAR - X_MACHINE) * (k - 17) / 16), 'carry', True, k % 4 // 2, True))
    elif k < 37:
        STORY.append((X_BAR, 'work1', True, 0, False))
    elif k < 52:
        STORY.append((X_BAR + (0, 1, 2, 1)[(k - 37) // 2 % 4], 'work1' if (k // 2) % 2 else 'work0', False, 0, False))
    elif k < 54:
        STORY.append((X_BAR, 'work1', True, 0, False))
    elif k < 70:
        STORY.append((round(X_BAR + (X_MACHINE - X_BAR) * (k - 53) / 16), 'carry', False, k % 4 // 2, True))
    else:
        STORY.append((X_MACHINE, 'rest' if k < 73 else 'work0' if (k // 3) % 2 else 'work1', False, 0, False))
CUP_ON_BAR = range(34, 54)
WISPS = [(range(4, 18), 125), (range(37, 53), CUP_AT + 1)]  # a fresh coffee's steam: when, and over which column


def dot(fr, y, x, c, where, t=1.0):
    if 0 <= y < H and 0 <= x < W and where[y, x]:
        fr[y, x, :3] = toward(fr[y, x, :3], c, t)


def mug(fr, x, y):
    """A small white mug, 4 by 3, its left foot at (x, y)."""
    for dy, row in enumerate(("wwwo", "wwow", "wwwo")):
        for dx, ch in enumerate(row):
            if ch == 'w':
                dot(fr, y - 2 + dy, x + dx, (240, 232, 248), ON_BAR)


def barista(fr, k):
    x, pose, left, up, cup = STORY[k]
    rows = figure(pose, left)
    x0, foot = x - 4, int(bar_top(x)) - up                 # the counter hides what is under its edge
    y0 = foot - len(rows)
    body = {(y0 + j, x0 + i): ch for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.'}
    for j in range(2):                                     # carried on down behind the counter, where it slopes away
        body.update({(foot + j, x0 + i): ch for i, ch in enumerate(rows[-1]) if ch != '.'})
    for (y, xq) in list(body):
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            body.setdefault((y + dy, xq + dx), 'o')
    for (y, xq), ch in body.items():
        dot(fr, y, xq, toward(np.array(INK[ch], float), (91, 158, 148), 0.1), ROOM)   # a little of the glass's own teal
    if cup:
        mug(fr, x - 8 if left else x + 4, y0 + 7)


# ---- a sheen across the big window on the right, once a loop, slanted as the door's own ----
BARS = ((138, 139), (151, 153), (164, 166), (175, 177), (186, 189))
SHEEN_ON = op & (xx >= 140) & (xx <= 187) & (yy >= 62) & (yy <= 108) & (G > R + 30) & (B > R + 25) & (R < 120)
for x0, x1 in BARS:
    SHEEN_ON &= ~((xx >= x0) & (xx <= x1))
SHEEN_FROM, SHEEN_LEN = 38, 26

frames = []
for k in range(N):
    fr = base.copy()
    for along, starts in zip(CURLS, OFF_AT):
        dark = np.zeros((H, W), bool)
        for s in starts:
            gone, back = (k - s + 1) / CLIMB, (k - s + 1 - GAP) / CLIMB
            dark |= (along >= 0) & (along < gone) & (along >= back)
        fr[dark, :3] = unlit(fr[dark, :3])
    for mask, dim in ((CUP, CUP_DIM), (HANDLE, HANDLE_DIM)):
        if k in dim:
            fr[mask, :3] = base[mask, :3] * (1 - dim[k]) + unlit(base[mask, :3]) * dim[k]
    barista(fr, k)
    if k in CUP_ON_BAR:
        mug(fr, CUP_AT, int(bar_top(CUP_AT)) + 1)
    for when, x in WISPS:
        if k in when:
            y = int(bar_top(x)) - 2
            for j in range(3):                             # three wisps, a pixel up each frame, thinning as they go
                t = (k - when.start + j * 3) % 9
                if k - when.start >= t:
                    dot(fr, y - t, x + (0, 0, 1, 1, 0, 0, -1, -1, 0)[t], (232, 236, 246), ON_BAR, 0.85 - 0.08 * t)
    if SHEEN_FROM <= k < SHEEN_FROM + SHEEN_LEN:
        at = 26 + (k - SHEEN_FROM) * 4                # along x - y, off the glass at both ends
        d = (xx - yy) - at
        fr[SHEEN_ON & (d >= 0) & (d < 6), :3] = toward(fr[SHEEN_ON & (d >= 0) & (d < 6), :3], (150, 222, 210), 0.55)
        thin = SHEEN_ON & (d >= 8) & (d < 10)
        fr[thin, :3] = toward(fr[thin, :3], (150, 222, 210), 0.4)
    frames.append(np.clip(np.round(fr), 0, 255).astype(np.uint8))

# what moves is never a lamp by accident: a changed pixel the tool would light at night was a light in the still
for k, f in enumerate(frames):
    moved = (f != base).any(-1)
    for y, x in zip(*np.nonzero(moved)):
        assert not is_light(*map(int, f[y, x, :3])) or is_light(*base[y, x, :3]), (k, x, y, f[y, x])

# ---- one palette for every frame, see-through at 0; each frame keeps only what changed ----
for f in frames:
    f[f[..., 3] == 0] = 0
cols = sorted({tuple(p) for f in frames for p in np.unique(f[f[..., 3] > 0][:, :3], axis=0).tolist()})
assert len(cols) <= 255, len(cols)
key = lambda f: (f[..., 0].astype(int) << 16) | (f[..., 1].astype(int) << 8) | f[..., 2]
codes = np.array([(r << 16) | (g << 8) | b for r, g, b in cols])        # sorted, as cols is
pal = [0, 0, 0] + [v for c in cols for v in c]
pal += [0] * (768 - len(pal))
ims, shown, durs, prev = [], [], [], None
for f in frames:
    if shown and np.array_equal(f, shown[-1]):              # a frame like the one before only lasts longer
        durs[-1] += DELAY
        continue
    shown.append(f); durs.append(DELAY)
    full = np.where(f[..., 3] > 0, np.searchsorted(codes, key(f)) + 1, 0).astype(np.uint8)
    a = full.copy()
    if prev is not None:
        a[a == prev] = 0
    prev = full
    im = Image.fromarray(a, 'P'); im.putpalette(pal); ims.append(im)
OUT.mkdir(exist_ok=True)
gif = OUT / 'coffee-place.gif'
ims[0].save(gif, save_all=True, append_images=ims[1:], duration=durs, loop=0, transparency=0, disposal=1, optimize=False)
Image.fromarray(frames[0], 'RGBA').save(OUT / 'coffee-place.png')

with tempfile.TemporaryDirectory() as tmp:
    dec = pathlib.Path(tmp) / 'frames.bin'
    js = f"""const fs = require('fs'); const {{ decodeGif }} = require({json.dumps(DECODER)});
const g = decodeGif(new Uint8Array(fs.readFileSync({json.dumps(str(gif))})));
fs.writeFileSync({json.dumps(str(dec))}, Buffer.concat(g.frames.map(f => Buffer.from(f.rgba.buffer)))); console.log(g.frames.length);"""
    n = int(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout.strip())
    got = np.frombuffer(dec.read_bytes(), np.uint8).reshape(n, H, W, 4)
seen = lambda a: np.where(a[..., 3:4] > 0, a, 0)
exact = n == len(shown) and not np.any(seen(got) != seen(np.stack(shown)))
strong = lambda a, b: int((np.abs(a.astype(int) - b.astype(int)).sum(-1) > 60).sum())
step = [strong(frames[k], frames[k - 1]) for k in range(N)]             # step[0] is the seam, last frame to first
print(f'coffee place: {W} x {H}, {len(shown)} frames over {sum(durs) / 1000:g} seconds, {len(cols)} colors, {gif.stat().st_size // 1024} KB, '
      f'{"decodes exactly" if exact else "DOES NOT decode exactly"} in the tool')
print(f'strongly changed px: {np.mean([strong(f, frames[0]) for f in frames]):.0f} a frame against the first, '
      f'{np.median(step):.0f} a step, {step[0]} at the seam, {max(step)} at most')
assert exact, 'the GIF does not decode exactly in the tool'
