"""Data tower, redrawn to sit beside the PixelLab buildings. The same tower: a tall teal glass shaft with rounded white
corners and cyan light strips, a lobby podium with a pink band, a door under a canopy, a pink crown, a plant room
and an antenna with its beacon, a cooling unit with its fan, a tree, a lamp and a bench on a lawn ringed with paving.
Now with material: curtain-wall glass in panes with mullions, spandrels that catch the light and shade the glass
under them, sky streaks across the glass, offices lit warm inside with people and plants, blinds half down, corner
columns rounded by the light with floor joints, a crown in panels with a row of lights, a parapet and a gravel roof,
a stone plinth, a lit lobby, a louvered cooling unit, and a textured lawn with a path to the door.
Motion: a window cleaner's cradle rides up and down the lit face on its cables while the cleaner wipes, its shadow
on the glass; the cyan strips breathe and a pulse climbs the front one; offices light and go dark; the crown's
lights chase slowly; the fan turns; the anemometer spins; the beacon blinks."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, prism, rounded_rect, composite, ramp, HX, HY, ID, NAME
from detail import (add_colors, hn, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, ab_at, DARK,
                    cylinder, ellipse_mask, fixed_save)
from detail3 import rich_lot_out, tree2, lamp2, bench2, worker, report
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked

N, DELAY, HEIGHT = 32, 200, 314
A0, A1, R = 1.4, 2.6, 0.3            # the shaft's footprint and corner radius, as before
Z_POD, Z_SHAFT, Z_CROWN = 26, 204, 218
FLOOR = 14
PANE = 0.2
TAU = 2 * math.pi
ARC = math.pi * R / 2
SIDE = (A1 - A0) - 2 * R
SEGS = [('c0', 0.0), ('right', ARC), ('c1', ARC + SIDE), ('left', 2 * ARC + SIDE), ('c2', 2 * ARC + 2 * SIDE), ('back', 3 * ARC + 2 * SIDE)]
BEACON = {3, 4, 15, 16, 25}
PULSE_START = 17

add_colors({
    'gA': '#70D6D0', 'gB': '#4A9EA3',
    'tw0': '#FFFFFF', 'tw1': '#F2EEF8', 'tw2': '#E0D8EC', 'tw3': '#CBC1DC',
    'ts0': '#D4CBE3', 'ts1': '#BFB3D3', 'ts2': '#A99BC2', 'ts3': '#8E80AB',
    'stone0': '#D9CFE6', 'stone1': '#BDB0D2', 'stone2': '#9C8DB8', 'stone3': '#7E6F9E',
    'office': '#ECC25A', 'officeDk': '#A8823E',
})
rnd = np.random.RandomState(12)


def stretches(n_events, lo, hi):
    on = set()
    for _ in range(n_events):
        st, ln = rnd.randint(0, N), rnd.randint(lo, hi + 1)
        on |= {(st + k) % N for k in range(ln)}
    return on


# offices: which panes are lit and when, and what stands in them; some unlit panes have blinds half down
PANES = {}
for face in ('left', 'right'):
    for fl in range(13):
        for col in range(3):
            r_ = rnd.rand()
            lit = stretches(rnd.randint(1, 3), 6, 16) if r_ < 0.2 else (set(range(N)) if r_ < 0.33 else set())
            PANES[(face, fl, col)] = (lit, rnd.randint(0, 4), rnd.rand() < 0.14, rnd.randint(4, 8))


def seg_of(s):
    for i, (name, s0) in enumerate(SEGS[:-1]):
        s1 = SEGS[i + 1][1]
        if s0 <= s < s1:
            return name, s - s0, s1 - s0
    return 'back', 0, 1


def cradle_z(f):
    """The cradle's floor, riding slowly between the 6th and the 11th floor, a little uneven."""
    t = TAU * f / N
    return 142 + 27 * math.cos(t) + 5 * math.sin(2 * t + 0.6)


def glass(face, u, z, x, y, f):
    zz = z - Z_POD
    fl, k = int(zz // FLOOR), zz % FLOOR
    lit_face = face == 'left'
    p = u % PANE
    col = int(u / PANE)
    if k < 3:                                                     # the spandrel: dark opaque glass in front of the slab
        if p < 0.034:
            return 'tw3' if lit_face else 'ts3'
        if lit_face:
            return 'gB' if k >= 2 else 'g5'
        return 'g6' if k >= 2 else 'g7'
    if k < 4:                                                     # the transom under the vision glass, catching the light
        return 'tw1' if lit_face else 'ts1'
    if p < 0.034:                                                 # the mullion
        return 'tw2' if lit_face else 'ts2'
    on, kind, blinds, bl = PANES.get((face, fl, col), (set(), 0, False, 5))
    if f in on:                                                   # an office, lit warm
        if k >= 12:
            return 'litC'                                         # the ceiling lights
        q = (p - 0.034) / (PANE - 0.034)                          # across the pane, 0..1
        if kind == 0 and 5 <= k < 9 and 0.35 < q < 0.65:          # a person at a desk
            return 'officeDk' if k < 8 or 0.42 < q < 0.6 else None
        if kind == 1 and 5 <= k < 8 and q > 0.6:                  # a plant in the corner
            return 'leafDk' if (k + int(q * 10)) % 2 else 'leaf'
        if kind == 2 and 5 <= k < 7:                              # a row of screens
            return 'cyanDim' if 0.15 < q < 0.4 or 0.55 < q < 0.8 else 'office'
        if k < 5:
            return 'officeDk'
        return 'butter' if k >= 9 else 'office'
    if blinds and k >= 13 - bl:                                   # blinds half down
        return ('tw2' if (13 - k) % 2 else 'tw1') if lit_face else ('ts1' if (13 - k) % 2 else 'ts2')
    d = (x + y) % 53                                               # streaks of sky across the glass
    up = zz / (Z_SHAFT - Z_POD)
    if lit_face:
        if d < 4:
            return 'g2'
        if 7 <= d < 9:
            return 'g3'
        if k >= 12:
            return 'g3'
        if k >= 10:
            return 'gA'
        return 'gA' if (up > 0.5 and (x + y) % 2) else 'g4'
    if d < 4:
        return 'g4'
    if 7 <= d < 9:
        return 'gB'
    if k >= 12:
        return 'gB'
    return 'g5' if k >= 8 or (x + y) % 2 else 'g6'


def strip_color(i, z, x, y, f):
    breath = 0.5 + 0.5 * math.sin(TAU * f / N + i * 2.1)
    lv = breath * 4
    steps = ['g6', 'cyanDim', 'cyanDim', 'neonC', 'neonC']
    k = min(4, int(lv))
    col = steps[k]
    if k < 4 and (lv - k) > 0.5 and (x + y) % 2 == 0:
        col = steps[k + 1]
    if i == 1:
        p = (f - PULSE_START) % N
        if p < 8:
            head = (p + 1) / 8 * (Z_SHAFT - Z_POD)
            zz = z - Z_POD
            if head - 30 < zz < head:
                col = 'neonC'
    return col


def shaft_facade(f):
    def fac(s, z, shade, x, y):
        name, ds, ln = seg_of(s)
        if name in ('left', 'right'):
            u = SIDE - ds                                         # across the face, left to right on screen
            return glass(name, u, z, x, y, f)
        if name == 'back':
            return None
        i = {'c0': 0, 'c1': 1, 'c2': 2}[name]
        mid = ln / 2
        zz = z - Z_POD
        if abs(ds - mid) < 0.034:
            return strip_color(i, z, x, y, f)
        if abs(ds - mid) < 0.06:
            return 'tw2' if shade < 0.5 else 'ts2'               # the strip's channel
        col = ramp(shade, ['tw0', 'tw1', 'tw2', 'tw3', 'ts1', 'ts2', 'ts3'], x, y)
        if zz % FLOOR < 1:
            col = {'tw0': 'tw2', 'tw1': 'tw2', 'tw2': 'tw3', 'tw3': 'ts1', 'ts1': 'ts2', 'ts2': 'ts3', 'ts3': 'ts3'}[col]
        return col
    return fac


def podium_facade(s, z, shade, x, y):
    """As before: a white base, a band of lobby glass, white over it and a pink band on top; now a stone plinth,
    mullions, a lit sill and head, the band in panels with a lit top edge and a shadow under it."""
    lit = shade < 0.55
    if z < 3:
        if z >= 2:
            return 'stone0' if lit else 'stone1'
        return ramp(shade, ['stone1', 'stone1', 'stone2', 'stone3'], x, y)
    if z >= 21:
        if z >= 25:
            return 'p0' if lit else 'p2'
        if z < 22:
            return 'p4' if lit else 'p5'
        if (s % 0.26) < 0.03:
            return 'p3' if lit else 'p4'
        return ramp(shade, ['p1', 'p1', 'p2', 'p3', 'p4'], x, y)
    if z >= 20:
        return 'tw3' if lit else 'ts3'                             # the band's shadow on the wall
    if z < 7 or z >= 18:
        if z >= 6 and z < 7:
            return 'tw0' if lit else 'ts0'                         # the sill catches the light
        return ramp(shade, ['tw0', 'tw1', 'tw2', 'ts0', 'ts1', 'ts2'], x, y)
    if (s % 0.26) < 0.035:
        return 'tw2' if lit else 'ts2'
    if z >= 17:
        return 'g5' if lit else 'g7'                               # the head shades the top of the glass
    if 15 <= z < 16 and int(s / 0.065) % 2 == 0:
        return 'litC'                                              # lights along the lobby ceiling
    d = (x + y) % 37
    if lit:
        if d < 3:
            return 'g2'
        return 'gA' if z >= 13 else ('g4' if (x + y) % 2 or z >= 10 else 'gB')
    if d < 3:
        return 'g4'
    return 'gB' if z >= 13 else ('g5' if (x + y) % 2 else 'g6')


def crown_facade(f):
    def fac(s, z, shade, x, y):
        if z >= Z_CROWN - 1:
            return 'p0' if shade < 0.6 else 'p2'
        if z < Z_SHAFT + 1:
            return 'p5' if shade < 0.6 else 'p6'
        if (s % 0.2) < 0.03:
            return 'p3' if shade < 0.5 else 'p5'
        if Z_SHAFT + 6 <= z < Z_SHAFT + 7 and (s % 0.1) < 0.04:      # a row of small lights, chasing slowly
            k = int(s / 0.1)
            return 'butter' if (k + f // 2) % 6 < 2 else ('p4' if shade < 0.6 else 'p5')
        return ramp(shade, ['p0', 'p1', 'p1', 'p2', 'p3', 'p4'], x, y)
    return fac


def sd_rrect(a, b, a0, b0, a1, b1, r):
    ca, cb = (a0 + a1) / 2, (b0 + b1) / 2
    qa, qb = abs(a - ca) - ((a1 - a0) / 2 - r), abs(b - cb) - ((b1 - b0) / 2 - r)
    return math.hypot(max(qa, 0), max(qb, 0)) + min(max(qa, qb), 0) - r


def crown_roof(cv):
    def fn(x, y):
        a, b = ab_at(cv, x, y, Z_CROWN)
        d = sd_rrect(a, b, A0 - 0.03, A0 - 0.03, A1 + 0.03, A1 + 0.03, R + 0.03)
        front = (a + b) > 4.0
        if d > -0.06:
            return 'tw0' if front else 'tw1'                       # the coping
        if d > -0.1:
            return 'tw2' if not front else 'l5'                    # the parapet's inner face: lit at the back, in shade at the front
        if d > -0.14 and front:
            return 'l4'                                            # its shadow on the roof
        n = hn(x, y, 61)
        return 'l2' if n < 0.08 else ('l4' if n > 0.94 else 'l3')
    return fn


def podium_roof(cv):
    def fn(x, y):
        a, b = ab_at(cv, x, y, Z_POD)
        d = sd_rrect(a, b, 1.22, 1.22, 2.78, 2.78, 0.36)
        front = (a + b) > 4.0
        if d > -0.05:
            return 'p0' if front else 'p1'
        if d > -0.09:
            return 'p2' if not front else 'p4'
        n = hn(x, y, 62)
        if a > 2.35 and b < 2.2:
            return 'l4' if n < 0.9 else 'l5'                       # the shaft's shadow on the podium roof
        return 'tw2' if n < 0.08 else ('l2' if n > 0.95 else 'l1')
    return fn


def door(L, cv):
    """The lobby door on the lit face: double glass doors lit warm, a white frame, a canopy with a pink edge."""
    def fn(a, z, x, y):
        if not (1.8 <= a < 2.2 and z < 15):
            return None
        if a < 1.83 or z >= 14:
            return 'tw0'
        if a >= 2.17:
            return 'tw3'
        if abs(a - 2.0) < 0.014:
            return 'tw2'
        if 1.95 <= a < 1.97 or 2.03 <= a < 2.05:
            if 6 <= z < 9:
                return 'gold'                                      # the handles
        if z >= 12:
            return 'litC'
        t = (a - 1.83) * 40 - (z - 1)
        if -2 < t < 1:
            return 'litC'
        return 'butter' if z > 3 else 'office'
    wall_b(L, cv, 2.783, 1.8, 2.2, 0, 15, fn)
    box(L, cv, 1.78, 2.78, 2.22, 2.9, 0, 1, 'tw1', 'ts1', 'tw0')           # the step
    box(L, cv, 1.68, 2.78, 2.32, 3.02, 16, 18,                             # the canopy, a pink edge, cyan under it
        lambda a, z, x, y: 'p1' if z >= 17 else 'p3', lambda b, z, x, y: 'p4',
        lambda a, b, x, y: 'tw0' if b > 2.97 or a < 1.72 else 'tw1')
    wall_b(L, cv, 2.784, 1.7, 2.3, 14.5, 16, lambda a, z, x, y: 'tw3')       # the canopy's shadow on the wall


def cooling_unit(L, cv, f):
    a0, b0, a1, b1, h = 3.0, 2.2, 3.5, 2.9, 16

    def left(a, z, x, y):
        if z >= h - 1:
            return 'tw0'
        if z < 2:
            return 'ts1'
        if 0.04 < a - a0 < 0.46 and 3 <= z < h - 3:
            return 'ts1' if int(z) % 2 == 0 else 'tw1'            # louvers
        return 'tw1'

    def right(b, z, x, y):
        if z >= h - 1:
            return 'ts0'
        if z < 2:
            return 'ts3'
        if 0.08 < b1 - b < 0.62 and 3 <= z < h - 3 and abs((b1 - b) % 0.18 - 0.09) < 0.015:
            return 'ts3'                                          # panel seams
        return 'ts1'
    ca, cb = 3.25, 2.55
    ph = TAU * 3 * f / N + 0.3 * math.sin(TAU * f / N)

    def top(a, b, x, y):
        da, db = (a - ca) / 0.21, (b - cb) / 0.21
        d = math.hypot(da, db)
        if d < 1.0:
            if d < 0.2:
                return 'tw1'
            if d > 0.88:
                return 'l6'
            ang = (math.atan2(db, da) + ph) % (TAU / 3)
            return 'l4' if ang < 0.8 else 'l8'
        if a < a0 + 0.04 or b < b0 + 0.04:
            return 'tw2'
        return 'tw0' if (a > a1 - 0.04 or b > b1 - 0.04) else 'tw1'
    box(L, cv, a0, b0, a1, b1, 0, h, left, right, top)
    L.outlined()


def roof_things(L, cv, f):
    P = cv.P
    z = Z_CROWN
    box(L, cv, 1.72, 1.55, 2.18, 2.02, z, z + 11,                       # the plant room, louvers on its lit face
        lambda a, zz, x, y: 'tw0' if zz >= z + 10 else ('ts1' if (z + 3 <= zz < z + 9 and int(zz) % 2 == 0 and 1.78 < a < 2.12) else 'tw1'),
        lambda b, zz, x, y: 'ts0' if zz >= z + 10 else ('ts3' if (1.7 < b < 1.86 and zz < z + 8) else 'ts1'),
        lambda a, b, x, y: 'tw0' if (a > 2.14 or b > 1.98) else ('tw2' if (a < 1.75 or b < 1.58) else 'tw1'))
    mx, my = P(2.3, 2.25, z)
    mx, my = round(mx), round(my)
    for k in range(0, 34):
        L.px(mx, my - k, 'lsteel' if k < 30 else 'l4'); L.px(mx + 1, my - k, 'steel')
    for k in (10, 20):
        for dx in range(-2, 4):
            L.px(mx + dx, my - k, 'l4' if dx < 1 else 'l6')
    on = f in BEACON
    for dx, dy in ((0, -36), (1, -36), (0, -37), (1, -37)):
        L.px(mx + dx, my + dy, 'neonP' if on else 'p4')
    L.px(mx, my - 35, 'l6'); L.px(mx + 1, my - 35, 'l6')
    ang = TAU * f / 4 + 0.4 * math.sin(TAU * f / N)                      # the anemometer, spinning on its arm
    ax, ay = mx + 1, my - 20
    for k in range(3):
        th = ang + k * TAU / 3
        cx, cy = ax + round(4 * math.cos(th)), ay - 2 + round(1.6 * math.sin(th))
        L.px(cx, cy, 'tw1' if math.sin(th) > -0.2 else 'ts2')
        L.px(cx + 1, cy, 'ts1')
    L.outlined()


def cradle(Cd, cv, f):
    """The window cleaner's cradle: a yellow platform with rails, hung on two cables from the davits, a cleaner in
    coral in it wiping the glass with a squeegee; it returns its silhouette so its shadow can fall on the glass."""
    P = cv.P
    zc = round(cradle_z(f))
    bf = A1 + 0.12
    box(Cd, cv, 1.79, A1 + 0.02, 2.21, bf, zc, zc + 3,
        lambda a, z, x, y: 'craneHi' if z >= zc + 2 else 'crane', lambda b, z, x, y: 'craneDk',
        lambda a, b, x, y: 'craneHi' if b > bf - 0.03 else 'crane')
    k = f % 4
    wx, wy = P(1.98, A1 + 0.07, zc + 3)
    worker(Cd, wx, wy, suit='coral', suitDk='coralDk', hat='tw0', arm=(1 if k < 2 else -1))
    sx, sy = round(wx) + (4 if k < 2 else -2), round(wy) - 5 - (k % 2)
    Cd.px(sx, sy, 'tw0'); Cd.px(sx, sy - 1, 'l5'); Cd.px(sx, sy + 1, 'l5')   # the squeegee on the glass
    for a in (1.8, 2.2):                                                 # rail posts
        x0, y0 = P(a, bf, zc + 3)
        x1, y1 = P(a, bf, zc + 8)
        Cd.line(x0, y0, x1, y1, 'craneDk')
    xa, ya = P(1.79, bf, zc + 8); xb, yb = P(2.21, bf, zc + 8)           # the top rail
    Cd.line(xa, ya, xb, yb, 'crane')
    xa, ya = P(2.21, A1 + 0.02, zc + 8); xb, yb = P(2.21, bf, zc + 8)
    Cd.line(xa, ya, xb, yb, 'craneDk')
    bx, by = P(1.88, bf - 0.03, zc + 3)                                  # a bucket
    Cd.px(bx, by - 1, 'skyHi'); Cd.px(bx + 1, by - 1, 'sky'); Cd.px(bx, by - 2, 'sky'); Cd.px(bx + 1, by - 2, 'skyDk')
    Cd.outlined()
    sil = Cd.c > 0
    Cb = Layer(cv)                                                       # the davits and the cables, thin, no outline
    for a in (1.84, 2.16):
        x0, y0 = P(a, 2.42, Z_CROWN + 2)
        x1, y1 = P(a, 2.42, Z_CROWN + 9)
        Cb.line(x0, y0, x1, y1, 'steel'); Cb.line(x0 + 1, y0, x1 + 1, y1, 'l8')
        x2, y2 = P(a, 2.73, Z_CROWN + 9)
        Cb.line(x1, y1, x2, y2, 'lsteel'); Cb.line(x1, y1 + 1, x2, y2 + 1, 'l8')
        x1, y1 = P(a, A1 + 0.07, zc + 8)
        Cb.line(x2, y2 + 1, x1, y1, 'l8')
    if k == 1:                                                           # a glint where the squeegee has passed
        Cb.px(sx - 2, sy - 1, 'tw0'); Cb.px(sx - 3, sy - 1, 'g0'); Cb.px(sx - 2, sy - 2, 'g0')
    return sil, Cb


GLASS_DARK = {'g0': 'g1', 'g1': 'g2', 'g2': 'g3', 'g3': 'gA', 'gA': 'g4', 'g4': 'gB', 'gB': 'g5', 'g5': 'g6', 'g6': 'g7',
              'g7': 'g8', 'tw0': 'tw2', 'tw1': 'tw2', 'tw2': 'tw3', 'tw3': 'ts1', 'butter': 'office', 'office': 'officeDk',
              'litC': 'butter'}


def static_parts():
    cv = Canvas(430)
    P = cv.P

    def path(a, b, x, y):
        if not (1.78 <= a < 2.22 and 2.78 <= b < 3.56):
            if 1.75 <= a < 2.25 and 2.78 <= b < 3.56:
                return 'grass5'                                    # the lawn's edge along the path
            return None
        jw = 1.0 / (2 * HY)
        if a < 1.78 + jw or a >= 2.22 - jw:
            return 'joint'
        r = (b - 2.78) % 0.26
        if r < jw:
            return 'joint'
        if r < 2 * jw:
            return 'tileHi'
        return 'tileLo' if hn(x, y, 5) < 0.04 else 'tile'
    g, Sh = rich_lot_out(cv, lawns=[(0.44, 0.44, 3.56, 3.56)], shrubs=[(0.7, 1.25), (0.62, 2.2), (3.15, 0.75), (3.62, 1.55)],
                         seed=12, extra=path)
    foot = rounded_rect(A0, A0, A1, A1, R)
    sh = shadow_mask(cv, cast(cv, foot, Z_CROWN, k=0.0045)) | shadow_mask(cv, cast(cv, rounded_rect(1.22, 1.22, 2.78, 2.78, 0.36), Z_POD, k=0.012))
    sh |= shadow_mask(cv, cast(cv, rect(3.0, 2.2, 3.5, 2.9), 16))
    for (a, b, rx) in ((0.7, 1.25, 7), (0.62, 2.2, 7), (3.15, 0.75, 7), (3.62, 1.55, 7)):
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, rx, 3)
    x, y = P(0.95, 3.1)
    sh |= ellipse_mask(cv, x + 9, y, 13, 4.5)
    x, y = P(1.52, 3.2)
    sh |= ellipse_mask(cv, x + 4, y, 5, 2)
    x, y = P(2.6, 3.14)
    sh |= ellipse_mask(cv, x + 9, y + 1, 9, 3)
    darken(g, sh)

    T = Layer(cv)
    tree2(T, *P(0.95, 3.1), r=11, seed=3, trunk=8)
    T.outlined()
    Pd = Layer(cv)
    prism(cv, Pd, rounded_rect(1.22, 1.22, 2.78, 2.78, 0.36), 0, Z_POD, facade=podium_facade, roof_fn=podium_roof(cv))
    door(Pd, cv)
    Pd.outlined()
    K = Layer(cv)
    prism(cv, K, rounded_rect(A0 - 0.03, A0 - 0.03, A1 + 0.03, A1 + 0.03, R + 0.03), Z_SHAFT, Z_CROWN,
          facade=lambda s, z, sh_, x, y: None, roof_fn=crown_roof(cv))
    Bn = Layer(cv)
    bench2(Bn, cv, 2.42, 3.08)
    Bn.outlined()
    Lp = Layer(cv)
    lamp2(Lp, *P(1.52, 3.2), h=30)
    Lp.outlined()
    return cv, g, Sh, T, Pd, Bn, Lp


def frame(f, parts):
    cv, g, Sh, T, Pd, Bn, Lp = parts
    P = cv.P
    S = Layer(cv)
    prism(cv, S, rounded_rect(A0, A0, A1, A1, R), Z_POD, Z_SHAFT, facade=shaft_facade(f), roof=None)
    K = Layer(cv)
    prism(cv, K, rounded_rect(A0 - 0.03, A0 - 0.03, A1 + 0.03, A1 + 0.03, R + 0.03), Z_SHAFT, Z_CROWN,
          facade=crown_facade(f), roof_fn=crown_roof(cv))
    Kmask = K.c > 0                                                      # the crown's shadow on the shaft's top rows
    under = np.zeros_like(Kmask)
    under[1:] |= Kmask[:-1]
    under[2:] |= Kmask[:-2]
    under[3:] |= Kmask[:-3]
    darken(S, under & ~Kmask, GLASS_DARK)
    S.outlined()
    K.outlined()
    Cd = Layer(cv)
    sil, Cb = cradle(Cd, cv, f)
    shm = np.zeros_like(sil)                                             # the cradle's shadow on the glass, right and down
    shm[3:, 3:] = sil[:-3, :-3]
    darken(S, shm & ~sil, GLASS_DARK)
    Rf = Layer(cv)
    roof_things(Rf, cv, f)
    U = Layer(cv)
    cooling_unit(U, cv, f)
    return cv, composite(cv, [g, Sh, T, Pd, U, Bn, S, K, Rf, Cb, Cd, Lp])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('data-tower-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
    print(report('data-tower', frames))
