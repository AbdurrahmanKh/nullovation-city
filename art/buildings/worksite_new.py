"""Worksite, redrawn to sit beside the PixelLab buildings: a building under construction, for projects that are still
an idea. The same site: a finished ground floor, an open frame above it, a half-poured slab with rebar, scaffolding
across the front, a green safety net, a site cabin, stacked timber, cones on packed earth, and the tower crane behind.
Now with material: board-marked concrete with tie holes and a pour line, openings with depth, slab edges that catch
the light, a rebar mesh on the new slab, shoring props and a pallet of bricks on the open floor, round steel
scaffold tubes and grained planks with a ladder, a ribbed cabin with a lit window, a door and a step, a sand pile
with a shovel in it, a floodlight, cones with volume, and earth with sandy patches, pebbles and tyre tracks.
Motion, as before: the jib swings slowly on an uneven rhythm, its load sways behind, the warning lights blink and
welding sparks flicker in short bursts; and now a slow ripple runs along the safety net in the wind."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, plot, prism, composite, ramp, ID, NAME, HX, HY
from detail import (add_colors, hn, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, ab_at, cone,
                    cylinder, ellipse_mask, fixed_save, DARK)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked

N, DELAY, HEIGHT = 48, 250, 239
LIGHT = {3, 4, 19, 33, 34, 44}                          # the crane-top light: irregular blinks
SPARKS = {7: 4, 8: 6, 9: 3, 25: 5, 26: 2, 39: 6, 40: 4}   # frame: how many sparks
TAU = 2 * math.pi
A0, B0, A1, B1 = 1.3, 1.1, 2.9, 2.7

add_colors({
    'rust': '#B0674A', 'rustHi': '#D08A66',
    'sand0': '#DCC4A0', 'sand1': '#D4B68C', 'sand2': '#BF9C74', 'sand3': '#9E7D5B',
    'cabW0': '#FFFFFF', 'cabW1': '#EEE8F5', 'cabW2': '#D9D0E6', 'cabS0': '#C9BEDB', 'cabS1': '#B2A6C8', 'cabS2': '#978AB2',
    'brick0': '#F2A08A', 'brick1': '#D97F6B', 'brick2': '#B5614F',
    'cone0': '#FFB08A', 'cone1': '#EE7A3C', 'cone2': '#C85A26',
    'net0': '#C9EDD7', 'net1': '#9AD6B6', 'net2': '#6FB596', 'form0': '#D9B48E', 'form1': '#B98F6B',
})
CONC_LIT = ['white', 'l1', 'tile', 'l3']
CONC_SHADE = ['l3', 'l4', 'l5', 'l6']


def concrete(u, z, x, y, cols, z0=0):
    """Board-marked concrete: tie holes in a grid, a faint pour line every 13 px, a little grain."""
    if (u % 0.2) < 0.034 and abs((z - z0) % 6.5 - 3.2) < 0.5:
        return cols[2]
    if abs((z - z0) % 13 - 12.5) < 0.5:
        return cols[2]
    n = hn(x, y, 31)
    return cols[2] if n < 0.05 else (cols[0] if n > 0.985 else cols[1])


def opening(u, z, lit):
    """Unglazed openings every 0.42 tiles, with depth: the jamb's inner face on the side the light shows, the sill."""
    r = u % 0.42
    if not (0.1 <= r < 0.32 and 7 <= z < 20):
        return None
    if z < 8:
        return 'l2'                                        # the sill's top
    if lit and r < 0.135:
        return 'l5'                                        # the left jamb, its inner face in shade
    if not lit and r >= 0.285:
        return 'l3'                                        # the right jamb, its inner face lit
    if z >= 17:
        return 'inkS'
    return 'board' if z >= 11 else 'boardHi'


def level_one_left(a, z, x, y):
    if z < 2:
        return 'l4'
    o = opening(a - A0, z, True)
    return o or concrete(a, z, x, y, CONC_LIT)


def level_one_right(b, z, x, y):
    if z < 2:
        return 'l6'
    o = opening(B1 - b, z, False)
    return o or concrete(b, z, x, y, CONC_SHADE)


def slab_left(a, z, x, y, z0, z1):
    return 'white' if z >= z1 - 1 else ('l3' if z < z0 + 1 else 'l1')


def slab_right(b, z, x, y, z0, z1):
    return 'l2' if z >= z1 - 1 else ('l5' if z < z0 + 1 else 'l4')


def slab_top(a, b, x, y):
    n = hn(x, y, 41)
    return 'tile' if n < 0.08 else 'l1'


def column(L, cv, a, b, z0, z1, r=0.065):
    box(L, cv, a - r, b - r, a + r, b + r, z0, z1,
        lambda a_, z, x, y: 'white' if a_ < a - r + 0.03 else concrete(a_, z, x, y, CONC_LIT, z0),
        lambda b_, z, x, y: concrete(b_, z, x, y, CONC_SHADE, z0), 'l1')


def lattice(s, z, shade, x, y):
    """A crane mast: corner chords and diagonal bracing, open in between."""
    edge = (s % 0.2) < 0.035 or (s % 0.2) > 0.165
    k = (z * 0.9 + s * 60) % 14
    brace = k < 1.6 or abs(k - 7) < 0.8
    if edge or brace:
        return 'craneDk' if shade > 0.55 else ('crane' if shade > 0.15 else 'craneHi')
    return False


def ground(cv):
    """The plot as before (its ring of tiles, the outline, the slab), with the packed earth redrawn: sandy patches,
    pebbles lit on their top left, tyre tracks with treads, and the ring's tiles with a lit back edge."""
    g = plot(cv, ground='dirt', seed=9)
    P = cv.P
    w = 0.44
    jw = 1.0 / (2 * HY)
    keep = {ID[n] for n in ('ink', 'rim', 'l5', 'l7')}
    ys, xs = np.nonzero(g.c)
    surf = Layer(cv)
    surf.poly([P(0, 0), P(4, 0), P(4, 4), P(0, 4)], 'ink')
    for y, x in zip(ys, xs):
        if not surf.c[y, x]:
            continue                                         # the slab's sides
        c = NAME[int(g.c[y, x])]
        if c in ('rim',):
            continue
        a, b = ab_at(cv, x, y)
        if min(a, b, 4 - a, 4 - b) < w:                      # the ring
            if c in ('l5', 'l4'):
                continue
            # a lit back edge just below/right of each joint
            up = NAME.get(int(g.c[y - 1, x]))
            left = NAME.get(int(g.c[y, x - 1]))
            if up in ('l5', 'l4') or left in ('l5', 'l4'):
                g.px(x, y, 'tileHi')
            elif hn(x, y, 51) < 0.02:
                g.px(x, y, 'tileLo')
            continue
        if min(a, b, 4 - a, 4 - b) < w + jw * 1.2:
            continue                                         # the ring's inner edge, as plot drew it
        if min(a, b, 4 - a, 4 - b) < w + jw * 3.5:
            g.px(x, y, 'dirtDk')                             # the earth sits a step down
            continue
        n = hn(x // 7, y // 3, 61)
        col = 'sand1' if n < 0.12 else ('dirtHi' if n < 0.3 else 'dirt')
        m = hn(x, y, 62)
        if m < 0.012:
            col = 'dirtDk'
        elif m > 0.992:
            col = 'gravel'
        g.px(x, y, col)
    rnd = np.random.RandomState(14)
    for _ in range(30):                                      # pebbles, lit on their top left
        a, b = rnd.uniform(w + 0.15, 4 - w - 0.12, 2)
        x, y = P(a, b)
        x, y = int(x), int(y)
        g.px(x, y, 'dirtDk'); g.px(x + 1, y, 'dirtDk'); g.px(x, y - 1, 'gravel')
    for off in (0.0, 0.16):                                  # tyre tracks sweeping in from the front, with treads
        for k in range(220):
            t = k / 219
            a = 1.0 + 1.9 * t + off * 0.3
            b = 3.5 - 1.2 * t * t + off
            if min(a, b, 4 - a, 4 - b) < w + 0.1:
                continue
            x, y = P(a, b)
            g.px(x, y, 'dirtDk'); g.px(x + 1, y, 'woodDk' if k % 3 == 0 else 'dirtDk'); g.px(x, y - 1, 'dirt')
    return g


def sand_pile(Sd, g, cv):
    """A sand pile, lit on its left, with a shovel stuck in it."""
    P = cv.P
    x, y = P(3.28, 2.3)
    x, y = round(x), round(y)
    darken(g, ellipse_mask(cv, x + 6, y + 1, 15, 5))

    def col(th, s, xx, yy):
        light = math.cos(th - 2.5)
        n = hn(xx, yy, 71)
        base = 'sand0' if light > 0.55 else ('sand1' if light > -0.1 else ('sand2' if light > -0.7 else 'sand3'))
        if n < 0.08:
            return {'sand0': 'sand1', 'sand1': 'sand2', 'sand2': 'sand3', 'sand3': 'sand3'}[base]
        if n > 0.96:
            return 'sand0'
        return base
    cone(Sd, x + 0.5, y - 1, 15, 11, col, ry=6, smax=lambda th: 1.0 + 0.05 * math.sin(th * 5))
    Sd.outlined()
    Sv = Layer(cv)                                           # the shovel stuck in it: a two-tone handle and a grip
    for k in range(13):
        xx, yy = x + 3 + k // 2, y - 10 - k
        Sv.px(xx, yy, 'dirtHi'); Sv.px(xx + 1, yy, 'woodDk')
    for dx in range(-1, 3):
        Sv.px(x + 9 + dx, y - 23, 'woodDk' if dx else 'wood')
    Sv.outlined()
    for (dx, dy) in ((1, -9), (2, -9), (3, -9), (1, -8), (2, -8)):
        Sv.px(x + dx, y + dy, 'lsteel' if dx < 3 else 'steel')
    Sd.c[Sv.c > 0] = Sv.c[Sv.c > 0]


def cabin(Cb, cv, g):
    """The site cabin: ribbed walls, a pink band, a lit window, a door with a step, a light on its roof."""
    a0, b0, a1, b1, h = 0.6, 2.95, 1.38, 3.45, 20
    darken(g, shadow_mask(cv, cast(cv, rect(a0, b0, a1, b1), h)))

    def left(a, z, x, y):
        if z >= h - 3:
            return 'pink' if z < h - 1 else 'flowerHi'
        if 0.75 <= a < 0.98 and 8 <= z < 15:                 # the window, lit warm
            if a < 0.775 or z >= 14:
                return 'cabW0'
            if a >= 0.955 or z < 9:
                return 'cabS1'
            return 'litC' if (a - 0.775) * 30 - (z - 9) > 2 else 'butter'
        if 1.08 <= a < 1.28 and z < 15:                      # the door
            if a < 1.1 or z >= 14:
                return 'cabW0'
            if 1.22 <= a < 1.24 and 6 <= z < 8:
                return 'gold'
            return 'teal' if a < 1.2 else 'dteal'
        if z < 1:
            return 'cabS2'
        return 'cabW2' if ((a - a0) % 0.1) < 0.035 else 'cabW1'

    def right(b, z, x, y):
        if z >= h - 3:
            return 'rose'
        if 3.1 <= b < 3.28 and 8 <= z < 14:
            return 'cabS0' if (b < 3.12 or z >= 13) else ('butter' if z < 11 else 'litC')
        if z < 1:
            return 'l7'
        return 'cabS1' if ((b1 - b) % 0.1) < 0.035 else 'cabS0'
    box(Cb, cv, a0, b0, a1, b1, 0, h, left, right, lambda a, b, x, y: 'l3' if (a < a0 + 0.04 or b < b0 + 0.04) else ('l2' if a > a1 - 0.04 or b > b1 - 0.04 else 'l4'))
    box(Cb, cv, 1.05, b1, 1.3, b1 + 0.12, 0, 2, 'l3', 'l5', 'l2')   # the step
    box(Cb, cv, 0.75, 3.05, 0.95, 3.25, h, h + 4, 'l3', 'l5', 'l2')  # a small unit on the roof
    Cb.outlined()


def timber(St, cv, g):
    darken(g, shadow_mask(cv, cast(cv, rect(2.95, 3.0, 3.42, 3.36), 15)))
    for layer, z in enumerate((0, 5, 10)):
        off = 0.04 * layer
        a0, b0, a1, b1 = 2.95 + off, 3.0 + off, 3.42 - off, 3.36 - off
        box(St, cv, a0, b0, a1, b1, z, z + 5,
            lambda a, zz, x, y, z=z: 'woodDk' if zz < z + 1 else ('dirtHi' if zz >= z + 4 else ('wood' if hn(x, y, 81) < 0.15 else 'dirtHi')),
            lambda b, zz, x, y, z=z, b1=b1: 'woodDk' if (b1 - b) % 0.12 < 0.03 or zz < z + 1 else ('dirt' if abs(zz - z - 2.5) < 1 and (b1 - b) % 0.12 > 0.06 else 'wood'),
            lambda a, b, x, y: 'sand0' if (a - 2.95) % 0.1 < 0.07 else 'sand2')
    St.outlined()


def cones(Co, cv):
    P = cv.P
    for (a, b) in ((1.72, 3.32), (2.08, 3.4)):
        x, y = P(a, b)
        x, y = round(x), round(y)
        box(Co, cv, a - 0.09, b - 0.09, a + 0.09, b + 0.09, 0, 2, 'cone1', 'cone2', 'cone1')

        def col(th, s, xx, yy):
            light = math.cos(th - 2.4)
            if 0.45 < s < 0.68:
                return 'cabW0' if light > -0.2 else 'cabS1'
            return 'cone0' if light > 0.5 else ('cone1' if light > -0.4 else 'cone2')
        cone(Co, x + 0.5, y - 2, 4.5, 10, col, ry=2.2)
    Co.outlined()


def floodlight(Fl, cv, f):
    """A floodlight on a pole by the cabin, lit warm; at night the site has a light of its own."""
    P = cv.P
    x, y = P(0.75, 2.62)
    x, y = round(x), round(y)
    for z in range(0, 44):
        Fl.px(x, y - z, 'l3'); Fl.px(x + 1, y - z, 'l6')
    Fl.px(x - 1, y - 44, 'l5'); Fl.px(x + 2, y - 44, 'l5')
    for dx in range(-3, 5):                                  # the lamp head, angled to the site
        for dy in range(0, 4):
            yy = y - 49 + dy + (dx + 3) // 3
            Fl.px(x + dx, yy, 'l6' if dy == 0 else ('litC' if dx < 1 else 'butter'))
    Fl.outlined()


def static_parts():
    cv = Canvas(390)
    P = cv.P
    g = ground(cv)
    darken(g, shadow_mask(cv, cast(cv, rect(A0, B0, A1, B1), 70, k=0.008)))
    Sd = Layer(cv)
    sand_pile(Sd, g, cv)

    M = Layer(cv)                                           # the crane's foot and mast, behind the building on the right
    ma, mb, top = 3.4, 0.95, 152
    darken(g, shadow_mask(cv, cast(cv, rect(ma - 0.2, mb - 0.2, ma + 0.2, mb + 0.2), 7)))
    box(M, cv, ma - 0.2, mb - 0.2, ma + 0.2, mb + 0.2, 0, 7,
        lambda a, z, x, y: 'white' if z >= 6 else concrete(a, z, x, y, CONC_LIT),
        lambda b, z, x, y: 'l3' if z >= 6 else concrete(b, z, x, y, CONC_SHADE),
        lambda a, b, x, y: 'steel' if (abs(a - ma) > 0.13 and abs(b - mb) > 0.13) else 'l1')
    prism(cv, M, [(ma + 0.1, mb - 0.1), (ma + 0.1, mb + 0.1), (ma - 0.1, mb + 0.1), (ma - 0.1, mb - 0.1)], 7, top, facade=lattice, roof=None)
    M.outlined()

    B = Layer(cv)                                           # the building
    box(B, cv, A0, B0, A1, B1, 0, 26, level_one_left, level_one_right, 'l1')
    box(B, cv, A0 - 0.05, B0 - 0.05, A1 + 0.05, B1 + 0.05, 26, 29,
        lambda a, z, x, y: slab_left(a, z, x, y, 26, 29), lambda b, z, x, y: slab_right(b, z, x, y, 26, 29), slab_top)
    B.outlined()
    Fp = Layer(cv)                                          # on the open floor: shoring props and a pallet of bricks
    for a in (1.62, 2.02, 2.42):
        for b in (1.5, 1.9):
            x0, y0 = P(a, b, 29)
            x1, y1 = P(a, b, 52)
            Fp.line(x0, y0, x1, y1, 'wood')
    box(Fp, cv, 1.75, 2.2, 2.15, 2.5, 29, 30, 'woodDk', 'woodDk', 'wood')
    box(Fp, cv, 1.78, 2.23, 2.12, 2.47, 30, 38,
        lambda a, z, x, y: 'brick2' if int(z) % 3 == 0 else ('brick0' if int((a - 1.78) / 0.07 + (int(z) // 3) * 0.5) % 2 == 0 else 'brick1'),
        lambda b, z, x, y: 'brick2', lambda a, b, x, y: 'brick0' if int((a - 1.78) / 0.07) % 2 == 0 else 'brick1')
    Fp.outlined()
    B2 = Layer(cv)
    cols = [(1.35, 1.15), (2.1, 1.15), (2.85, 1.15), (1.35, 1.9), (2.85, 1.9), (1.35, 2.65), (2.1, 2.65), (2.85, 2.65)]
    for (a, b) in sorted(cols, key=lambda c: c[0] + c[1]):
        column(B2, cv, a, b, 29, 52)
    box(B2, cv, A0 - 0.05, B0 - 0.05, A1 + 0.05, 1.98, 52, 55,
        lambda a, z, x, y: slab_left(a, z, x, y, 52, 55) if a < 2.05 else ('form0' if z >= 54 else 'form1'),
        lambda b, z, x, y: slab_right(b, z, x, y, 52, 55), half_poured)
    for (a, b) in sorted([(1.35, 1.15), (2.1, 1.15), (2.85, 1.15), (2.85, 1.9)], key=lambda c: c[0] + c[1]):
        column(B2, cv, a, b, 55, 70)
    B2.outlined()
    R = Layer(cv)                                           # rebar sticking up out of the columns
    for (a, b) in [(1.35, 1.15), (2.1, 1.15), (2.85, 1.15), (2.85, 1.9), (1.35, 1.9)]:
        zb = 70 if (a, b) != (1.35, 1.9) else 55
        for dx in (-2, 2):
            x, y = P(a, b, zb)
            R.line(x + dx, y, x + dx + (1 if dx > 0 else -1), y - 9, 'rust')
            R.px(x + dx + (1 if dx > 0 else -1), y - 9, 'rustHi')

    S = Layer(cv)                                           # scaffolding across the front: round tubes, planks, a ladder
    sb = B1 + 0.12
    for k in range(6):
        a = 1.28 + k * 0.33
        x0, y0 = P(a, sb, 0); x1, y1 = P(a, sb, 60)
        S.line(x0, y0, x1, y1, 'lsteel'); S.line(x0 + 1, y0, x1 + 1, y1, 'steel')
        bx, by = P(a, sb)
        S.px(bx - 1, by, 'l5'); S.px(bx + 2, by, 'l5')
    for z in (14, 28, 42, 56):
        xa, ya = P(1.28, sb, z); xb, yb = P(2.93, sb, z)
        S.line(xa, ya, xb, yb, 'lsteel'); S.line(xa, ya + 1, xb, yb + 1, 'steel')
    for z in (28, 42):
        box(S, cv, 1.28, sb - 0.1, 2.93, sb + 0.06, z, z + 2,
            lambda a, zz, x, y: 'woodDk' if (a - 1.28) % 0.41 < 0.03 else ('dirtHi' if zz >= z + 1 else 'wood'),
            'woodDk', lambda a, b, x, y: 'woodDk' if (a - 1.28) % 0.41 < 0.03 else ('sand0' if b > sb + 0.02 else ('dirtHi' if hn(x, y, 91) > 0.2 else 'wood')))
    for k in range(5):                                      # cross bracing
        a = 1.28 + k * 0.33
        xa, ya = P(a, sb, 14 + (k % 2) * 14); xb, yb = P(a + 0.33, sb, 28 + (k % 2) * 14)
        S.line(xa, ya, xb, yb, 'l5')
    for z in range(1, 44, 3):                               # a ladder up the right end
        xa, ya = P(2.72, sb + 0.02, z); xb, yb = P(2.84, sb + 0.02, z)
        S.line(xa, ya, xb, yb, 'l4')
    xa, ya = P(2.72, sb + 0.02, 0); xb, yb = P(2.72, sb + 0.02, 44)
    S.line(xa, ya, xb, yb, 'l3')
    xa, ya = P(2.84, sb + 0.02, 0); xb, yb = P(2.84, sb + 0.02, 44)
    S.line(xa, ya, xb, yb, 'l5')
    S.outlined()
    Cb = Layer(cv)
    cabin(Cb, cv, g)
    St = Layer(cv)
    timber(St, cv, g)
    Co = Layer(cv)
    cones(Co, cv)
    for (a, b) in ((1.72, 3.32), (2.08, 3.4)):
        x, y = P(a, b)
        darken(g, ellipse_mask(cv, x + 4, y, 5, 2))
    return cv, g, Sd, M, B, Fp, B2, R, S, Cb, St, Co


def half_poured(a, b, x, y):
    """The new slab, half poured: smooth wet concrete on the left, rebar mesh over the formwork on the right."""
    if a < 2.05:
        if a > 1.99:
            return 'l3'                                     # the wet edge of the pour
        return 'l2' if hn(x, y, 43) < 0.1 else 'l1'
    ra, rb = (a - A0) % 0.16, (b - B0) % 0.16
    if ra < 0.03 or rb < 0.03:
        return 'rust' if (ra < 0.03) != (rb < 0.03) else 'rustHi'
    return 'form0' if int((b - B0) / 0.08) % 2 else 'form1'


def net(b, z, x, y, f):
    """The safety net: mint mesh, a grid every 3 px, see-through between; a slow ripple runs along it."""
    ripple = math.sin((b - 1.2) * 9 - TAU * f / N * 2) * (0.6 + 0.4 * math.sin(TAU * f / N))
    zz = z + ripple * math.sin(math.pi * (z - 30) / 22) * 1.2
    gx = int(x) % 3 == 0
    gy = int(zz) % 3 == 0
    if gx and gy:
        return 'net2'
    if gx or gy:
        return 'net1'
    return 'net0' if (int(x) + int(zz)) % 2 == 0 else None


def frame(f, parts):
    cv, g, Sd, M, B, Fp, B2, R, S, Cb, St, Co = parts
    P = cv.P
    rnd = np.random.RandomState(100 + f)
    a1 = A1
    Nn = Layer(cv)                                          # the mint safety net: a grid you can see through, stirring in the wind
    gust = 0.5 + 0.5 * math.sin(TAU * f / N * 2)
    wall_a(Nn, cv, a1 + 0.1, 1.2, 2.6, 30, 52, lambda b, z, x, y: net(b, z, x, y, f))
    for z in (30, 51):                                      # the ropes along its top and bottom
        xa, ya = P(a1 + 0.1, 1.2, z); xb, yb = P(a1 + 0.1, 2.6, z)
        Nn.line(xa, ya, xb, yb, 'net2')

    # the crane's top: jib swinging slowly on an uneven rhythm, counter-jib, ties, trolley, and a swaying load
    K = Layer(cv)
    ma, mb, top = 3.4, 0.95, 152
    base = math.atan2(0.95, -1.3)
    th = base + math.radians(8) * math.sin(2 * math.pi * f / N) + math.radians(2.5) * math.sin(4 * math.pi * f / N + 1.1)
    ca, sa = math.cos(th), math.sin(th)
    jz = top + 4
    tip = (ma + 2.3 * ca, mb + 2.3 * sa)
    tail = (ma - 0.75 * ca, mb - 0.75 * sa)
    box(K, cv, ma - 0.13, mb - 0.13, ma + 0.13, mb + 0.13, top, top + 8,
        lambda a, z, x, y: 'craneHi' if z >= top + 7 else 'crane', lambda b, z, x, y: 'craneDk', 'crane')
    box(K, cv, ma + 0.02, mb + 0.1, ma + 0.2, mb + 0.26, top, top + 9,    # the cab, glass on its front
        lambda a, z, x, y: ('g1' if a < ma + 0.07 else 'g3') if top + 3 < z < top + 8 else 'crane',
        lambda b, z, x, y: 'g5' if top + 3 < z < top + 8 else 'craneDk', 'craneHi')
    K.outlined()
    J = Layer(cv)                                           # thin lattice lines: no outline, so the swing stays calm
    steps = 70
    for i in range(steps):                                  # the jib: two chords with a zigzag between them
        t0, t1 = i / steps, (i + 1) / steps
        a_0, b_0 = ma + (tip[0] - ma) * t0, mb + (tip[1] - mb) * t0
        a_1, b_1 = ma + (tip[0] - ma) * t1, mb + (tip[1] - mb) * t1
        xa, ya = P(a_0, b_0, jz + 5); xb, yb = P(a_1, b_1, jz + 5)
        J.line(xa, ya, xb, yb, 'craneHi')
        xa, ya = P(a_0, b_0, jz); xb, yb = P(a_1, b_1, jz)
        J.line(xa, ya, xb, yb, 'craneDk')
        if i % 6 == 0:
            xc, yc = P(a_0, b_0, jz + (5 if (i // 6) % 2 else 0)); xd, yd = P(a_1 + (tip[0] - ma) * 5 / steps, b_1 + (tip[1] - mb) * 5 / steps, jz + (0 if (i // 6) % 2 else 5))
            J.line(xc, yc, xd, yd, 'crane')
    xa, ya = P(ma, mb, jz + 2); xb, yb = P(*tail, jz + 2)   # counter-jib and its counterweight
    J.line(xa, ya, xb, yb, 'craneDk'); J.line(xa, ya - 2, xb, yb - 2, 'crane')
    W = Layer(cv)
    wx, wy = P(*tail, jz)
    for dy in range(-6, 3):                                 # concrete blocks, lit on the left
        for dx in range(-5, 6):
            c = 'l2' if dx < 0 else 'l4'
            if dy in (-3, 0):
                c = 'l5' if dx < 0 else 'l6'
            if dy == -6:
                c = 'l1'
            W.px(wx + dx, wy + dy, c)
    px_, py_ = P(ma, mb, top + 24)                          # the peak, with ties out to both ends
    J.line(px_, py_, *P(ma, mb, top + 8), 'crane')
    J.line(px_, py_, *P(tip[0] * 0.55 + ma * 0.45, tip[1] * 0.55 + mb * 0.45, jz + 5), 'craneDk')
    J.line(px_, py_, *P(*tail, jz + 3), 'craneDk')
    tr = (ma + (tip[0] - ma) * 0.62, mb + (tip[1] - mb) * 0.62)
    sway = round(1.2 * math.sin(2 * math.pi * f / N - 0.9))
    tx, ty = P(*tr, jz)
    for dx in (-2, -1, 0, 1, 2):                            # the trolley
        J.px(tx + dx, ty + 1, 'steel'); J.px(tx + dx, ty + 2, 'l8')
    lx, ly = P(*tr, 96)
    J.line(tx, ty + 2, lx + sway, ly - 4, 'l6')
    for (dx, dy) in ((-1, -4), (0, -4), (1, -4), (-1, -3), (0, -3), (1, -3), (0, -2)):   # the hook block, striped
        W.px(lx + sway + dx, ly + dy, 'crane' if dy != -3 else 'inkS')
    W.line(lx + sway, ly - 1, lx + sway - 7, ly + 1, 'l6'); W.line(lx + sway, ly - 1, lx + sway + 7, ly + 1, 'l6')
    for dy in range(0, 5):                                  # the load: a bundle of beams, lit on top
        for dx in range(-9, 10):
            c = ('l1' if dy == 0 else ('steel' if dy % 2 == 0 else 'l5'))
            if dx in (-9, 9) and dy % 2 == 1:
                c = 'l8'
            W.px(lx + sway + dx, ly + dy + 1, c)
    W.px(lx + sway, ly, 'ink')
    W.outlined()

    # the light on the peak, and welding sparks on the top floor
    Lt = Layer(cv)
    on = f in LIGHT
    for dx, dy in ((0, -1), (1, -1), (0, -2), (1, -2)):
        Lt.px(px_ + dx, py_ + dy, 'neonP' if on else 'p5')
    Sp = Layer(cv)
    if f in SPARKS:
        sx, sy = P(2.1, 1.15, 63)
        for _ in range(SPARKS[f]):
            Sp.px(sx + rnd.randint(-5, 6), sy + rnd.randint(-5, 3), rnd.choice(['lit0', 'white', 'lit1']))
        Sp.px(sx, sy, 'white'); Sp.px(sx + 1, sy, 'lit0')
    Wl = Layer(cv)                                          # red warning lights on the mast top and the jib tip, blinking slowly
    if f % 16 < 3:
        for (pa, pb, pz) in ((ma, mb, top + 10), (tip[0], tip[1], jz + 1)):
            x, y = P(pa, pb, pz)
            for dx, dy in ((0, 0), (1, 0), (0, -1), (1, -1)):
                Wl.px(x + dx, y + dy, 'neonP')
    Fl = Layer(cv)
    floodlight(Fl, cv, f)
    return cv, composite(cv, [g, M, B, Fp, B2, R, Nn, Sd, Fl, S, Cb, St, Co, J, K, W, Lt, Sp, Wl])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('worksite-new', parts[0], frames, [DELAY] * N, out, HEIGHT))   # the jib swings over open sky
