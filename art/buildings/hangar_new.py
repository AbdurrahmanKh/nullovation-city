"""Hangar, redrawn to sit beside the PixelLab buildings. The same hangar: the peach-and-coral vault with a skylight
strip along its crown and ribs across it, windows down its right wall, the pale arched front with its coral-framed
bay door glowing at the foot, a round window and a warning light over it, the asphalt apron with its dashes and the
chevron lights running toward the bay, and the little tug hovering back and forth, on the original plot.
Now with material: a metal vault shaded round its curve from a peach highlight to deep coral, standing seams and
raised ribs that catch the light, a glazed skylight strip in white frames with reflections, a coral lip round the
arch, white cladding with seams on a lilac footing, a slatted door recessed in its frame with the cyan light spilling
from under it onto the ground, framed side windows with sills, a textured apron with a curb, and a windsock.
Motion: the tug glides out and back over its cyan glow, bobbing, its beacon blinking; the chevrons run toward the
bay; the windsock swells and sags in uneven gusts; the warning light blinks and the side windows light now and then."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, HX, HY
from shapes import vault
from detail import (add_colors, hn, para, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, rich_lot,
                    cylinder, ellipse_mask, pane, ab_at, fixed_save, DARK)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
N, DELAY, HEIGHT = 40, 150, 146
A0, A1, B0, B1, ZW, R = 0.75, 3.25, 0.7, 3.0, 21, 32.5   # the original's footprint, wall height and vault rise
AC, RA = (A0 + A1) / 2, (A1 - A0) / 2
TAU = 2 * math.pi
RIBS = [B0 + k * (B1 - B0) / 6 for k in range(1, 6)]
rnd = np.random.RandomState(5)
SIDE_LIT = [{(s + j) % N for s in [rnd.randint(N)] for j in range(rnd.randint(5, 14))} if rnd.rand() < 0.7 else set()
            for _ in range(4)]

add_colors({
    'vA': '#FFE8DE', 'vB': '#FFD3CF', 'vC': '#FFBDA6', 'vD': '#FBA987', 'vE': '#F29A74', 'vF': '#DE8262',
    'vG': '#C26A50', 'vH': '#9C5241',
    'wW0': '#FFFFFF', 'wW1': '#F3EFF8', 'wW2': '#E3DCEC', 'wW3': '#CFC6DE',
    'wS0': '#D9D1E6', 'wS1': '#C6BCD8', 'wS2': '#B1A6C8', 'wS3': '#968AB0',
    'asph0': '#A39EB6', 'asph1': '#908BA5', 'asph2': '#7F7996', 'asph3': '#6B6584',
    'sock0': '#FFB08A', 'sock1': '#EE7A3C', 'sock2': '#C85A26',
})
VAULT = ['vA', 'vB', 'vC', 'vD', 'vE', 'vF', 'vG', 'vH']
STEP = {c: VAULT[min(i + 1, len(VAULT) - 1)] for i, c in enumerate(VAULT)}     # one step darker
UP = {c: VAULT[max(i - 1, 0)] for i, c in enumerate(VAULT)}                     # one step lighter
LIGHT3 = (-0.35, 0.55, 0.76)


def zf(a):
    return ZW + R * math.sqrt(max(0.0, 1 - ((a - AC) / RA) ** 2))


def vault_color(n, p, x, y):
    """The vault, shaded round its curve; standing seams, raised ribs lit on their front, a skylight strip along
    the crown in white frames."""
    a, b, z = p
    s = (a - AC) / RA
    nz = math.sqrt(max(0.0, 1 - s * s))
    d = (-0.35 * s + 0.76 * nz)                        # how much the surface faces the light, -0.35 .. 0.84
    t = (0.9 - d) / 1.25 + 0.12
    i = int(min(max(t, 0), 0.999) * 7.0)
    frac = t * 7.0 - i
    col = VAULT[min(i + (1 if 0.42 < frac < 0.58 and (x + y) % 2 == 0 else 0) + (1 if frac >= 0.58 else 0), 7)]
    if hn(x, y, 3) < 0.015:
        col = STEP[col]                                # a little weathering
    if abs(s) < 0.15 and B0 + 0.1 < b < B1 - 0.08:     # the skylight strip
        k = (b - B0 - 0.1) / ((B1 - B0 - 0.18) / 6)
        r = k - math.floor(k)
        if abs(s) > 0.115 or r < 0.1:
            return 'wW0' if (s < 0 or r < 0.1) else 'wS1'            # its frame, lit on the left
        if s > 0.085:
            return 'g5'                                              # the frame's shadow inside
        tt = r * 6 - (s + 0.15) * 14
        if -2.2 < tt < -0.8:
            return 'g0'
        if -3.4 < tt < -2.9:
            return 'g1'
        return 'g2' if s < 0 else 'g3'
    for rb in RIBS:                                    # raised ribs: a lit front, a shadow behind
        db = b - rb
        if 0 <= db < 0.04:
            return UP[UP[col]] if s < 0.5 else UP[col]
        if -0.035 <= db < 0:
            return STEP[col]
    bb = (b - B0) % ((B1 - B0) / 12)
    if bb < 0.025:
        return STEP[col]                               # the standing seams between them
    if abs(z - ZW) < 1.2 and s > 0.9:
        return 'vH'
    return col


def front(a, z, x, y):
    """The pale arched front: white cladding with seams, a coral lip round the arch, a lilac footing."""
    top = zf(a)
    if z > top + 0.5:
        return None
    if z >= ZW:
        q = math.hypot((a - AC) / RA, (z - ZW) / R)
    else:
        q = abs(a - AC) / RA
    if q > 0.915:                                      # the lip: lit on its upper left, deep on the right
        if q > 0.975:
            return 'vB' if a < AC - 0.3 else ('vC' if a < AC + 0.4 else 'vE')
        return 'vD' if a < AC else ('vE' if a < AC + 0.5 else 'vF')
    if q > 0.89:
        return 'wS2'                                   # the lip's short shadow on the wall
    if z < 3:
        return 'slabK' if z >= 2 else ('slabShade' if z >= 1 else 'l5')
    u = (a - A0) % 0.21
    if u < 0.012:
        return 'wW3'
    if u < 0.035:
        return 'wW0'
    return 'wW1' if hn(x, y, 5) > 0.03 else 'wW2'


def bay(a, z, x, y, f):
    """The bay door recessed in its coral frame: the left jamb's inner face, slats catching the light, the head's
    shadow on them, and the cyan light spilling from under the door."""
    if not (1.15 <= a < 2.85 and z < 35):
        return None
    if a < 1.2 or a >= 2.8 or z >= 33:                 # the frame
        if z >= 34 or a < 1.17:
            return 'vC'
        return 'vF' if a >= 2.82 else 'vE'
    if a < 1.25:
        return 'vG'                                    # the left jamb's inner face
    if z < 3:                                          # the light under the door
        return 'neonC' if z < 1.5 else 'g1'
    if z >= 30:
        return 'wS3' if z >= 31.5 else 'wS2'           # the head's shadow
    r = (z - 3) % 4
    if r < 1:
        return 'asph2' if a < 1.28 else 'wS2'
    if r < 2:
        return 'wW1' if a > 1.28 else 'wS0'
    if 1.95 <= a < 2.05 and 4 <= z < 7:
        return 'asph3'                                 # the handle
    return 'wW3' if a > 1.28 else 'wS1'


def porthole(a, z, x, y):
    """The round window over the door: a coral ring lit on its top left, teal glass with a reflection."""
    du, dz = (a - 2.0) * HX * 0.95, z - 45
    d = math.hypot(du, dz * 1.05)
    if d >= 5.6:
        return None
    if d >= 3.9:
        return 'vC' if du + dz * 0.5 < -1 else ('vE' if du - dz < 3 else 'vG')
    if -1.5 < du + dz < 0.3 and dz > -2:
        return 'g0'
    return 'g3' if dz > 0 else 'g4'


def side_wall(b, z, x, y, f):
    """The right wall, in shade: cladding with seams, a footing, four framed windows lit now and then."""
    if z < 3:
        return 'slabShade' if z >= 2 else ('l5' if z >= 1 else 'l6')
    if z >= ZW - 1:
        return 'wS3'                                   # the vault's eave shadow
    for k in range(4):
        b0 = B0 + 0.3 + k * 0.5
        u0 = B1 - (b0 + 0.3)
        c = pane(B1 - b, z, u0, u0 + 0.3, 7, 16, ('wS0', 'wS3', 'wS1'), on=f in SIDE_LIT[k], lit=False)
        if c:
            return c
    u = (B1 - b) % 0.21
    if u < 0.012:
        return 'wS3'
    if u < 0.035:
        return 'wS0'
    return 'wS1' if hn(x, y, 6) > 0.03 else 'wS2'


def apron(a, b, x, y):
    """The asphalt apron in front of the bay: a curb, a little grain, worn tyre marks, the white dashes, and the
    housings of the chevron lights."""
    if not (0.9 <= a < 3.1 and 3.15 <= b < 3.95):
        return None
    if b < 3.185:
        return 'asph3'                                 # the back curb's shadow
    if a < 0.93 or a >= 3.07 or b >= 3.92:
        return 'asph0' if b >= 3.92 else 'asph2'
    for k in range(4):                                 # the dashes
        aa = 1.1 + k * 0.5
        if aa <= a < aa + 0.25 and 3.5 <= b < 3.58:
            return 'wW1' if b < 3.555 else 'wS1'
    if abs(b - 3.3 - 0.07 * math.sin(a * 3)) < 0.03 and 1.3 < a < 2.9:
        return 'asph2'                                 # worn tyre marks
    if abs(b - 3.4 - 0.07 * math.sin(a * 3 + 0.5)) < 0.025 and 1.3 < a < 2.9:
        return 'asph2'
    n = hn(x, y, 21)
    return 'asph0' if n < 0.06 else ('asph2' if n > 0.93 else 'asph1')


def chevrons(Cv, cv, f):
    """Six chevrons in the apron pointing to the bay, two lit at a time, running toward it."""
    P = cv.P
    lead = (f // 3) % 6
    for k in range(6):
        b = 3.9 - k * 0.12
        on = k == lead or k == (lead + 1) % 6
        tail = k == (lead + 5) % 6
        tx, ty = P(2.0, b - 0.075)
        for side in (-1, 1):                            # each arm a stroke two pixels thick, out to the tip
            ex, ey = P(2.0 + side * 0.17, b)
            Cv.line(ex, ey, tx, ty, ('neonC' if on else ('cyanDim' if tail else 'asph3')))
            Cv.line(ex, ey + 1, tx, ty + 1, ('g2' if on else ('g6' if tail else 'asph3')))
        Cv.px(tx, ty, 'g1' if on else ('cyanDim' if tail else 'asph3'))


def tug(Tg, g, cv, f):
    """The little tug, hovering out and back on a cyan glow: a white body with a coral band, a dark cab glass on its
    front, a headlight, a beacon blinking on its roof; its shadow on the apron."""
    P = cv.P
    u = 0.5 - 0.5 * math.cos(TAU * f / N)
    ca = 1.3 + u * 1.3
    b0, b1 = 3.35, 3.65
    hov = 3 + round(0.7 * math.sin(TAU * f / N * 3 + 0.4))
    x, y = P(ca + 0.22, 3.5)
    darken(g, ellipse_mask(cv, x + 3, y + 1, 11, 4), dict(DARK, asph0='asph1', asph1='asph2', asph2='asph3'))
    for (a, b) in ((ca + 0.08, 3.62), (ca + 0.38, 3.62), (ca + 0.08, 3.38), (ca + 0.38, 3.38)):
        x, y = P(a, b, hov - 2)
        x, y = round(x), round(y)
        for dx in range(-2, 3):
            Tg.px(x + dx, y, 'neonC' if abs(dx) < 2 else 'g2')
        Tg.px(x, y + 1, 'g1' if (f + int(a * 10)) % 3 else 'neonC')
    z0, z1 = hov, hov + 9
    box(Tg, cv, ca, b0, ca + 0.45, b1, z0, z1,
        lambda a, z, x, y: 'vE' if z0 + 2 <= z < z0 + 4 else ('vF' if z < z0 + 1 else ('wW0' if a < ca + 0.03 or z >= z1 - 1 else 'wW1')),
        lambda b, z, x, y: 'vF' if z0 + 2 <= z < z0 + 4 else ('g5' if z >= z0 + 5 and b > b0 + 0.06 and b < b1 - 0.06 else ('wS1' if z >= z0 + 1 else 'wS3')),
        lambda a, b, x, y: 'wW0' if (a < ca + 0.05 or b > b1 - 0.04) else 'wW2')
    box(Tg, cv, ca + 0.05, b0 + 0.08, ca + 0.25, b1 - 0.08, z1, z1 + 3, 'wW1', 'wS1', 'wW0')    # a roof pod
    x, y = P(ca + 0.15, (b0 + b1) / 2, z1 + 3)
    on = (f // 2) % 4 == 0
    Tg.px(round(x), round(y) - 1, 'butter' if on else 'vF'); Tg.px(round(x) + 1, round(y) - 1, 'gold' if on else 'vG')
    hx, hy = P(ca + 0.45, b1 - 0.07, z0 + 6)
    Tg.px(round(hx), round(hy), 'litC'); Tg.px(round(hx) + 1, round(hy), 'butter')
    Tg.outlined()


def windsock(Ws, cv, f):
    """A windsock on a mast on the right lawn, swelling and sagging in uneven gusts: orange and white bands."""
    P = cv.P
    x, y = P(3.85, 0.45)
    x, y = round(x), round(y)
    for z in range(0, 34):
        Ws.px(x, y - z, 'wW1'); Ws.px(x + 1, y - z, 'wS2')
    Ws.px(x, y - 34, 'neonP'); Ws.px(x + 1, y - 34, 'neonP')
    ph = TAU * f / N
    gust = 0.55 + 0.3 * math.sin(ph + 0.4) + 0.15 * math.sin(3 * ph + 1.1)
    L_ = 15
    for i in range(L_):
        t = i / (L_ - 1)
        droop = (1 - gust) * 9 * t * t + 0.8 * math.sin(ph * 4 - t * 5) * t
        sx = x + 2 + i * (0.6 + 0.4 * gust)
        sy = y - 31 + droop
        half = 2.6 - 1.4 * t * (1.2 - gust * 0.5)
        band = int(t * 5) % 2
        for dy in range(-int(round(half)), int(round(half)) + 1):
            c = ('sock0' if dy < 0 else ('sock1' if dy < half - 0.5 else 'sock2')) if band == 0 else \
                ('wW0' if dy < 0 else ('wW2' if dy < half - 0.5 else 'wS2'))
            Ws.px(sx, sy + dy, c)
    Ws.outlined()


def static_parts():
    cv = Canvas(270)
    P = cv.P
    lawns = [(0, 0, 0.6, 3.2), (3.6, 0, 4, 4)]
    shrubs = [(0.3, 1.2), (3.8, 1.5), (3.8, 3.0)]
    g, Sh = rich_lot(cv, lawns=lawns, shrubs=shrubs, seed=5, extra=apron)
    sh = shadow_mask(cv, cast(cv, rect(A0, B0, A1, B1), 40))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    x, y = P(3.85, 0.45)
    sh |= ellipse_mask(cv, x + 3, y, 3, 1.4)
    darken(g, sh, dict(DARK, asph0='asph1', asph1='asph2', asph2='asph3'))
    # the cyan light from under the door, spilling on the ground in front of it
    glow = {'tile': 'gm', 'tileHi': 'g1', 'tileLo': 'gm', 'joint': 'gs', 'shTile': 'gs', 'shTile2': 'gs',
            'asph0': 'gs', 'asph1': 'gs', 'asph2': 'g5', 'asph3': 'g6'}
    ys, xs = np.nonzero(g.c)
    for y, x in zip(ys, xs):
        a, b = ab_at(cv, x, y)
        if 1.22 <= a < 2.82 and B1 <= b < B1 + 0.2:
            d = (b - B1) / 0.2 + 0.25 * abs(a - 2.02) / 0.8
            if d < 0.22:
                g.px(x, y, 'g2' if d < 0.11 else 'g1')
            elif d < 1 and hn(x, y, 31) > (d - 0.22) / 0.78:
                g.px(x, y, glow.get(g.get(x, y), g.get(x, y)))
    L = Layer(cv)
    vault(L, cv, AC, B0, B1, ZW, RA, vault_color, lambda p, x, y: None, zs=R / RA)
    wall_b(L, cv, B1, A0, A1, 0, ZW + R + 1, front)
    wall_b(L, cv, B1 + 0.003, 1.76, 2.24, 38, 52, porthole)
    L.outlined()
    return cv, g, Sh, L


def frame(f, parts):
    cv, g0, Sh, L = parts
    P = cv.P
    g = Layer(cv)
    g.c = g0.c.copy()
    Cv = Layer(cv)
    chevrons(Cv, cv, f)
    D = Layer(cv)
    wall_b(D, cv, B1 + 0.004, 1.15, 2.85, 0, 35, lambda a, z, x, y: bay(a, z, x, y, f))
    wall_a(D, cv, A1, B0, B1, 0, ZW, lambda b, z, x, y: side_wall(b, z, x, y, f))
    for k in range(4):                                  # the sills under the side windows
        b0 = B0 + 0.3 + k * 0.5
        box(D, cv, A1, b0 - 0.02, A1 + 0.05, b0 + 0.32, 5, 6.5, 'wS0', 'wS2', 'wS0')
    on = (f // 4) % 2 == 0                              # the warning light over the door
    x, y = P(2.0, B1 + 0.01, 37)
    x, y = round(x), round(y)
    for (dx, dy, c_on, c_off) in ((-1, 0, 'gold', 'vF'), (0, 0, 'butter', 'vE'), (1, 0, 'gold', 'vF'),
                                  (0, -1, 'litC', 'vD'), (-1, 1, 'wS3', 'wS3'), (0, 1, 'wS3', 'wS3'), (1, 1, 'wS3', 'wS3')):
        D.px(x + dx, y + dy, c_on if on else c_off)
    D.outlined()
    Tg = Layer(cv)
    tug(Tg, g, cv, f)
    Ws = Layer(cv)
    windsock(Ws, cv, f)
    return cv, composite(cv, [g, Cv, Sh, Ws, L, D, Tg])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('hangar-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
