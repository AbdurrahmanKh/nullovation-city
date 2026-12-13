"""More detail passes for the generics, beside detail.py (which stays as it is): the textured plot on the old kit.plot
footprint (its outline outside the slab), a sphere, a richer tree, a lamp post, a bench with volume, a tiny worker,
and the checks the redraws are held to (changed pixels per frame, colors per frame, colors that would glow at night)."""
import math
import numpy as np
import kit
from kit import Layer, ID, NAME, W
from detail import rich_lot, hn, box, cylinder, shrub


# ---------------- the plot ----------------
def _grow(m):
    n = m.copy()
    n[1:, :] |= m[:-1, :]; n[:-1, :] |= m[1:, :]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    return n


def _shrink(m):
    n = m.copy()
    n[1:, :] &= m[:-1, :]; n[:-1, :] &= m[1:, :]; n[:, 1:] &= m[:, :-1]; n[:, :-1] &= m[:, 1:]
    return n


def rich_lot_out(cv, **kw):
    """detail.rich_lot on the footprint kit.plot covers: a 4 px slab with the outline drawn outside it, one pixel
    round the diamond and the slab (the data tower's and the worksite's plot). rich_lot draws its outline inside a
    5 px slab; here the slab is 4 px, the inner ring takes its inward neighbour's color, and the outline goes outside."""
    g, S = rich_lot(cv, slab=4, **kw)
    m = g.c > 0
    ring = m & ~_shrink(m)
    inner = m & ~ring
    src = g.c.copy()
    ys, xs = np.nonzero(ring)
    for y, x in zip(ys, xs):
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < cv.h and 0 <= xx < W and inner[yy, xx]:
                g.c[y, x] = src[yy, xx]
                break
    g.c[_grow(m) & ~m] = ID['ink']
    target = kit.plot(cv).c > 0                   # kit.plot's own pixels, its stray rim pixels on the edge included
    g.c[target & ~(g.c > 0)] = ID['ink']
    g.c[~target] = 0
    return g, S


def footprint_check(name, mask_new, shipped_path):
    """Compare the plot's pixels with the shipped GIF's, in the rows the plot alone fills (below the building)."""
    from PIL import Image
    a = np.array(Image.open(shipped_path).convert('RGBA'))[..., 3] > 0
    h = a.shape[0]
    b = mask_new[-h:]
    rows = slice(h - 66, h)                       # the slab and the plot's front half
    diff = int((a[rows] != b[rows]).sum())
    return diff


# ---------------- shapes ----------------
def sphere(L, cx, cy, r, fn, ry=None):
    """A ball centred at (cx, cy): fn(nx, ny, nz, x, y) colors each pixel from its normal (ny down, nz to the viewer)."""
    ry = ry or r
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1:
                c = fn(dx, dy, math.sqrt(1 - d), x, y)
                if c:
                    L.px(x, y, c)


def sun_light(nx, ny, nz):
    """0 for a surface turned to the city's light (top left, toward the viewer), 1 for one turned away."""
    lx, ly, lz = -0.55, -0.6, 0.58
    d = (nx * lx + ny * ly + nz * lz) / math.sqrt(lx * lx + ly * ly + lz * lz)
    return max(0.0, min(1.0, (1 - d) / 1.6))


def tree2(L, x, y, r=10, seed=0, trunk=7):
    """A round tree in the redrawn style: a two-tone trunk, a canopy of three leaf clumps in five greens."""
    x, y = round(x), round(y)
    for dy in range(0, trunk):
        L.px(x, y - dy, 'wood'); L.px(x + 1, y - dy, 'woodDk')
    L.px(x - 1, y, 'woodDk'); L.px(x + 2, y, 'woodDk')
    base = y - trunk + 3
    shrub(L, x + 0.5 + r * 0.35, base, int(r * 0.8), r * 0.62, seed=seed + 1)
    shrub(L, x + 0.5 - r * 0.3, base - 1, int(r * 0.85), r * 0.66, seed=seed + 2)
    shrub(L, x + 0.5, base - r * 0.75, int(r * 0.82), r * 0.7, seed=seed + 3)
    rnd = np.random.RandomState(seed)
    for _ in range(int(r * 0.6)):                  # a few lit leaves on the top left
        dx, dy = rnd.randint(-r + 2, 2), rnd.randint(-int(r * 1.6), -int(r * 0.6))
        if L.get(x + dx, base + dy) in ('bush1', 'bush2'):
            L.px(x + dx, base + dy, 'bush0')


def lamp2(L, x, y, h=30, on=True):
    """A lamp post with a round foot, a two-tone pole, an arm and a warm lamp that keeps shining at night."""
    x, y = round(x), round(y)
    cylinder(L, x + 0.5, y, 2.5, 3, lambda th, z, xx, yy: 'l3' if th > 1.6 else 'l5', 'l2')
    for z in range(3, h):
        L.px(x, y - z, 'l4'); L.px(x + 1, y - z, 'l6')
    for dx in range(-3, 3):
        L.px(x + dx, y - h, 'l3' if dx < 0 else 'l5')
    L.px(x - 3, y - h + 1, 'l6')
    for (dx, dy, c) in ((-4, 2, 'litC'), (-3, 2, 'butter'), (-2, 2, 'butter'), (-4, 3, 'butter'), (-3, 3, 'gold'), (-2, 3, 'gold')):
        L.px(x + dx, y - h + dy, c if on else 'l3')


def bench2(L, cv, a, b, along_a=True, n=0.36):
    """A park bench with volume: a slatted wooden seat and back, dark legs, lit on the left."""
    if along_a:
        for aa in (a + 0.03, a + n - 0.06):
            box(L, cv, aa, b, aa + 0.03, b + 0.1, 0, 4, 'l6', 'l8', None)
        box(L, cv, a, b, a + n, b + 0.11, 4, 5, 'wood', 'woodDk',
            lambda a_, b_, x, y: 'dirtHi' if int((b_ - b) / 0.037) % 2 == 0 else 'wood')
        box(L, cv, a, b - 0.01, a + n, b + 0.02, 5, 11,
            lambda a_, z, x, y: 'dirtHi' if int(z) % 3 == 1 else ('woodDk' if int(z) % 3 == 0 else 'wood'), 'woodDk', 'dirtHi')
    else:
        for bb in (b + 0.03, b + n - 0.06):
            box(L, cv, a, bb, a + 0.1, bb + 0.03, 0, 4, 'l6', 'l8', None)
        box(L, cv, a, b, a + 0.11, b + n, 4, 5, 'wood', 'woodDk',
            lambda a_, b_, x, y: 'dirtHi' if int((a_ - a) / 0.037) % 2 == 0 else 'wood')
        box(L, cv, a - 0.01, b, a + 0.02, b + n, 5, 11, 'wood',
            lambda b_, z, x, y: 'wood' if int(z) % 3 == 1 else ('woodDk' if int(z) % 3 == 0 else 'p6'), 'dirtHi')


def worker(L, x, y, suit='coral', suitDk='coralDk', hat='butter', arm=0):
    """A tiny worker 3 px wide standing at (x, y) (feet): a hard hat, a face, a suit; arm reaches -1, 0 or 1."""
    x, y = round(x), round(y)
    L.px(x, y - 1, 'board'); L.px(x + 2, y - 1, 'board')
    for dy in range(2, 5):
        L.px(x, y - dy, suit); L.px(x + 1, y - dy, suit); L.px(x + 2, y - dy, suitDk)
    L.px(x, y - 5, 'peach'); L.px(x + 1, y - 5, 'peach'); L.px(x + 2, y - 5, 'coral')
    L.px(x - 1, y - 6, hat); L.px(x, y - 6, hat); L.px(x + 1, y - 6, hat); L.px(x + 2, y - 6, 'gold')
    if arm:
        L.px(x + (3 if arm > 0 else -1), y - 4 - (1 if abs(arm) > 1 else 0), suit)


# ---------------- checks ----------------
def light_rule(rgb):
    r, g, b = rgb
    return (r > 220 and g > 190 and b < 205) or (r > 220 and g < 110 and b > 120) or (g > 200 and b > 220 and r < 120)


def report(name, frames):
    """Changed pixels per frame (any channel by more than 40, averaged over the loop), colors per frame, and every
    color drawn that the city keeps shining at night."""
    st = np.stack(frames)
    n = len(frames)
    rgb = np.zeros(st.shape + (3,), dtype=np.int32)
    for v in np.unique(st):
        if v:
            rgb[st == v] = kit.RGB[NAME[int(v)]]
    alpha = st > 0
    tot = 0
    for i in range(n):
        j = (i + 1) % n
        d = (np.abs(rgb[i] - rgb[j]) > 40).any(axis=-1) | (alpha[i] != alpha[j])
        tot += int(d.sum())
    cols = max(len(np.unique(fr[fr > 0])) for fr in st)
    lights = sorted({NAME[int(v)] for v in np.unique(st) if v and light_rule(kit.RGB[NAME[int(v)]])})
    return {'name': name, 'changed_per_frame': round(tot / n), 'max_colors': cols, 'lights': lights}
