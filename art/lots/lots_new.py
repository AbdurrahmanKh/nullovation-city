"""The four code-drawn park lots, redrawn to sit beside the PixelLab three (playground, sculpture garden, mini golf):
the same designs as lots.py (garden, park, plaza, pond), with a textured lawn, clustered shrubs, shaded trees, edged
paths and paving, objects with depth and short shadows to the lower right, lights that keep shining at night, and
motion that shows at the map's half size. 40 frames at 200 ms, as today.
usage: python lots_new.py [OUT_DIR] [name ...], into art/out by default, as lot-<name>-new.gif, installed in src/buildings"""
import math, sys, pathlib
import numpy as np
import lots_kit as K
from lots_new_kit import (Layer, Shadow, LP, ab, LT, PAD, HH, W, ID, NAME, RGB, DIAMOND, BAYER, Noise, ramp, curb,
                          lawn, tufts, dots, apply_shadow, compose, lumps, bush, bush_shadow, tree, blossom_dots, box,
                          box_shadow, bench, lamp, rock, lumps_stone, bin_, flower_clump, butterfly, drift, sphere_t,
                          outline_of)

N, DELAY = 40, 200


def finish(fr):
    """The 160-row working canvas to lots_kit's 520-row one, bottom aligned, so lots_kit.save crops it as today."""
    assert not (fr[:PAD] > 0).any(), 'something rises past the top of the lot image'
    out = np.zeros((K.H, W), dtype=np.int16)
    out[K.H - 128:] = fr[PAD:]
    return out


def smooth_path(pts, n=200):
    """A Catmull-Rom curve through pts (plot coordinates)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = map(np.array, (P[i - 1], P[i], P[i + 1], P[i + 2]))
        for t in np.linspace(0, 1, n // (len(P) - 3), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(pts[-1]))
    return np.array(out)


def plot_grid():
    yy, xx = np.mgrid[0:HH, 0:W]
    u, v = (xx + 0.5 - 128) / 32, (yy + 0.5 - LT) / 16
    return (v + u) / 2, (v - u) / 2


A, B = plot_grid()


# =====================================================================================================
# 1. park: a curving path, trees, a bench, a lamp post
# =====================================================================================================
def park_scene():
    rnd = np.random.RandomState(21)
    g = Layer()
    lawn(g, 21)
    # the curving path, from the back left edge to the front right edge
    cl = smooth_path([(-0.2, 2.62), (0.6, 2.5), (1.35, 2.25), (2.2, 1.85), (3.1, 1.62), (4.2, 1.58)], 400)
    d = np.full(A.shape, 9.0)
    for (pa, pb) in cl[::2]:
        d = np.minimum(d, np.hypot((A - pa) * 1.0, (B - pb) * 1.0))
    wpath = 0.25
    path = (d < wpath) & DIAMOND
    # path: gravel with an edge, a lip shadow on its far side and a lit near edge
    edge = path & outline_of(~path & DIAMOND)
    for y, x in zip(*np.nonzero(path)):
        g.c[y, x] = ID['pa1']
    noise = Noise(5, 2.5, 1.5)
    for y, x in zip(*np.nonzero(path)):
        v = noise(x, y) + BAYER[y % 4][x % 4] * 0.3
        if v > 0.78:
            g.c[y, x] = ID['pa0']
        elif v < 0.2:
            g.c[y, x] = ID['pa2']
    for y, x in zip(*np.nonzero(edge)):
        g.c[y, x] = ID['pa3']
    far = path & ~edge & np.roll(edge, 1, 0)                    # just below the far edge: the grass lip's shadow
    g.c[far] = ID['paS']
    near = path & ~edge & np.roll(edge, -1, 0)                  # just above the near edge: light
    g.c[near & ~far] = ID['pa0']
    for _ in range(26):                                         # pebbles
        k = rnd.randint(len(cl))
        pa, pb = cl[k]
        x, y = LP(pa + rnd.uniform(-0.15, 0.15), pb + rnd.uniform(-0.15, 0.15))
        if path[int(y), int(x)] and path[int(y), int(x) + 1] and not edge[int(y), int(x)]:
            g.px(x, y, 'pa3'); g.px(x + 1, y, 'pa2'); g.px(x, y - 1, 'pa0')
    lawn_ok = lambda x, y: not path[y, x] and not path[min(HH - 1, y + 1), x] and not path[max(0, y - 2), x]
    tufts(g, rnd, 70, lawn_ok)
    dots(g, rnd, 16, lawn_ok, [('fwh', 'fwh'), ('fpkL', 'fpk'), ('fyeL', 'fye'), ('flaL', 'fla')])
    edge_tufts = lambda x, y: (not path[y, x]) and path[min(HH - 1, y + 2), x]
    tufts(g, rnd, 18, edge_tufts, kinds=(0, 3))
    blanket(g, 1.4, 2.92, 1.86, 3.34)
    curb(g)

    S = Shadow()
    sprites = []
    trees = []
    for (a, b, r, kind, sd) in ((0.9, 1.1, 12, 'green', 3), (2.9, 0.8, 13, 'green', 4), (1.2, 3.3, 11, 'mint', 5), (3.3, 2.9, 12, 'green', 6)):
        x, y = LP(a, b)
        trunk, can = Layer(a + b), Layer(a + b)
        parts, m = tree(can, S, x, y, r, kind, sd)
        # split: trunk pixels stay put, the canopy can sway
        x, y = round(x), round(y)
        for zz in range(0, 12):
            for dx, c in ((-1, 'barkL'), (0, 'bark'), (1, 'barkD')):
                trunk.px(x + dx, y - zz, c)
        trunk.px(x - 2, y, 'barkL'); trunk.px(x + 2, y, 'barkD')
        trunk.outlined()
        cm = np.zeros_like(can.c)
        cm[m | outline_of(m)] = can.c[m | outline_of(m)]
        can.c = cm
        trees.append((trunk, can, a + b))
    # shrub clusters
    shrubs = []
    for (a, b, r, kind, sd, fl) in ((0.35, 0.55, 8, 'green', 11, None), (0.62, 0.35, 6, 'dark', 12, None),
                                    (3.62, 0.38, 7, 'mint', 13, None), (3.75, 0.75, 5, 'green', 14, None),
                                    (2.2, 3.68, 8, 'green', 15, [('fpk', 'fpkL'), ('fpkL', 'fwh')]), (2.55, 3.75, 6, 'dark', 16, None),
                                    (3.72, 3.45, 7, 'green', 17, [('fla', 'flaL')]), (1.62, 1.45, 6, 'green', 18, [('fye', 'fyeL')]),
                                    (0.25, 3.0, 6, 'dark', 19, None), (1.7, 3.82, 6, 'mint', 20, None),
                                    (3.86, 2.25, 6, 'dark', 21, None), (0.16, 1.75, 5, 'green', 22, [('fco', 'fcoL')])):
        x, y = LP(a, b)
        L = Layer(a + b)
        bush(L, x, y, r, kind, sd, 3, fl)
        bush_shadow(S, x, y, r)
        shrubs.append(L)
    sprites += shrubs
    # the bench, just north of the path, facing it; a bin beside it
    L = Layer(2.1 + 1.45)
    bench(L, S, 2.0, 1.38, 'a', 'pink')
    sprites.append(L)
    L = Layer(2.66 + 1.46)
    x, y = LP(2.64, 1.44)
    bin_(L, S, x, y)
    sprites.append(L)
    L = Layer(1.78 + 3.1)                                       # a wicker basket on it
    x, y = LP(1.72, 3.1)
    L.sprite(round(x) - 3, round(y), ['.ooo..', 'o...o.', 'oWWWWo', 'oVWVWo', '.oVVo.'],
             {'o': 'ol', 'W': 'wd0', 'V': 'wd2'})
    S.ellipse(x + 3, y + 1, 4, 1.5)
    sprites.append(L)
    # the lamp post by the path
    L = Layer(1.15 + 1.95)
    x, y = LP(1.15, 1.95)
    lamp(L, S, x, y, 22)
    sprites.append(L)
    # flowers round the lamp's foot, and rocks
    for (a, b, cols) in ((1.0, 1.9, ('fpk', 'fpkL', 'fpkD')), (1.25, 1.85, ('fla', 'flaL', 'flaD')), (3.0, 3.35, ('fco', 'fcoL', 'fcoD')),
                         (0.62, 1.2, ('fye', 'fyeL', 'fyeD')), (3.1, 1.15, ('fpk', 'fpkL', 'fpkD'))):
        fl = Layer(a + b - 0.01)
        x, y = LP(a, b)
        flower_clump(fl, x, y, cols, rnd, 6, 4)
        sprites.append(fl)
    for (a, b, w, h, sd) in ((3.55, 1.25, 7, 5, 1), (3.7, 1.32, 4, 3, 2), (0.55, 2.1, 6, 4, 3)):
        L = Layer(a + b)
        x, y = LP(a, b)
        rock(L, S, x, y, w, h, sd)
        sprites.append(L)
    apply_shadow(g.c, S.m)
    return dict(g=g, sprites=sprites, trees=trees, path=path, cl=cl)


PARK = None

# timing: gusts that sway each tree a pixel, at their own uneven times
rnd_t = np.random.RandomState(7)


WIND = [(3, 5), (15, 4), (24, 6), (33, 3)]                 # gusts: (start frame, frames long), unevenly spaced


def gusts(x):
    """A tree at screen x leans a pixel while a gust passes; the wind crosses from the left, so trees further right
    lean a moment later."""
    s = np.zeros(N, int)
    delay = int(x // 50)
    for (start, ln) in WIND:
        for k in range(ln):
            s[(start + delay + k) % N] = 1
    return s


def mower_pos(f):
    """A little robot mower working a slow loop on the south lawn."""
    t = 2 * math.pi * f / N
    a = 2.25 + 0.28 * math.cos(t)
    b = 2.85 + 0.16 * math.sin(t)
    da, db = -math.sin(t) * 0.28, math.cos(t) * 0.16
    return a, b, da, db


MOWER = [
    '....q......',
    '....o......',
    '..ooooooo..',
    '.oAAAAAABo.',
    'oAAAAAABBCo',
    'oBBBBBBBCCo',
    'oDDDDDDDDDo',
    'oEoooooooEo',
    '.o.......o.',
]


def mower(L, S, a, b, da, db):
    """A small robot mower: a mint shell lit from the top left, a dark bumper, wheels, a pink-tipped aerial, and a
    cyan visor on the side it is heading."""
    x, y = LP(a, b)
    x, y = round(x), round(y)
    S.ellipse(x + 2, y + 1, 7, 2.4)
    L.sprite(x - 5, y + 1, MOWER, {'o': 'ol', 'A': 'rb0', 'B': 'rb1', 'C': 'rb2', 'D': 'rb3', 'E': 'm3', 'q': 'nP'})
    sx = 1 if (da - db) >= 0 else -1                            # screen direction it heads
    vx = x + (2 if sx > 0 else -3)
    L.px(vx, y - 4, 'nC2'); L.px(vx + 1, y - 4, 'nC')


def blanket(g, a0, b0, a1, b1):
    """A picnic blanket: pink and white checks, a darker hem, lying flat on the lawn."""
    n = 3
    for i in range(n):
        for j in range(n):
            s0, s1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            t0, t1 = b0 + (b1 - b0) * j / n, b0 + (b1 - b0) * (j + 1) / n
            g.poly([LP(s0, t0), LP(s1, t0), LP(s1, t1), LP(s0, t1)], 'fpk' if (i + j) % 2 else 'fwh')
    for k in range(65):
        t = k / 64
        for (p, q) in (((a0, b0 + (b1 - b0) * t)), ((a0 + (a1 - a0) * t, b0)),):
            x, y = LP(p, q); g.px(x, y, 'fpkL')
        for (p, q) in (((a1, b0 + (b1 - b0) * t)), ((a0 + (a1 - a0) * t, b1)),):
            x, y = LP(p, q); g.px(x, y, 'fpkD')


def leaf_fall(f, x0, y0, start, seed):
    """A leaf from a canopy: it drifts down, swaying, rests on the grass a moment, then is gone."""
    k = (f - start) % N
    r = np.random.RandomState(seed)
    if k < 18:
        x = x0 + 3 * math.sin(k * 0.55 + seed) + k * 0.35
        y = y0 + k * 1.25
        return round(x), round(y), k % 4 < 2
    if k < 24:
        return round(x0 + 3 * math.sin(17 * 0.55 + seed) + 17 * 0.35), round(y0 + 17 * 1.25), None
    return None


def park(f):
    global PARK
    if PARK is None:
        PARK = park_scene()
    s = PARK
    out_g = s['g'].c.copy()
    sprites = list(s['sprites'])
    S = Shadow()
    # mower
    a, b, da, db = mower_pos(f)
    L = Layer(a + b)
    mower(L, S, a, b, da, db)
    sprites.append(L)
    apply_shadow(out_g, S.m)
    # trees, with canopies that lean a pixel in the gusts
    for i, (trunk, can, dep) in enumerate(s['trees']):
        sh = GUST[i][f]
        c2 = Layer(dep)
        if sh:
            c2.c = np.where(DIAMOND, np.roll(can.c, sh, axis=1), can.c)
        else:
            c2.c = can.c
        tl = Layer(dep)
        tl.c = trunk.c.copy()
        m = c2.c > 0
        tl.c[m] = c2.c[m]
        sprites.append(tl)
    out = compose(out_g, sprites)
    air = Layer()
    # a bird hopping along the path
    bx, by = bird_pos(f)
    bird(air, bx, by, f)
    # falling leaves
    for (x0, y0, st, sd, col) in LEAVES:
        p = leaf_fall(f, x0, y0, st, sd)
        if p:
            x, y, flip = p
            air.px(x, y, col); air.px(x + (1 if flip in (True, None) else -1), y, 'leafd' if col == 'fL' else 'bD')
    # butterflies
    for ph, c1, c2, (cx, cy, rx, ry) in ((0.0, 'fpk', 'fpkL', (70, LT + 82, 30, 9)), (2.1, 'fla', 'flaL', (172, LT + 50, 24, 8))):
        x, y = drift(f, N, cx, cy, rx, ry, 1, 2, ph)
        butterfly(air, x, y, f, c1, c2)
    m = (air.c > 0) & DIAMOND
    out[m] = air.c[m]
    return out


GUST = [gusts(LP(a, b)[0]) for (a, b) in ((0.9, 1.1), (2.9, 0.8), (1.2, 3.3), (3.3, 2.9))]
LEAVES = [(118, LT + 22, 3, 1, 'fL'), (200, LT + 40, 17, 2, 'fL'), (100, LT + 82, 27, 3, 'tL'), (220, LT + 70, 9, 4, 'fL')]


def hops(f):
    """A small bird's walk: (how far along, in hops of 3 px, and whether it is in the air this frame). It hops a little
    way, pecks, hops back, never quite in step."""
    seq, x = [], 0.0
    pattern = [(0, 3), (1, 1), (1, 1), (0, 4), (1, 1), (0, 2), (-1, 1), (-1, 1), (0, 5), (-1, 1), (0, 3), (1, 1), (0, 4), (-1, 1), (0, 6), (0, 5)]
    for dx, ln in pattern:
        for k in range(ln):
            seq.append((x + dx * (k + 1) * 3 / ln if dx else x, dx != 0))
        x += dx * 3
    seq = seq[:N] + [seq[-1]] * max(0, N - len(seq))
    return seq[f]


def bird_pos(f, a0=2.55, b0=1.78, da=1 / 40, db=1 / 120):
    """Where the bird is on screen: along a line through (a0, b0), lifted 2 px mid-hop."""
    s, up = hops(f)
    x, y = LP(a0 + s * da, b0 + s * db)
    return x, y - (2 if up else 0)


def bird(L, x, y, f):
    x, y = round(x), round(y)
    peck = (f // 3) % 3 == 1
    rows = (['.oo.', 'oBBo', 'obbBoo', '.oooo'] if not peck else ['......', '.ooo..', 'oBbBo.', 'obbBBo', '.oooo.'])
    if not peck:
        for dx, dy, c in ((0, -3, 'bird2'), (1, -3, 'bird2'), (-1, -2, 'bird2'), (0, -2, 'bird0'), (1, -2, 'bird1'), (2, -2, 'bird2'),
                          (-1, -1, 'bird2'), (0, -1, 'bird1'), (1, -1, 'bird1'), (2, -1, 'bird1'), (3, -1, 'bird2'), (-2, -2, 'pc2'),
                          (0, 0, 'bird2'), (2, 0, 'bird2')):
            L.px(x + dx, y + dy, c)
    else:
        for dx, dy, c in ((-2, -1, 'pc2'), (-1, -1, 'bird2'), (0, -2, 'bird2'), (1, -2, 'bird2'), (0, -1, 'bird0'), (1, -1, 'bird1'),
                          (2, -1, 'bird1'), (3, -2, 'bird2'), (0, 0, 'bird2'), (2, 0, 'bird2')):
            L.px(x + dx, y + dy, c)



# =====================================================================================================
# 2. garden: rows of flower beds either side of a path, a small pink shed, trees
# =====================================================================================================
BEDS = []                                                   # (a0, a1, b0, b1, petals), as lots.py lays them out
_ROWS = [('fpk', 'fpkL', 'fpkD'), ('fye', 'fyeL', 'fyeD'), ('fla', 'flaL', 'flaD'), ('pk0', 'bT', 'bM'),
         ('fco', 'fcoL', 'fcoD'), ('fbl', 'fblL', 'fblD')]
for _i, (_a0, _a1) in enumerate(((0.3, 1.6), (2.4, 3.7))):
    for _r in range(6 if _i == 0 else 5):
        _b0 = (0.35 if _i == 0 else 0.9) + _r * 0.55
        BEDS.append((_a0, _a1, _b0, _b0 + 0.32, _ROWS[(_r + _i * 2) % len(_ROWS)]))
BED_H = 3
FRAME = ('st0', 'st1', 'st3', 'st2')


def paving_path(g, a0, a1, b0, b1, step=0.25, seed=3):
    """Lavender slabs along b with joints, a lit left edge and a shaded right one."""
    rnd = np.random.RandomState(seed)
    m = (A >= a0) & (A < a1) & (B >= b0) & (B < b1) & DIAMOND
    k = 0
    for s in np.arange(b0, b1, step):
        sub = m & (B >= s) & (B < s + step)
        g.c[sub] = ID[('pv', 'pvL', 'pv', 'pvD')[rnd.randint(4)]]
    for y, x in zip(*np.nonzero(m)):
        bb = B[y, x]
        if (bb - b0) % step < 0.035:
            g.c[y, x] = ID['pvj']
    e = m & outline_of(~m & DIAMOND)
    for y, x in zip(*np.nonzero(e)):
        g.c[y, x] = ID['pvh'] if A[y, x] < (a0 + a1) / 2 else ID['sl']
    return m


def raised_bed(L, S, a0, a1, b0, b1, petals, rnd, plants):
    """A raised bed: a wooden frame lit on its left face, dark soil, and two rows of flowering plants."""
    h = BED_H
    box_shadow(S, a0, b0, a1, b1, h + 4, 0.9)
    box(L, a0, b0, a1, b1, 0, h, 'so1', FRAME[1], FRAME[2])
    for k in range(int((a1 - a0) * 32)):                    # soil crumbs
        x, y = LP(a0 + 0.04 + rnd.rand() * (a1 - a0 - 0.08), b0 + 0.04 + rnd.rand() * (b1 - b0 - 0.08), h)
        L.px(x, y, 'so2' if rnd.rand() < 0.6 else 'so0')
    L.line(*LP(a0, b0, h), *LP(a1, b0, h), FRAME[2]); L.line(*LP(a0, b0, h), *LP(a0, b1, h), FRAME[2])   # far rims
    L.line(*LP(a0, b1, h), *LP(a1, b1, h), FRAME[0]); L.line(*LP(a1, b0, h), *LP(a1, b1, h), FRAME[1])   # near rims, lit
    for s in np.arange(a0 + 0.325, a1 - 0.1, 0.325):        # the blocks' joints on the long face
        L.line(*LP(s, b1, 0), *LP(s, b1, h - 1), FRAME[3])
    L.outlined()
    c0, c1, c2 = petals
    for bb in (b0 + 0.1, b0 + 0.22):
        for s in np.arange(a0 + 0.07, a1 - 0.04, 0.085):
            x, y = LP(s + rnd.uniform(-0.01, 0.01), bb, h)
            plants.append((round(x), round(y), c0, c1, c2, rnd.randint(3)))


def plant_base(L, x, y, kind):
    """The leaves of a flowering plant, on the soil at (x, y)."""
    for dx, dy, c in ((-1, 0, 'leafd'), (0, 0, 'leaf'), (1, 0, 'leafd'), (-1, -1, 'fM'), (0, -1, 'leaf'), (1, -1, 'fD'),
                      (0, -2, 'fM')):
        L.px(x + dx, y + dy, c)
    if kind == 1:
        L.px(x - 2, y - 1, 'fL')
    if kind == 2:
        L.px(x + 2, y, 'leafd')


def plant_head(L, x, y, c0, c1, c2, lean):
    x += lean
    L.px(x - 1, y - 3, c0); L.px(x, y - 3, c0); L.px(x + 1, y - 3, c2)
    L.px(x - 1, y - 4, c1); L.px(x, y - 4, c0)


def shed(L, S):
    """The potting shed at the back corner, where lots.py put it: pink plank walls with white corner boards, a rose
    shingled roof, a door with a lantern, a lit window in the gable, a window box, and a small aerial on the ridge."""
    a0, a1, b0, b1 = 2.72, 3.52, 0.12, 0.66
    bm, eave, ridge, o = (b0 + b1) / 2, 16, 25, 0.05
    box_shadow(S, a0, b0, a1, b1, 22, 0.55)
    L.poly([LP(a0, b1, 0), LP(a1, b1, 0), LP(a1, b1, eave), LP(a0, b1, eave)], 'pk0')            # front wall, lit
    L.poly([LP(a1, b1, 0), LP(a1, b0, 0), LP(a1, b0, eave), LP(a1, b1, eave)], 'pk1')            # gable wall, shade
    L.poly([LP(a1, b1 + o, eave - 1), LP(a1, bm, ridge + 1), LP(a1, b0, eave), LP(a1, b1, eave)], 'pk1')
    for z in range(3, eave, 3):                                                                   # plank lines
        L.line(*LP(a0, b1, z), *LP(a1, b1, z), 'bT' if z % 2 else 'pk1')
    for z in range(3, ridge, 3):
        for k in range(0, 40):
            t = k / 39
            bb = b0 + (b1 - b0) * t
            top = eave + (ridge - eave) * (1 - abs(bb - bm) / (bm - b0))
            if z < top - 1:
                x, y = LP(a1, bb, z); L.px(x, y, 'bM')
    for zz in range(0, eave):                                                                     # corner boards
        x, y = LP(a0, b1, zz); L.px(x, y, 'fwh'); L.px(x + 1, y, 'fwh')
        x, y = LP(a1, b1, zz); L.px(x - 1, y, 'fwh'); L.px(x, y, 'st1')
    L.poly([LP(a0 + 0.22, b1, 0), LP(a0 + 0.44, b1, 0), LP(a0 + 0.44, b1, 12), LP(a0 + 0.22, b1, 12)], 'wd1')  # door
    L.line(*LP(a0 + 0.22, b1, 12), *LP(a0 + 0.44, b1, 12), 'fwh')
    L.line(*LP(a0 + 0.22, b1, 0), *LP(a0 + 0.22, b1, 12), 'fwh')
    L.line(*LP(a0 + 0.44, b1, 0), *LP(a0 + 0.44, b1, 12), 'wd3')
    L.line(*LP(a0 + 0.33, b1, 1), *LP(a0 + 0.33, b1, 11), 'wd2')
    x, y = LP(a0 + 0.4, b1, 6); L.px(x, y, 'lit2')
    x, y = LP(a0 + 0.55, b1, 8)                                                                   # wall lantern
    L.sprite(round(x), round(y), ['.oo.', 'oNNo', 'oWYo', 'oYEo', '.oo.'], {'o': 'ol', 'N': 'm2', 'W': 'lit0', 'Y': 'lit1', 'E': 'lit2'})
    # gable window, lit warm, with a window box
    wa, wb0, wb1 = a1, b1 - 0.12, b1 - 0.34
    L.poly([LP(wa, wb0, 5), LP(wa, wb1, 5), LP(wa, wb1, 13), LP(wa, wb0, 13)], 'fwh')
    L.poly([LP(wa, wb0 - 0.03, 6), LP(wa, wb1 + 0.03, 6), LP(wa, wb1 + 0.03, 12), LP(wa, wb0 - 0.03, 12)], 'lit1')
    L.line(*LP(wa, (wb0 + wb1) / 2, 6), *LP(wa, (wb0 + wb1) / 2, 12), 'fwh')
    L.line(*LP(wa, wb0 - 0.03, 9), *LP(wa, wb1 + 0.03, 9), 'fwh')
    for k in range(0, 3):
        x, y = LP(wa, wb0 - 0.02 - k * 0.002, 11 - k); L.px(x, y, 'lit0')
    L.poly([LP(wa, wb0 + 0.02, 3), LP(wa, wb1 - 0.02, 3), LP(wa, wb1 - 0.02, 5), LP(wa, wb0 + 0.02, 5)], 'wd2')
    for k, c in enumerate(('fpk', 'fye', 'fpkL', 'fla', 'fpk')):
        x, y = LP(wa, wb0 - 0.01 - k * 0.055, 6); L.px(x, y, c); L.px(x, y + 1, 'leaf')
    # roof: the front slope, shingle rows, a lit ridge, the eave's dark underside
    L.poly([LP(a0 - o, b1 + o, eave - 1), LP(a1, b1 + o, eave - 1), LP(a1, bm, ridge + 1), LP(a0 - o, bm, ridge + 1)], 'bM')
    for k in range(1, 4):
        t = k / 4
        bb = b1 + o + (bm - (b1 + o)) * t
        z = eave - 1 + (ridge + 2 - eave) * t
        L.line(*LP(a0 - o, bb, z), *LP(a1, bb, z), 'bD')
        L.line(*LP(a0 - o, bb - 0.02, z + 1), *LP(a1, bb - 0.02, z + 1), 'pk1')
        for s in np.arange(a0 - o + 0.05 + (k % 2) * 0.06, a1, 0.12):
            x, y = LP(s, bb, z); L.px(x, y - 1, 'bD')
    L.line(*LP(a0 - o, b1 + o, eave - 1), *LP(a1, b1 + o, eave - 1), 'bD')
    L.line(*LP(a1, b1 + o, eave - 1), *LP(a1, bm, ridge + 1), 'bD')
    L.line(*LP(a1, bm, ridge + 1), *LP(a1, b0, eave), 'bD')
    L.line(*LP(a0 - o, bm, ridge + 1), *LP(a1, bm, ridge + 1), 'bT')
    L.line(*LP(a0 - o, bm, ridge + 2), *LP(a1, bm, ridge + 2), 'pk0')
    x, y = LP(a1 - 0.08, bm, ridge + 2)                                                              # aerial
    for zz in range(1, 7):
        L.px(x, y - zz, 'm2')
    L.px(x - 1, y - 4, 'm1'); L.px(x + 1, y - 4, 'm1')
    L.outlined()
    return round(x), round(y - 7)


def wheelbarrow(L, S, x, y):
    x, y = round(x), round(y)
    S.ellipse(x + 3, y + 1, 7, 2)
    L.sprite(x - 6, y + 1, [
        '..ooooooo...',
        '.oGGGGGGHo..',
        'oGGGGGHHHHoo',
        '.oHHHHHHHo.W',
        '..oooooooWW.',
        '...oEo.oW...',
        '...oo..o....'], {'o': 'ol', 'G': 'rb1', 'H': 'rb2', 'E': 'm3', 'W': 'wd2'})
    for k, c in enumerate(('so0', 'so1', 'so0', 'so2', 'so1')):
        L.px(x - 3 + k, y - 5, c)


def watering_can(L, S, x, y):
    x, y = round(x), round(y)
    S.ellipse(x + 2, y + 1, 4, 1.5)
    L.sprite(x - 3, y + 1, [
        '..ooo...',
        '.o...o.o',
        'oAAAAoAo',
        'oAAABBo.',
        'oBBBBBo.',
        '.ooooo..'], {'o': 'ol', 'A': 'fbl', 'B': 'fblD'})


def path_light(L, S, x, y):
    """A short garden light on a stake: a warm bulb that keeps shining at night."""
    x, y = round(x), round(y)
    S.ellipse(x + 2, y + 1, 2.5, 1)
    L.sprite(x - 2, y + 1, ['.oo.', 'oWYo', 'oYEo', '.oo.', '.oN.', '.oN.', '.oo.'],
             {'o': 'ol', 'W': 'lit0', 'Y': 'lit1', 'E': 'lit2', 'N': 'm2'})


def sprinkler_drops(f, x, y):
    """An oscillating sprinkler: a fan of jets that swings slowly over the front bed and back, once a loop,
    unevenly. Each jet is a clear arc of water with a darker core; drops run along it, small and quick."""
    sw = 0.8 * math.sin(2 * math.pi * f / N + 0.4) + 0.2 * math.sin(4 * math.pi * f / N + 1.3)
    out = []
    for k in range(5):
        n = 30
        prev = None
        for i in range(1, n + 1):
            s = i / n
            dx = (sw * 21 + (k - 2) * 5) * s
            dz = 22 * 4 * s * (1 - s * 0.82)
            dy = (k - 2) * 1.4 * s
            px, py = round(x + dx), round(y + dy - dz - 3)
            gap = (i + 2 * f + 5 * k) % 5 == 0
            if gap:
                continue
            col = 'g2' if (i + f + k) % 3 else 'g3'
            if (i + 2 * f + 5 * k) % 5 == 1:
                col = 'g0'                                  # the head of each running drop
            out.append((px, py, col))
            if s > 0.75 and (i + k + f) % 3 == 0:
                out.append((px + (1 if dx > 0 else -1), py + 2, 'g1'))     # spray falling off the arc's end
    return out


def garden_scene():
    rnd = np.random.RandomState(24)
    g = Layer()
    lawn(g, 24)
    path = paving_path(g, 1.85, 2.15, 0.0, 4.0)
    bedmask = np.zeros_like(DIAMOND)
    for (a0, a1, b0, b1, _) in BEDS:
        bedmask |= (A >= a0 - 0.02) & (A < a1 + 0.05) & (B >= b0 - 0.02) & (B < b1 + 0.05)
    ok = lambda x, y: not path[y, x] and not bedmask[y, x] and not bedmask[min(HH - 1, y + 3), x]
    tufts(g, rnd, 60, ok)
    dots(g, rnd, 14, ok, [('fwh', 'fwh'), ('fpkL', 'fpk'), ('fyeL', 'fye')])
    curb(g)
    S = Shadow()
    sprites, plants = [], []
    for (a0, a1, b0, b1, petals) in BEDS:
        L = Layer(a0 + b1 + 0.05)
        L.plants = []
        raised_bed(L, S, a0, a1, b0, b1, petals, rnd, L.plants)
        sprites.append(L)
    L = Layer(3.52 + 0.66)
    tip = shed(L, S)
    sprites.append(L)
    # trees: a blossom tree at the left corner, as before, and a green one behind the shed
    for (a, b, r, kind, sd) in ((0.45, 3.55, 12, 'blossom', 41), (2.6, 0.05, 10, 'green', 42)):
        x, y = LP(a, b)
        L = Layer(a + b)
        parts, m = tree(L, S, x, y, r, kind, sd)
        if kind == 'blossom':
            blossom_dots(L, m, rnd, ['bT', 'fwh', 'bT'], 0.05)
        sprites.append(L)
    # shrubs at the corners and edges
    for (a, b, r, kind, sd, fl) in ((0.12, 0.6, 6, 'green', 43, [('fpk', 'fpkL')]), (0.14, 2.2, 5, 'dark', 44, None),
                                    (3.86, 1.6, 6, 'mint', 45, None), (3.84, 2.9, 5, 'green', 46, [('fla', 'flaL')]),
                                    (3.5, 3.78, 7, 'green', 47, [('fye', 'fyeL')]), (3.85, 3.55, 5, 'dark', 48, None),
                                    (1.25, 3.85, 6, 'mint', 49, None)):
        x, y = LP(a, b)
        L = Layer(a + b)
        bush(L, x, y, r, kind, sd, 3, fl)
        bush_shadow(S, x, y, r)
        sprites.append(L)
    # a bench beside the path near the front, facing it; a wheelbarrow and a watering can by the shed
    L = Layer(1.7 + 3.6)
    bench(L, S, 1.58, 3.45, 'b', 'mint', 0.42)
    sprites.append(L)
    L = Layer(2.3 + 0.45)
    x, y = LP(2.3, 0.45)
    wheelbarrow(L, S, x, y)
    sprites.append(L)
    L = Layer(2.02 + 3.72)
    x, y = LP(2.02, 3.72)
    watering_can(L, S, x, y)
    sprites.append(L)
    L = Layer(sum(SPRINKLER))
    x, y = LP(*SPRINKLER)
    x, y = round(x), round(y)
    for k in range(0, 120):                                 # the hose, from the path to the sprinkler
        t = k / 119
        hx, hy = LP(2.16 + (SPRINKLER[0] - 2.16) * t, 3.9 - (3.9 - SPRINKLER[1]) * t + 0.08 * math.sin(t * 6))
        g.px(hx, hy, 'rb3'); g.px(hx, hy - 1, 'rb2')
    L.sprite(x - 3, y + 1, ['...o...', '..oCo..', '.oMMNo.', 'oMMMNNo', '.ooooo.'], {'o': 'ol', 'M': 'm0', 'N': 'm2', 'C': 'nC'})
    sprites.append(L)
    for (a, b) in ((1.8, 1.2), (2.2, 2.3), (1.8, 3.35)):
        L = Layer(a + b)
        x, y = LP(a, b)
        path_light(L, S, x, y)
        sprites.append(L)
    apply_shadow(g.c, S.m)
    return dict(g=g, sprites=sprites, plants=plants, tip=tip)


GARDEN = None
SPRINKLER = (3.0, 3.62)


def paint(ground, sprites, f):
    """Painter's order, back to front; a bed's plants go right after their bed, leaning as the gusts pass."""
    out = ground.copy()
    for L in sorted(sprites, key=lambda q: q.depth):
        m = L.c > 0
        out[m] = L.c[m]
        if getattr(L, 'plants', None):
            pl = Layer()
            for (x, y, c0, c1, c2, kind) in sorted(L.plants, key=lambda p: p[1]):
                plant_base(pl, x, y, kind)
                plant_head(pl, x, y, c0, c1, c2, flower_lean(f, x))
            m = pl.c > 0
            out[m] = pl.c[m]
    return out


def flower_lean(f, x):
    """Two gusts cross the garden each loop at their own speeds: a flower leans a pixel while one passes."""
    for (speed, start, width) in ((7.0, 0, 34), (5.2, 19, 26)):
        cx = -40 + ((f - start) % N) * speed
        if abs(x - cx) < width / 2:
            return 1
    return 0


def garden(f):
    global GARDEN
    if GARDEN is None:
        GARDEN = garden_scene()
    s = GARDEN
    out = paint(s['g'].c, s['sprites'], f)
    air = Layer()
    sx, sy = LP(*SPRINKLER)
    for (x, y, c) in sprinkler_drops(f, sx, sy):
        air.px(x, y, c)
    gx, gy = bird_pos((f + 13) % N, 2.02, 1.62, 1 / 200, 1 / 26)
    bird(air, gx, gy, f)
    # the aerial's tip blinks, now and then
    tx, ty = s['tip']
    air.px(tx, ty, 'nP' if (f % 13) < 3 or (f % 17) == 9 else 'pk3')
    for ph, c1, c2, (cx, cy, rx, ry) in ((0.0, 'fye', 'fyeL', (70, LT + 60, 30, 10)), (2.0, 'fpk', 'fpkL', (180, LT + 80, 26, 9)),
                                          (4.1, 'fla', 'flaL', (120, LT + 40, 20, 8))):
        x, y = drift(f, N, cx, cy, rx, ry, 1, 2, ph)
        butterfly(air, x, y, f, c1, c2)
    for (x0, y0, st, sd) in PETALS:
        p = leaf_fall(f, x0, y0, st, sd)
        if p:
            x, y, flip = p
            air.px(x, y, 'bT'); air.px(x + 1, y, 'pk1')
    m = (air.c > 0) & DIAMOND
    out[m] = air.c[m]
    return out


PETALS = [(40, LT + 58, 2, 5), (52, LT + 62, 14, 6), (34, LT + 66, 25, 7), (58, LT + 54, 33, 8)]



# =====================================================================================================
# 3. plaza: a paved square with a round fountain, bushes in corner planters, benches
# =====================================================================================================
FC = LP(2.0, 2.0)
FR = 43                                                     # the basin's outer radius on screen (x); y is half


def ell_y(rx, dx):
    """Half the height of a 2:1 ellipse of radius rx at a column offset dx."""
    return 0.5 * rx * math.sqrt(max(0.0, 1 - (dx / rx) ** 2))


def cylinder(L, cx, cy, rx, z0, z1, cols, top=None, front_only=False):
    """An upright round wall on a 2:1 ellipse: shaded across, lit on the left, with an optional top."""
    for x in range(int(cx - rx), int(cx + rx) + 1):
        dx = x + 0.5 - cx
        if abs(dx) > rx:
            continue
        e = ell_y(rx, dx)
        t = (dx / rx + 1) / 2
        for y in range(int(math.floor(cy - z1 + e)), int(math.floor(cy - z0 + e)) + 1):
            L.px(x, y, ramp(cols, t * 0.95 + 0.05, x, y, 0.8))
    if top:
        L.ellipse(cx, cy - z1, rx, rx / 2, top)


def plaza_paving(g, rnd):
    """Half-tile slabs, each a shade of its own, lit on its upper-left edge and jointed on its lower edges;
    a ring of pink stones round the fountain."""
    st = 0.5
    ia, ib = np.floor(A / st), np.floor(B / st)
    fa, fb = A / st - ia, B / st - ib
    shade = {}
    for y, x in zip(*np.nonzero(DIAMOND)):
        key = (ia[y, x], ib[y, x])
        if key not in shade:
            shade[key] = ('pv', 'pvL', 'pv', 'pvD', 'pv')[rnd.randint(5)]
        col = shade[key]
        if key[0] == key[1] or key[0] + key[1] == 7:
            col = 'pvD' if col != 'pvL' else 'pv'
        if fa[y, x] < 0.07:
            col = 'pvh'
        if fa[y, x] > 0.94 or fb[y, x] > 0.94:
            col = 'pvj'
        g.c[y, x] = ID[col]
    # the pink ring
    r = np.hypot(A - 2.0, B - 2.0)
    ring = DIAMOND & (r > 1.04) & (r < 1.3)
    ang = np.arctan2(B - 2.0, A - 2.0)
    seg = np.floor((ang + math.pi) / (2 * math.pi) * 28)
    for y, x in zip(*np.nonzero(ring)):
        rr, sg = r[y, x], seg[y, x]
        col = 'pk0' if sg % 2 else 'bT'
        if rr < 1.075 or rr > 1.265:
            col = 'pk1'
        nb = seg[y, x - 1] if x > 0 else sg
        if nb != sg:
            col = 'pk1'
        g.c[y, x] = ID[col]
    # a few cracks and weeds in the joints
    for _ in range(10):
        x, y = rnd.randint(20, 236), rnd.randint(LT + 10, LT + 118)
        if DIAMOND[y, x] and NAME[int(g.c[y, x])] == 'pvj' and not ring[y, x]:
            g.px(x, y - 1, 'lwd'); g.px(x + 1, y - 1, 'gL'); g.px(x - 1, y, 'leafd')


def fountain_static(L, S):
    cx, cy = FC
    S.ellipse(cx + 6, cy + 3, FR + 2, FR / 2 + 1)
    cylinder(L, cx, cy, FR, 0, 7, ['st0', 'st1', 'st2', 'st3', 'st4'])
    for x in range(int(cx - FR), int(cx + FR) + 1):         # a darker foot where the wall meets the paving
        dx = x + 0.5 - cx
        if abs(dx) <= FR:
            L.px(x, cy + ell_y(FR, dx), 'st4')
    L.ellipse(cx, cy - 7, FR, FR / 2, 'st0')                 # the rim's top
    L.ellipse(cx, cy - 7, FR - 4, (FR - 4) / 2, 'st2')        # its inner edge
    # inside: the inner wall, seen at the back, and the water two pixels down
    L.ellipse(cx, cy - 7, FR - 5, (FR - 5) / 2, 'st3')
    wmask = Layer()
    wmask.ellipse(cx, cy - 4, FR - 5, (FR - 5) / 2, 'g4')
    inner = Layer()
    inner.ellipse(cx, cy - 7, FR - 5, (FR - 5) / 2, 'g4')
    m = (wmask.c > 0) & (inner.c > 0)
    for y, x in zip(*np.nonzero(m)):
        dx, dy = (x + 0.5 - cx) / (FR - 5), (y + 0.5 - (cy - 4)) / ((FR - 5) / 2)
        t = 0.35 + 0.35 * dy + 0.15 * dx
        L.px(x, y, ramp(['g3', 'g4', 'g4', 'g5'], max(0, min(0.99, t)), x, y, 0.7))
    for (y, x) in zip(*np.nonzero(m & ~np.roll(m, 1, 0))):   # the back wall's shadow on the water
        L.px(x, y, 'g5')
    for k in range(7):                                       # little cyan lamps round the inner wall, at the back
        ang = math.pi + (k + 0.5) * math.pi / 7
        x, y = cx + (FR - 5.5) * math.cos(ang), cy - 6 + (FR - 5.5) / 2 * math.sin(ang)
        L.px(x, y, 'nC'); L.px(x + 1, y, 'nC2')
    L.outlined()
    return m


def fountain_top(f):
    """The centrepiece, drawn per frame over the basin: a drum and a column holding a small bowl, water spilling
    from the bowl's lip in thin streams, and a jet holding up a glowing orb that bobs."""
    cx, cy = FC
    w0 = cy - 4                                               # the water's level
    L = Layer(4.0)
    cylinder(L, cx, w0, 9, 0, 4, ['st0', 'st1', 'st2', 'st3', 'st4'], 'st1')
    cylinder(L, cx, w0, 3.5, 4, 16, ['st0', 'st1', 'st2', 'st3'])
    for z in range(16, 20):                                   # the bowl flares out
        cylinder(L, cx, w0, 4 + (z - 16) * 1.9, z, z + 1, ['st0', 'st1', 'st2', 'st3', 'st4'])
    L.ellipse(cx, w0 - 20, 11.5, 5.75, 'st0')
    L.ellipse(cx, w0 - 20, 9.5, 4.75, 'st2')
    L.ellipse(cx, w0 - 19, 8.5, 4.25, 'g3')
    L.ellipse(cx, w0 - 19, 6, 3, 'g4')
    L.outlined()
    W2 = Layer(4.1)
    for k, dx in enumerate((-10, -7, -3, 2, 6, 9)):          # thin streams spilling from the lip onto the drum and water
        ytop = w0 - 20 + ell_y(11.5, dx) + 1
        reach = 2 if abs(dx) < 8 else 3
        xb = cx + dx + (reach if dx > 0 else -reach)
        ybot = w0 - 4 + ell_y(9.5, min(9.4, abs(xb - cx))) if abs(xb - cx) < 9 else w0 + ell_y(14, xb - cx)
        n = int(ybot - ytop)
        for i in range(n + 1):
            t = i / max(1, n)
            x = cx + dx + (xb - cx - dx) * t * t
            y = ytop + i
            ph = (i - 2 * f + 3 * k) % 6
            W2.px(x, y, 'g0' if ph < 2 else ('g1' if ph < 4 else 'g2'))
        W2.px(xb - 1, ybot, 'g0'); W2.px(xb + 1, ybot, 'g1')
    bob = round(2.0 * math.sin(2 * math.pi * f / N * 3 + 0.3) + 0.8 * math.sin(2 * math.pi * f / N * 5))
    top = w0 - 33 + bob
    for y in range(int(top) + 3, int(w0 - 19)):              # the jet
        W2.px(cx - 1, y, 'g0'); W2.px(cx, y, 'g1')
    orb = Layer(4.2)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                t = sphere_t(dx / 3.3, dy / 3.3)
                orb.px(cx + dx, top + dy - 1, 'nC2' if t < 0.32 else ('nC' if t < 0.64 else 'g4'))
    orb.px(cx - 1, top - 3, 'fwh'); orb.px(cx - 2, top - 2, 'nC2')
    orb.outlined()
    for k in range(12):                                       # spray falling from round the orb into the bowl
        ph = (f * 0.21 + k * 0.383) % 1.0
        ang = k * 2 * math.pi / 12 + 0.3
        r = 3 + ph * 7
        x = cx + r * math.cos(ang)
        y = top + 1 + ph * ph * 15 + r * 0.3 * math.sin(ang)
        W2.px(x, y, 'g0' if ph < 0.5 else 'g1')
    back, front = Layer(3.9), Layer(4.15)                      # spouts arcing from the basin's rim toward the drum
    for k in range(6):
        ang = (k + 0.5) * 2 * math.pi / 6
        r0, r1 = FR - 6, 12
        x0, y0 = cx + r0 * math.cos(ang), w0 - 3 + r0 / 2 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), w0 + r1 / 2 * math.sin(ang)
        Lr = front if math.sin(ang) > 0 else back
        n = 22
        for i in range(n + 1):
            s = i / n
            if (i - 2 * f + 4 * k) % 5 == 0:
                continue
            x = x0 + (x1 - x0) * s
            y = y0 + (y1 - y0) * s - 12 * 4 * s * (1 - s)
            ph = (i - 2 * f + 4 * k) % 5
            Lr.px(x, y, 'g0' if ph == 1 else ('g1' if ph < 4 else 'g2'))
        Lr.px(x1 - 1, y1, 'g0'); Lr.px(x1 + 1, y1, 'g0')
    return [L, W2, orb, back, front]


def ripples(f):
    """Rings spreading out across the basin from the curtain, at their own pace, and a few glints."""
    cx, cy = FC
    out = []
    for (ph, sp) in ((0.0, 1.0), (0.5, 1.0)):
        k = ((f / N) * 2 + ph) % 1.0
        r = 13 + k * 24
        n = int(r * 1.5)
        for i in range(n):
            ang = 2 * math.pi * i / n
            if (i + f) % 4 < 1:
                continue
            x, y = cx + r * math.cos(ang), cy - 4 + r / 2 * math.sin(ang)
            out.append((x, y, 'g2' if k < 0.6 else 'g3'))
    return out


def pigeon(L, x, y, pose):
    """A pigeon on the paving: walking, or pecking with its head down."""
    x, y = round(x), round(y)
    if pose == 0:
        rows = ['.ooo....', 'oHHGo...', 'oKHHHoo.', '.oHHBBBo', '.oBBBDo.', '..oPoPo.']
    else:
        rows = ['........', '..oooo..', '.oHHBBo.', 'ooHHBBBo', 'GKBBBDo.', 'ooooPo..']
    L.sprite(x - 3, y, rows, {'o': 'ol', 'H': 'du1', 'B': 'bird0', 'D': 'bird1', 'G': 'pc2', 'K': 'rb2', 'P': 'pc2'})


def flyer(L, x, y, f):
    """A pigeon circling over the plaza, its wings up and down."""
    x, y = round(x), round(y)
    if (f // 2) % 2 == 0:
        rows = ['o.....o', 'Bo...oB', '.oBHBo.', '..ooo..']
    else:
        rows = ['..ooo..', '.oBHBo.', 'oB...Bo', 'o.....o']
    L.sprite(x - 3, y, rows, {'o': 'ol', 'H': 'bird0', 'B': 'bird1'})


def plaza_scene():
    rnd = np.random.RandomState(23)
    g = Layer()
    plaza_paving(g, rnd)
    curb(g)
    S = Shadow()
    sprites = []
    L = Layer(2.0 + 2.0 - 0.6)
    water = fountain_static(L, S)
    sprites.append(L)
    # corner planters: stone boxes with a shrub and flowers round it
    for (a0, b0, kind, sd, fl, h, r) in ((0.25, 0.25, 'green', 51, [('fpk', 'fpkL')], 4, 6.5), (3.2, 0.25, 'mint', 52, [('fla', 'flaL')], 5, 9),
                                         (0.25, 3.2, 'mint', 53, [('fpk', 'fpkL')], 5, 9), (3.2, 3.2, 'green', 54, [('fye', 'fyeL')], 5, 8.5)):
        a1, b1 = a0 + 0.55, b0 + 0.55
        L = Layer(a0 + b0 + 0.55)
        box_shadow(S, a0, b0, a1, b1, h + 8, 0.6)
        box(L, a0, b0, a1, b1, 0, h, 'so1', 'st1', 'st3')
        L.line(*LP(a0, b1, h), *LP(a1, b1, h), 'st0'); L.line(*LP(a1, b0, h), *LP(a1, b1, h), 'st2')
        L.line(*LP(a0, b0, h), *LP(a1, b0, h), 'st2'); L.line(*LP(a0, b0, h), *LP(a0, b1, h), 'st2')
        L.line(*LP(a0, b1, 1), *LP(a1, b1, 1), 'st2'); L.line(*LP(a1, b0, 1), *LP(a1, b1, 1), 'st4')
        L.outlined()
        for (fa, fb, cols) in ((a0 + 0.1, b1 - 0.1, ('fpk', 'fpkL', 'fpkD')), (a1 - 0.1, b1 - 0.12, ('fla', 'flaL', 'flaD')),
                               (a0 + 0.12, b0 + 0.12, ('fco', 'fcoL', 'fcoD'))):
            x, y = LP(fa, fb, h)
            flower_clump(L, x, y, cols, rnd, 3, 2)
        x, y = LP(a0 + 0.29, b0 + 0.29, h)
        B2 = Layer(a0 + b0 + 0.56)
        bush(B2, x, y + 2, r, kind, sd, 3, fl)
        sprites += [L, B2]
    for (a0, a1, b0, b1, petals, sd) in ((0.3, 0.56, 1.12, 2.88, ('fpk', 'fpkL', 'fpkD'), 61), (1.12, 2.88, 0.3, 0.56, ('fla', 'flaL', 'flaD'), 62)):
        L = Layer(a1 + b1 - 0.4)
        L.plants = []
        r2 = np.random.RandomState(sd)
        h = 3
        box_shadow(S, a0, b0, a1, b1, h + 4, 0.9)
        box(L, a0, b0, a1, b1, 0, h, 'so1', 'st1', 'st3')
        L.line(*LP(a0, b1, h), *LP(a1, b1, h), 'st0'); L.line(*LP(a1, b0, h), *LP(a1, b1, h), 'st1')
        L.line(*LP(a0, b0, h), *LP(a1, b0, h), 'st3'); L.line(*LP(a0, b0, h), *LP(a0, b1, h), 'st3')
        L.outlined()
        along_a = (a1 - a0) > (b1 - b0)
        for s in np.arange(0.07, (a1 - a0 if along_a else b1 - b0) - 0.04, 0.085):
            for d in (0.09, 0.19):
                pa, pb = (a0 + s, b0 + d) if along_a else (a0 + d, b0 + s)
                x, y = LP(pa, pb, h)
                L.plants.append((round(x), round(y)) + petals + (r2.randint(3),))
        sprites.append(L)
    # benches by the fountain, facing out; a bin; two lamps
    L = Layer(1.95 + 3.5)
    bench(L, S, 1.85, 3.42, 'a', 'coral')
    sprites.append(L)
    L = Layer(3.5 + 1.95)
    bench(L, S, 3.42, 1.85, 'b', 'coral')
    sprites.append(L)
    L = Layer(2.62 + 3.5)
    x, y = LP(2.62, 3.5)
    bin_(L, S, x, y, ('pk0', 'pk1', 'pk3'))
    sprites.append(L)
    for (a, b) in ((1.0, 3.0), (3.0, 1.0)):
        L = Layer(a + b)
        x, y = LP(a, b)
        lamp(L, S, x, y, 21)
        sprites.append(L)
    apply_shadow(g.c, S.m)
    return dict(g=g, sprites=sprites, water=water)


PLAZA = None
PIGEONS = [(2.9, 2.85, 0), (3.1, 2.7, 9), (2.75, 3.1, 21)]


def plaza(f):
    global PLAZA
    if PLAZA is None:
        PLAZA = plaza_scene()
    s = PLAZA
    sprites = list(s['sprites'])
    # ripples on the basin's water, under the curtain
    rip = Layer(2.0 + 2.0 - 0.55)
    for (x, y, c) in ripples(f):
        xi, yi = int(math.floor(x)), int(math.floor(y))
        if 0 <= yi < HH and 0 <= xi < W and s['water'][yi, xi]:
            rip.px(x, y, c)
    for k in range(6):                                      # glints that come and go
        if (f + k * 7) % 11 < 4:
            r = np.random.RandomState(k)
            x, y = FC[0] + r.uniform(-30, 30), FC[1] - 4 + r.uniform(-10, 12)
            if s['water'][int(y), int(x)] and s['water'][int(y), int(x) + 2]:
                rip.px(x, y, 'g1'); rip.px(x + 1, y, 'g0'); rip.px(x + 2, y, 'g1')
    sprites.append(rip)
    for L in fountain_top(f):
        sprites.append(L)
    # pigeons pecking about in front of the fountain
    Pg = Layer(2.9 + 2.9)
    for i, (a, b, ph) in enumerate(PIGEONS):
        k = (f + ph) % N
        step = (k // 6) % 4
        da = [0, 0.03, 0.06, 0.03][step] * (1 if i % 2 else -1)
        pose = 1 if (k % 6) in (3, 4) else 0
        x, y = LP(a + da, b)
        pigeon(Pg, x, y, pose)
    sprites.append(Pg)
    out = paint(s['g'].c, sprites, f)
    air = Layer()
    t = 2 * math.pi * f / N
    flyer(air, 128 + 62 * math.cos(t + 0.8), LT + 56 + 14 * math.sin(t + 0.8) - 5 * math.sin(2 * t), f)
    m = (air.c > 0) & DIAMOND
    out[m] = air.c[m]
    return out


# =====================================================================================================
# 4. pond: an oval pond with reeds, trees, a bench
# =====================================================================================================
PC = (2.0, 2.0, 1.25, 0.9)                                  # centre a, b and radii in tiles, as lots.py has it
DEPTH = 3                                                   # the water lies this many pixels below the lawn


def pond_r(a, b):
    """How far out a plot point lies, 1 at the pond's edge; the edge wobbles a little, so it looks dug, not drawn."""
    ca, cb, ra, rb = PC
    th = np.arctan2((b - cb) / rb, (a - ca) / ra)
    wob = 1 + 0.045 * np.sin(3 * th + 0.7) + 0.03 * np.sin(5 * th + 2.1)
    return np.hypot((a - ca) / ra, (b - cb) / rb) / wob


def pond_masks():
    yy, xx = np.mgrid[0:HH, 0:W]
    r0 = pond_r(*ab(xx + 0.5, yy + 0.5))
    rw = pond_r(*ab(xx + 0.5, yy + 0.5 - DEPTH))
    hole = r0 < 1
    water = hole & (rw < 1)
    bank = hole & ~water                                     # the far bank's wall, seen above the water
    return r0, rw, hole, water, bank


def pond_scene():
    rnd = np.random.RandomState(22)
    g = Layer()
    lawn(g, 22)
    r0, rw, hole, water, bank = pond_masks()
    # water: lighter near the edge, deeper in the middle, the sky caught in its upper left
    for y, x in zip(*np.nonzero(water)):
        a, b = ab(x + 0.5, y + 0.5 - DEPTH)
        t = 1 - rw[y, x]
        sky = ((a - PC[0]) + (b - PC[1])) < -0.45 and ((a - PC[0]) - (b - PC[1])) > -0.9
        col = ramp(['g3', 'g4', 'g4', 'g5'], min(0.99, t * 1.5 + 0.08), x, y, 0.9)
        if sky and col != 'g5':
            col = 'g3' if col == 'g4' else 'g2'
        g.c[y, x] = ID[col]
    for y, x in zip(*np.nonzero(water & np.roll(bank, 1, 0))):   # the bank's shadow on the water, at the back
        g.c[y, x] = ID['g6']
    for y, x in zip(*np.nonzero(water & np.roll(bank, 2, 0) & ~np.roll(bank, 1, 0))):
        g.c[y, x] = ID['g5']
    for y, x in zip(*np.nonzero(bank)):
        g.c[y, x] = ID['so2' if (x + y) % 3 else 'so3']
    for y, x in zip(*np.nonzero(bank & ~np.roll(bank, 1, 0))):
        g.c[y, x] = ID['so1']
    # stones round the rim, with tufts between them
    ring = (r0 >= 1) & (r0 < 1.07) & DIAMOND
    Sg = Layer()
    ys, xs = np.nonzero(ring)
    order = rnd.permutation(len(xs))
    taken = np.zeros_like(ring)
    for k in order:
        x, y = xs[k], ys[k]
        if taken[max(0, y - 1):y + 2, max(0, x - 3):x + 4].any():
            continue
        w, h = rnd.randint(3, 6), rnd.randint(2, 4)
        taken[y - 1:y + 2, x - w // 2 - 1:x + w // 2 + 2] = True
        for yy in range(y - h + 1, y + 1):
            for xx in range(x - w // 2, x + w // 2 + 1):
                nx, ny = (xx - x) / (w / 2 + 0.5), (yy - (y - h / 2 + 0.5)) / (h / 2 + 0.3)
                if nx * nx + ny * ny <= 1.1:
                    Sg.px(xx, yy, ramp(['st1', 'st2', 'st3', 'st4'], sphere_t(nx, ny) * 0.9 + 0.1, xx, yy, 0.5))
    Sg.outlined('st5')
    m = Sg.c > 0
    g.c[m] = Sg.c[m]
    # lily pads
    pads = []
    for (a, b, fl) in ((1.35, 1.75, 'fpk'), (1.55, 1.62, None), (2.6, 2.3, 'nC'), (2.4, 2.45, None), (2.75, 2.12, 'fpkL'), (1.75, 2.45, None)):
        x, y = LP(a, b)
        pads.append((round(x), round(y) + DEPTH, fl))
    lawn_ok = lambda x, y: r0[y, x] > 1.12 and r0[min(HH - 1, y + 2), x] > 1.12
    tufts(g, rnd, 70, lawn_ok)
    dots(g, rnd, 16, lawn_ok, [('fwh', 'fwh'), ('fpkL', 'fpk'), ('fyeL', 'fye'), ('flaL', 'fla')])
    # stepping stones from the bench to the water
    for k, (a, b) in enumerate(((2.47, 3.62), (2.4, 3.42), (2.32, 3.22), (2.28, 3.03))):
        x, y = LP(a, b)
        x, y = round(x), round(y)
        for dx in range(-4, 5):
            for dy in range(-2, 2):
                if (dx / 4.5) ** 2 + ((dy + 0.5) / 2) ** 2 <= 1:
                    g.px(x + dx, y + dy, 'st1' if dy < 0 and dx < 2 else 'st2')
        for dx in range(-3, 4):
            g.px(x + dx, y + 2, 'st4')
        g.px(x - 4, y + 1, 'st3'); g.px(x + 4, y + 1, 'st4')
    curb(g)
    S = Shadow()
    sprites = []
    for (a, b, r, kind, sd) in ((3.4, 0.55, 12, 'green', 71), (0.5, 3.4, 11, 'mint', 72)):
        x, y = LP(a, b)
        L = Layer(a + b)
        tree(L, S, x, y, r, kind, sd)
        sprites.append(L)
    for (a, b, r, kind, sd, fl) in ((0.35, 0.6, 7, 'green', 73, [('fpk', 'fpkL')]), (0.62, 0.32, 5, 'dark', 74, None),
                                    (3.75, 1.3, 6, 'dark', 75, None), (0.2, 2.5, 6, 'green', 76, [('fla', 'flaL')]),
                                    (3.75, 3.6, 7, 'mint', 77, None), (1.7, 3.75, 6, 'green', 78, [('fye', 'fyeL')]),
                                    (2.05, 3.85, 4, 'dark', 79, None), (3.78, 2.55, 6, 'green', 80, [('fpk', 'fpkL')]),
                                    (0.95, 3.75, 5, 'dark', 84, None), (3.85, 0.2, 5, 'mint', 85, None)):
        x, y = LP(a, b)
        L = Layer(a + b)
        bush(L, x, y, r, kind, sd, 3, fl)
        bush_shadow(S, x, y, r)
        sprites.append(L)
    L = Layer(3.25 + 3.3)
    bench(L, S, 2.95, 3.28, 'a', 'pink', 0.48)
    sprites.append(L)
    L = Layer(1.45 + 0.62)
    x, y = LP(1.45, 0.62)
    lamp(L, S, x, y, 19)
    sprites.append(L)
    for (a, b, w, h, sd) in ((0.92, 2.25, 8, 6, 81), (0.98, 2.42, 5, 4, 82), (3.12, 1.62, 6, 5, 83)):
        L = Layer(a + b)
        x, y = LP(a, b)
        rock(L, S, x, y, w, h, sd)
        sprites.append(L)
    for (a, b, cols) in ((1.2, 3.05, ('fpk', 'fpkL', 'fpkD')), (3.3, 2.95, ('fla', 'flaL', 'flaD')), (0.9, 1.0, ('fye', 'fyeL', 'fyeD')),
                         (2.3, 0.7, ('fco', 'fcoL', 'fcoD')), (1.55, 3.3, ('fla', 'flaL', 'flaD')), (3.6, 1.65, ('fye', 'fyeL', 'fyeD')),
                         (0.45, 2.0, ('fco', 'fcoL', 'fcoD'))):
        L = Layer(a + b - 0.05)
        x, y = LP(a, b)
        flower_clump(L, x, y, cols, rnd, 6, 4)
        sprites.append(L)
    apply_shadow(g.c, S.m)
    return dict(g=g, sprites=sprites, water=water, pads=pads, r0=r0)


REEDS = [(0.88, 1.55), (1.08, 2.74), (2.92, 1.15), (3.2, 2.58), (2.2, 1.03)]


def reeds(f):
    """Clumps of reeds and cattails at the water's edge; their tips lean a pixel as a breeze goes by."""
    out = []
    for i, (a, b) in enumerate(REEDS):
        x, y = LP(a, b)
        x, y = round(x), round(y)
        L = Layer(a + b + 0.01)
        lean = 1 if ((f + i * 9) % 23) < 6 else 0
        for k, (dx, h, c, top) in enumerate(((-3, 9, 'leafd', None), (-1, 13, 'fM', 'wd2'), (1, 11, 'leaf', None),
                                             (3, 14, 'leafd', 'wd3'), (5, 8, 'fM', None), (0, 7, 'fL', None))):
            for z in range(h):
                xx = x + dx + (lean if z > h * 0.6 else 0) + (1 if z > h * 0.8 and k % 2 else 0)
                L.px(xx, y - z, c)
            if top:
                xx = x + dx + lean + (1 if k % 2 else 0)
                for z in range(h, h + 4):
                    L.px(xx, y - z, top); L.px(xx + 1, y - z, 'wd3' if top == 'wd2' else 'so3')
                L.px(xx, y - h - 4, c)
        L.outlined('fD')
        out.append(L)
    return out


HERON = (3.3, 1.86)


def heron(L, S, f):
    """A grey heron standing at the water's edge; every so often it lowers its head to the water and back."""
    x, y = LP(*HERON)
    x, y = round(x), round(y)
    S.ellipse(x + 3, y + 1, 4, 1.4)
    k = f % N
    down = 1 if (6 <= k < 10 or 27 <= k < 30) else 0
    body = ['..oooo..', '.oBBBBo.', 'oBBBDDDo', '.oBDDDoo', '..oooo..', '...oL...', '...oL...', '..ooLo..']
    L.sprite(x - 4, y, body, {'o': 'ol', 'B': 'bird0', 'D': 'bird1', 'L': 'pc2'})
    if not down:                                           # neck up, head with a yellow bill pointing left
        neck = [(-2, -8), (-2, -9), (-2, -10), (-3, -11), (-3, -12)]
        for dx, dy in neck:
            L.px(x + dx, y + dy, 'du1')
        for dx, dy, c in ((-3, -13, 'du0'), (-2, -13, 'du0'), (-4, -13, 'fye'), (-5, -13, 'fye'), (-6, -13, 'fyeD'), (-2, -14, 'm3'), (-1, -13, 'm3')):
            L.px(x + dx, y + dy, c)
    else:                                                  # neck down, bill to the water
        for dx, dy in ((-3, -7), (-4, -7), (-5, -6), (-5, -5)):
            L.px(x + dx, y + dy, 'du1')
        for dx, dy, c in ((-6, -5, 'du0'), (-6, -4, 'du0'), (-7, -3, 'fye'), (-7, -2, 'fyeD'), (-5, -4, 'm3')):
            L.px(x + dx, y + dy, c)
    L.outlined()


def duck(L, x, y, s, col=('du0', 'du1', 'du2'), small=False):
    """A duck seen from the side, gliding: s = 1 heading right, -1 left."""
    x, y = round(x), round(y)
    if small:                                            # a duckling: no black outline, or it reads as a bee
        rows = ['.HH..', 'bHHB.', '.BBBD', '..DD.']
        legend = {'H': 'chk', 'B': 'chk', 'D': 'chkD', 'b': 'bill'}
        L.sprite(x - 2, y, [r[::-1] for r in rows] if s > 0 else rows, legend)
        return
    rows = ['.ooo....', 'oHHHo...', 'oHHo.ooo', '.oHoBBBBo', '.oBBBBDDo', '..oooooo.']
    rows = [r.ljust(9, '.') for r in rows]
    if s > 0:
        rows = [r[::-1] for r in rows]
    L.sprite(x - 4, y, rows, {'o': 'ol', 'H': col[0], 'B': col[1], 'D': col[2]})
    hx = x + (3 if s > 0 else -4)
    L.px(hx + (1 if s > 0 else -1), y - 3, 'bill'); L.px(hx + (2 if s > 0 else -2), y - 3, 'billD')
    L.px(hx, y - 4, 'ol')


def duck_path(f, ph, ra, rb, ca=2.0, cb=2.0):
    t = 2 * math.pi * f / N + ph
    a, b = ca + ra * math.cos(t), cb + rb * math.sin(t)
    x, y = LP(a, b)
    x2, _ = LP(ca + ra * math.cos(t + 0.05), cb + rb * math.sin(t + 0.05))
    return x, y + DEPTH, 1 if x2 > x else -1


def pond(f):
    global POND
    if POND is None:
        POND = pond_scene()
    s = POND
    out = s['g'].c.copy()
    water = s['water']
    Wl = Layer()                                            # on the water: drifting glints, rings, pads, wakes
    for k in range(16):
        r = np.random.RandomState(100 + k)
        a, b = 2 + r.uniform(-0.95, 0.95), 2 + r.uniform(-0.6, 0.6)
        x, y = LP(a, b)
        x += ((f * r.uniform(0.3, 0.7) + r.uniform(0, 30)) % 30) - 15
        y += DEPTH
        if (f + r.randint(N)) % r.randint(7, 13) < 5:
            for dx, c in ((0, 'g2'), (1, 'g1'), (2, 'g1'), (3, 'g2')):
                xi, yi = int(x) + dx, int(y)
                if 0 <= xi < W and water[yi, xi] and NAME[int(out[yi, xi])] in ('g3', 'g4', 'g5', 'g2'):
                    Wl.px(xi, yi, c)
    # a fish jumps twice a loop, leaving rings
    for (fa, fb, start) in ((1.55, 2.15, 4), (2.45, 1.8, 25)):
        x, y = LP(fa, fb)
        y += DEPTH
        k = (f - start) % N
        if k < 6:                                           # the leap: a coral koi arcing out and back in
            t = k / 5
            fx, fy = x - 6 + 12 * t, y - 9 * 4 * t * (1 - t)
            ang = 1 if t < 0.5 else -1
            for dx, dy, c in ((0, 0, 'fco'), (1, 0, 'fco'), (-1, 0 + ang, 'fcoD'), (2, 0 - ang, 'fcoL'), (-2, ang, 'fcoD')):
                Wl.px(fx + dx, fy + dy, c)
            if k in (0, 5):
                for dx in (-2, -1, 1, 2):
                    Wl.px(x + (-6 if k == 0 else 6) + dx, y - 1, 'g0')
        if 5 <= k < 21:                                     # rings spreading from where it landed
            rr = 2 + (k - 5) * 1.3
            for i in range(int(rr * 4)):
                ang = 2 * math.pi * i / int(rr * 4)
                px_, py_ = x + 6 + rr * math.cos(ang), y + rr * 0.5 * math.sin(ang)
                if water[int(py_), int(px_)] and (i + k) % 5:
                    Wl.px(px_, py_, 'g2' if k < 14 else 'g3')
    for (x, y, fl) in s['pads']:                            # lily pads, bobbing a pixel now and then
        bob = 1 if ((f + x) % 17) < 4 else 0
        y += bob
        for dy in range(-2, 2):
            for dx in range(-4, 5):
                if (dx / 4.5) ** 2 + ((dy + 0.5) / 2) ** 2 <= 1 and not (dx in (1, 2) and dy == -2):
                    Wl.px(x + dx, y + dy, 'fL' if dy < 0 and dx < 0 else ('leaf' if dy < 1 else 'leafd'))
        Wl.px(x + 1, y - 1, 'g4')
        if fl:
            c2 = {'fpk': 'fpkL', 'fpkL': 'fwh', 'nC': 'nC2'}[fl]
            Wl.px(x - 2, y - 2, fl); Wl.px(x - 1, y - 2, c2); Wl.px(x - 1, y - 3, fl); Wl.px(x, y - 2, fl)
    # ducks: a mother with three ducklings in a line, and a drake on his own; their wakes
    ducks = []
    fams = [(0.0, 0.6, 0.4, False, 1), (-0.34, 0.6, 0.4, True, 1), (-0.58, 0.6, 0.4, True, 1), (-0.8, 0.6, 0.4, True, 1),
            (2.9, 0.34, 0.2, False, -1)]
    for (ph, ra, rb, small, way) in fams:
        x, y, sdir = duck_path(way * f, ph, ra, rb, 2.05, 1.95 if way > 0 else 2.1)
        aa, bb = ab(x, y - DEPTH)
        D = Layer(aa + bb)
        ducks.append(D)
        for k in range(1, 4):                               # a V of ripples behind
            wx = x - sdir * (4 + k * 3)
            for wy in (y - 1 + k // 2 + 1, y + 1 - k // 2 + 1):
                if water[int(wy), int(wx)]:
                    Wl.px(wx, wy, 'g2' if k < 3 else 'g3')
        duck(D, x, y, sdir, small=small)
    m = Wl.c > 0
    out[m & water] = Wl.c[m & water]
    Hn = Layer(sum(HERON))
    Sh = Shadow()
    heron(Hn, Sh, f)
    apply_shadow(out, Sh.m & ~water)
    sprites = list(s['sprites']) + reeds(f) + ducks + [Hn]
    out = paint(out, sprites, f)
    air = Layer()
    for k, (cx, cy, rx, ry, ph) in enumerate(((88, LT + 44, 10, 6, 0.0), (176, LT + 50, 9, 5, 1.7), (100, LT + 86, 8, 5, 3.1), (170, LT + 78, 10, 4, 4.4))):
        x, y = drift(f, N, cx, cy, rx, ry, 1, 2, ph)          # fireflies over the reeds: soft yellow, they shine at night
        if (f + k * 5) % 9 < 6:
            air.px(x, y, 'lit1')
            if (f + k * 5) % 9 < 3:
                air.px(x + 1, y, 'lit3')
    for (ph, (cx, cy, rx, ry)) in ((0.5, (150, LT + 56, 30, 10)), (3.3, (104, LT + 70, 24, 8))):    # dragonflies
        x, y = drift(f, N, cx, cy, rx, ry, 2, 3, ph)
        x, y = round(x), round(y)
        for dx in range(-2, 3):
            air.px(x + dx, y, 'nC' if dx < 2 else 'g5')
        wing = 'fwh' if f % 2 else 'g1'
        air.px(x - 1, y - 1, wing); air.px(x + 1, y - 1, wing)
        air.px(x - 1, y + 1, wing if f % 2 == 0 else 0); air.px(x + 1, y + 1, wing if f % 2 == 0 else 0)
    m = (air.c > 0) & DIAMOND
    out[m] = air.c[m]
    return out


POND = None

LOTS = {'park': park, 'garden': garden, 'plaza': plaza, 'pond': pond}


def render(name):
    fn = LOTS[name]
    frames = [finish(fn(f)) for f in range(N)]
    m0 = frames[0] > 0
    for k, fr in enumerate(frames):
        assert ((fr > 0) == m0).all(), (name, k, 'a frame changes the silhouette')
    return frames


if __name__ == '__main__':
    out_dir = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parents[2] / 'art' / 'out')
    names = sys.argv[2:] or list(LOTS)
    for name in names:
        frames = render(name)
        info = K.save('lot-' + name + '-new', frames, [DELAY] * N, out_dir)
        print(info)
