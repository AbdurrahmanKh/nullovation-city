"""Workshop, redrawn to sit beside the PixelLab buildings. The same block: white with its coral band, the roll-up
door half open on a warm glow, a teal window, windows down its side, the crane on the roof angled up and out, a cart
in the yard and crates by the door. Now with material: white metal panels with seams, lit on the left and in shade
on the right, a coral band with a gear on it and a short shadow under it, a concrete plinth, a downpipe, framed
glass with reflections and sills, a slatted door recessed in a coral frame, a lamp over the bay, a roof with a
parapet, a skylight, an air unit and an exhaust pipe, and an asphalt yard with lines, a stain and a drain.
Motion: the crate on the hook sways and rises and falls a little, the cart rolls out of the bay and back on turning
wheels, the exhaust puffs, the air unit's fan turns, a welder flashes inside the bay, the crane light blinks and
the side windows light now and then."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, HX, HY
from detail import (add_colors, hn, para, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, rich_lot, ab_at, DARK,
                    cylinder, ellipse_mask, puff, glyphs, fixed_save)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
N, DELAY, HEIGHT = 40, 200, 164
A0, B0, A1, B1, H = 0.8, 1.15, 3.05, 3.0, 46
TAU = 2 * math.pi
rnd = np.random.RandomState(9)
SIDE_LIT = [{(s + j) % N for s in [rnd.randint(N)] for j in range(rnd.randint(6, 16))} for _ in range(3)]
WELD = {6: 3, 7: 5, 8: 2, 21: 4, 22: 6, 23: 3, 24: 2, 33: 4, 34: 2}      # frame: sparks, in short uneven bursts

add_colors({
    'wW0': '#FFFFFF', 'wW1': '#F3EFF8', 'wW2': '#E3DCEC', 'wW3': '#CFC6DE',
    'wS0': '#D9D1E6', 'wS1': '#C6BCD8', 'wS2': '#B1A6C8', 'wS3': '#968AB0',
    'asph0': '#A39EB6', 'asph1': '#908BA5', 'asph2': '#7F7996', 'asph3': '#6B6584',
    'drum0': '#9CC7F3', 'drum1': '#6FA5DE', 'drum2': '#5282B8', 'drum3': '#3F6894',
    'crate0': '#E3B28F', 'crate1': '#C99474', 'crate2': '#A9775E', 'crate3': '#7E5747',
})
LIT = ['wW0', 'wW1', 'wW2']
SHADE = ['wS0', 'wS1', 'wS2']
SEAM = 0.21                                     # the metal panels' width, in tiles


def panels(u, z, x, y, cols):
    """White metal panels: a seam every SEAM tiles, lit on its left lip, and a faint speckle."""
    r = (u % SEAM) / SEAM
    if r < 0.05:
        return cols[2]
    if r < 0.1:
        return cols[0]
    return cols[1] if hn(x, y, 5) > 0.02 else cols[2]


def band(z, lit):
    """The coral band at the top, with a short shadow under it."""
    if z >= H - 1:
        return 'peach' if lit else 'coral'
    if z >= H - 5:
        return 'coral' if lit else 'coralDk'
    if z >= H - 6:
        return 'coralDk' if lit else 'p4'
    return None


def wall_left(a, z, x, y):
    c = band(z, True)
    if c:
        return c
    if z >= H - 7:
        return 'wW3'
    if z < 3:
        return 'slabK' if z >= 2 else ('slabShade' if z >= 1 else 'l5')
    if a > A1 - 0.035:
        return 'wW0'
    return panels(a - A0, z, x, y, LIT)


def wall_right(b, z, x, y):
    c = band(z, False)
    if c:
        return c
    if z >= H - 7:
        return 'wS3'
    if z < 3:
        return 'slabShade' if z >= 2 else ('l5' if z >= 1 else 'l6')
    return panels(B1 - b, z, x, y, SHADE)


def roof(a, b, x, y):
    e = 0.05
    if a < A0 + e or b < B0 + e:
        return 'wW2'
    if a > A1 - e or b > B1 - e:
        return 'wW0'
    if b < B0 + e + 0.05:
        return 'wW1'                                   # the parapet's inner face, lit
    if a < A0 + e + 0.05:
        return 'wS2'                                   # the parapet's inner face in shade
    if a < A0 + e + 0.09:
        return 'wS2'                                   # its shadow on the roof
    r = (a - A0) % 0.32
    if r < 0.03:
        return 'wS2'                                   # the membrane's seams
    if r < 0.06:
        return 'wS0'
    return 'wS1' if hn(x, y, 12) > 0.03 else 'wS2'


def door(a, z, x, y, f):
    """The roll-up door in its coral frame, half open on a warm, lit bay."""
    if not (1.05 <= a < 2.45 and z < 33):
        return None
    if a < 1.12 or a >= 2.38 or z >= 31:                              # the frame
        if z >= 32 or a < 1.075:
            return 'peach'
        if a >= 2.38 and a < 2.41:
            return 'coralDk'
        return 'coral'
    if z >= 11:                                                        # the curtain, slats catching the light
        if z >= 29 or a < 1.15:
            return 'wS1' if (z - 11) % 3 else 'wS2'                    # the frame's shadow on it
        r = (z - 11) % 3
        if z < 12.5:
            return 'coralDk' if not (1.7 < a < 1.8) else 'steel'       # the bottom bar and its handle
        return 'wW1' if r >= 2 else ('wW2' if r >= 1 else 'wS1')
    # the bay: dark under the curtain, warm toward the lit floor, a bench and a welder's flash
    if z >= 9:
        return 'board'
    if 1.3 <= a < 1.75 and 3 <= z < 6:
        return 'inkS' if z >= 5 or a < 1.33 or a > 1.72 else None
    flash = WELD.get(f, 0)
    if flash and 2.0 <= a < 2.12 and 3 <= z < 7:
        return 'wW0' if (a - 2.06) ** 2 * 900 + (z - 5) ** 2 < 3 else 'litC'
    if z >= 6:
        return 'goldDk'
    if z >= 3:
        return 'gold'
    return 'litC' if (f in WELD) else 'butter'


def glass(u, z, u0, u1, z0, z1, lit, on=False):
    """A framed window: a light frame on the lit sides, a darker one in shade, a mullion, glass with a reflection."""
    fw = 0.035
    if u < u0 + fw or z >= z1 - 1:
        return 'wW0' if lit else 'wS0'
    if u >= u1 - fw or z < z0 + 1:
        return 'wS1' if lit else 'wS3'
    m = (u0 + u1) / 2
    if abs(u - m) < 0.017 or abs(z - (z0 + z1) / 2) < 0.5:
        return 'wW1' if lit else 'wS2'
    t = (u - u0) / (u1 - u0) * 12 - (z - z0)                           # a diagonal streak of reflection
    if on:
        return 'litC' if -3 < t < 0 else 'butter'
    if z >= z1 - 2.5:
        return 'g5' if lit else 'g7'                                   # the head shades the top of the glass
    if -4 < t < -1:
        return 'g0' if lit else 'g3'
    if -6 < t < -5:
        return 'g1' if lit else 'g4'
    return 'g3' if lit else 'g5'


def static_parts():
    cv = Canvas(300)
    P = cv.P

    def yard(a, b, x, y):
        if not (0.7 <= a < 3.3 and 3.1 <= b):
            return None
        if b < 3.1 + 0.035 or a < 0.7 + 0.03 or a > 3.3 - 0.03:
            return 'asph3' if b < 3.1 + 0.035 else 'asph2'              # the curb's edge
        for k in range(3):                                              # the painted dashes (they glow at night)
            if 1.2 + k * 0.5 <= a < 1.4 + k * 0.5 and 3.8 <= b < 3.88:
                return 'butter'
        if ((a - 2.85) * 1.0) ** 2 + ((b - 3.75) * 2.2) ** 2 < 0.02:
            return 'asph2' if hn(x, y, 3) < 0.7 else 'asph3'           # an old oil stain
        if 0.85 <= a < 1.05 and 3.55 <= b < 3.7:                        # a drain grate
            return 'asph3' if int((a - 0.85) / 0.04) % 2 == 0 else 'asph2'
        n = hn(x, y, 21)
        return 'asph0' if n < 0.05 else ('asph2' if n > 0.93 else 'asph1')
    g, Sh = rich_lot(cv, lawns=[(0, 0, 0.7, 3.2), (3.3, 0, 4, 1.4)], shrubs=[(0.35, 1.3), (0.4, 2.6), (3.7, 0.7)], seed=9, extra=yard)
    sh = shadow_mask(cv, cast(cv, rect(A0, B0, A1, B1), H))
    for (a, b) in ((0.35, 1.3), (0.4, 2.6), (3.7, 0.7)):
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    x, y = P(2.72, 3.42)
    sh |= ellipse_mask(cv, x + 9, y + 1, 9, 4)
    darken(g, sh, dict(DARK, asph0='asph1', asph1='asph2', asph2='asph3'))

    L = Layer(cv)
    box(L, cv, A0, B0, A1, B1, 0, H, wall_left, wall_right, roof)
    wall_b(L, cv, B1 + 0.002, 2.6, 2.9, 17, 29, lambda a, z, x, y: glass(a, z, 2.6, 2.9, 17, 29, True))
    for (a0, a1) in ((2.57, 2.93),):                                    # its sill, and the sill's shadow
        box(L, cv, a0, B1, a1, B1 + 0.06, 15, 17, 'wW1', 'wS1', 'wW0')
    wall_a(L, cv, A1 + 0.002, B1 - 0.12, B1 - 0.05, 0, H - 6,           # the downpipe near the front corner
           lambda b, z, x, y: ('wS3' if int(z) % 11 == 0 else ('wS0' if b > B1 - 0.095 else 'wS2')))
    x, y = P(1.7, B1 + 0.003, H - 1)                                    # a gear on the band, over the bay
    glyphs(L, int(x), int(round(y)), ['.#.#.', '#####', '##.##', '#####', '.#.#.'],
           lambda ch: 'wW0', slope=0.5)
    L.outlined()
    Rf = Layer(cv)
    roof_things(Rf, cv)
    Rf.outlined()
    Lw = Layer(cv)                                                      # the lamp over the bay
    x, y = P(1.75, B1, 36)
    x, y = round(x), round(y)
    for dx in range(-1, 3):
        Lw.px(x + dx, y - 1, 'steel')
    Lw.px(x, y, 'litC'); Lw.px(x + 1, y, 'butter'); Lw.px(x, y + 1, 'butter'); Lw.px(x + 1, y + 1, 'gold')
    Lw.outlined()
    return cv, g, Sh, L, Rf, Lw


def roof_things(L, cv):
    P = cv.P
    box(L, cv, 1.25, 2.05, 1.85, 2.45, H, H + 3,                        # a skylight, teal glass with a reflection
        'wW1', 'wS1', lambda a, b, x, y: 'wW0' if (a < 1.29 or b < 2.09 or a > 1.81 or b > 2.41) else
        ('g0' if -0.07 < (a - 1.25) - (2.45 - b) * 1.3 + 0.05 < 0.06 else ('g2' if b > 2.25 else 'g3')))
    box(L, cv, 2.15, 2.3, 2.6, 2.75, H, H + 9,                          # the air unit, a grille on its lit face
        lambda a, z, x, y: 'wS2' if (z > 2 + H and z < H + 7 and int(z) % 2 == 0 and 2.2 < a < 2.55) else 'wW1',
        lambda b, z, x, y: 'wS2' if int(z) % 2 == 0 and H + 2 < z < H + 7 else 'wS1', None)
    box(L, cv, 2.65, 1.3, 2.78, 1.6, H, H + 3, 'l4', 'l5', 'l3')         # the crane's foot plate
    for k in range(2):                                                  # two solar panels, tilted to the light
        a0 = 1.42 + k * 0.42
        box(L, cv, a0, 1.32, a0 + 0.36, 1.72, H, H + 2, 'wS2', 'wS3', None)
        para(L, P(a0, 1.32, H + 6), P(a0 + 0.36, 1.32, H + 6), P(a0, 1.72, H + 2),
             lambda u, v, x, y: 'lsteel' if (u < 0.05 or v < 0.07) else ('l6' if (u > 0.95 or v > 0.93) else
             ('board' if (u * 3) % 1 < 0.12 or (v * 3) % 1 < 0.1 else ('violet' if (v * 3) % 1 < 0.3 else 'violetDk'))))
    box(L, cv, 0.98, 2.45, 1.22, 2.72, H, H + 2, 'wW1', 'wS1',          # a roof hatch
        lambda a, b, x, y: 'wS2' if (a < 1.01 or b < 2.48) else 'wW1')


def air_top(L, cv, f):
    """The air unit's lid and its fan, turning."""
    P = cv.P
    ca, cb = 2.375, 2.525
    ph = TAU * 6 * f / N

    def lid(a, b, x, y):
        da, db = (a - ca) / 0.18, (b - cb) / 0.18
        d = math.hypot(da, db)
        if d < 1:
            if d < 0.25:
                return 'wS2'
            ang = (math.atan2(db, da) + ph) % (TAU / 3)
            return 'steel' if ang < 0.9 else 'wS3'
        return 'wW0' if (a < 2.18 or b < 2.33) else 'wW2'
    flat(L, cv, 2.15, 2.3, 2.6, 2.75, H + 9, lid)
    L.outlined()


def exhaust(L, St, cv, f):
    P = cv.P
    x, y = P(1.08, 1.45, H)
    x, y = round(x), round(y)
    cylinder(L, x, y, 2.2, 12, lambda th, z, x_, y_: 'wS0' if th > 1.7 else 'wS2', 'board')
    cylinder(L, x, y - 12, 3, 2, lambda th, z, x_, y_: 'wW1' if th > 1.7 else 'wS1', 'inkS')
    L.outlined()
    for k in range(4):                                                  # puffs, rising and leaning right
        t = (f / N * 2 + k / 4) % 1.0
        if t > 0.9:
            continue
        r = 1.6 + 3.0 * math.sqrt(t)
        puff(St, x + 1 + 12 * t + 1.2 * math.sin(TAU * f / N + k), y - 16 - 26 * t, r, fade=max(0.0, (t - 0.45) * 2.0), seed=k,
             ymin=cv.h - HEIGHT + 2)


def crane(K, cv, f):
    """The crane on the roof, angled up and out: a steel mast, a coral boom with a highlight, a ram, a back arm and
    its counterweight, a light on top; the hook and a crate swaying and rising and falling a little."""
    P = cv.P
    mx, my = P(2.7, 1.45, H)
    mx, my = round(mx), round(my) - 3
    jx, jy = P(1.45, 2.65, H + 52)
    jx, jy = round(jx), round(jy)
    for z in range(0, 32):                                              # the mast: lit, mid and shaded columns
        K.px(mx - 1, my - z, 'lsteel'); K.px(mx, my - z, 'steel'); K.px(mx + 1, my - z, 'l8')
    for z in range(3, 29, 6):
        K.px(mx, my - z, 'l3'); K.px(mx, my - z - 1, 'l8')
    tx, ty = mx, my - 31
    n = max(abs(jx - tx), abs(jy - ty))
    for i in range(n + 1):                                              # the boom: three rows, peach on top
        x = tx + (jx - tx) * i / n
        y = ty + (jy - ty) * i / n
        K.px(x, y, 'peach'); K.px(x, y + 1, 'coral'); K.px(x, y + 2, 'coralDk')
        if i % 7 == 3 and 4 < i < n - 3:
            K.px(x, y + 1, 'coralDk')                                   # bolts along it
    for i in range(0, 15):                                              # the ram, from the mast to the boom
        t = i / 14
        x0, y0 = mx - 1, my - 14
        x1, y1 = tx + (jx - tx) * 0.33, ty + (jy - ty) * 0.33 + 2
        K.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 'lsteel' if t > 0.5 else 'steel')
        K.px(x0 + (x1 - x0) * t + 1, y0 + (y1 - y0) * t, 'l8')
    K.line(mx, my - 31, mx + 13, my - 37, 'steel')                      # the back arm and its counterweight
    K.line(mx, my - 30, mx + 12, my - 36, 'l8')
    for dx in range(0, 8):
        for dy in range(0, 6):
            yy = my - 40 + dy - dx // 2
            K.px(mx + 9 + dx, yy, 'wW1' if dy == 0 else ('wS1' if dx < 4 else 'wS2'))
    K.line(mx, my - 31, mx, my - 42, 'steel')
    for dx in (-1, 0, 1):                                               # the pulley at the boom's end
        for dy in (0, 1, 2):
            K.px(jx + dx, jy + dy, 'steel' if (dx, dy) != (0, 1) else 'l3')
    on = f % 10 < 4 or f in (17, 18)
    for dx, dy in ((0, -43), (1, -43), (0, -44), (1, -44)):
        K.px(mx + dx, my + dy, 'butter' if on else 'coral')
    K.outlined()
    Hk = Layer(cv)                                                      # the hook and its crate, swaying
    sway = 2.6 * math.sin(TAU * f / N) + 0.8 * math.sin(TAU * f / N * 3 + 0.6)
    drop = 16 + 2.5 * (0.5 - 0.5 * math.cos(TAU * f / N * 2))
    hx, hy = jx + 1, jy + 2
    ex, ey = hx + sway, hy + drop
    Hk.line(hx, hy, ex, ey, 'board')
    ex, ey = round(ex), round(ey)
    Hk.px(ex - 1, ey + 1, 'steel'); Hk.px(ex, ey + 1, 'lsteel'); Hk.px(ex + 1, ey + 1, 'steel')
    Hk.px(ex - 3, ey + 2, 'l8'); Hk.px(ex + 3, ey + 2, 'l8')
    for dx in (-3, 3):                                                  # two slings down to the crate
        for t in range(1, 3):
            Hk.px(ex + dx * t / 2.5, ey + 1 + t, 'board')
    crate(Hk, cv, ex + 4, ey + 13)
    Hk.outlined()
    return Hk


def crate(L, cv, cx, cy, s=0.11, h=8):
    """A small wooden crate whose bottom front corner hangs at screen (cx, cy): planks, a lit left face, a shaded right."""
    a, b = ab_at(cv, cx, cy, 60)
    box(L, cv, a - 2 * s, b - 2 * s, a, b, 60, 60 + h,
        lambda a_, z, x, y: 'crate2' if (z - 60) % 4 < 1 else ('crate0' if a_ < a - 2 * s + 0.04 else 'crate1'),
        lambda b_, z, x, y: 'crate3' if (z - 60) % 4 < 1 else 'crate2',
        lambda a_, b_, x, y: 'crate1' if int((a_ - a + 2 * s) / 0.06) % 2 else 'crate0')


def cart(V, cv, f):
    """The cart, rolling out of the bay and back across the yard on turning wheels, two boxes aboard."""
    P = cv.P
    ph = TAU * f / N
    u = 0.42 * (0.5 - 0.5 * math.cos(ph)) + 0.03 * math.sin(2 * ph)
    vb = 3.1 + u
    a0, a1 = 1.45, 1.9
    box(V, cv, a0, vb, a1, vb + 0.35, 2, 10,
        lambda a, z, x, y: 'peach' if z >= 9 else ('coralDk' if z < 3 else 'coral'),
        lambda b, z, x, y: 'coralDk' if z >= 3 else 'p4',
        lambda a, b, x, y: 'peach' if a > a0 + 0.04 and b < vb + 0.31 else 'wW1')
    box(V, cv, 1.5, vb + 0.06, 1.68, vb + 0.24, 10, 16, 'crate1', 'crate2', 'crate0')
    box(V, cv, 1.7, vb + 0.08, 1.84, vb + 0.22, 10, 14, 'teal', 'dteal', 'iteal')
    for a in (1.53, 1.82):                                              # wheels on the lit side, turning
        x, y = P(a, vb + 0.35, 2)
        x, y = round(x), round(y)
        for (dx, dy) in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
            V.px(x + dx, y + dy, 'board')
        spoke = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)][int(u / 0.035) % 8]
        V.px(x, y, 'l3'); V.px(x + spoke[0], y + spoke[1], 'l4')
    x, y = P(1.9, vb + 0.18, 7)
    V.px(round(x), round(y), 'litC'); V.px(round(x) + 1, round(y), 'butter')   # its headlight
    V.outlined()


def crates(Cr, cv):
    for (a0, b0, a1, b1, z0, z1) in ((2.55, 3.25, 2.9, 3.6, 0, 12), (2.62, 3.3, 2.88, 3.56, 12, 21)):
        box(Cr, cv, a0, b0, a1, b1, z0, z1,
            lambda a, z, x, y, a0=a0, a1=a1, z0=z0, z1=z1: 'crate3' if (z < z0 + 1 or z >= z1 - 1 or a < a0 + 0.035 or a >= a1 - 0.035) and False else
            ('crate2' if (z - z0) % 4 < 1 else ('crate0' if (a < a0 + 0.04 or z >= z1 - 1.5) else 'crate1')),
            lambda b, z, x, y, z0=z0: 'crate3' if (z - z0) % 4 < 1 else 'crate2',
            lambda a, b, x, y, a0=a0: 'crate0' if int((a - a0) / 0.07) % 2 else 'crate1')
    x, y = cv.P(3.02, 3.42)                                             # a blue drum beside them
    cylinder(Cr, round(x), round(y), 4, 10,
             lambda th, z, x_, y_: ('drum3' if 2.5 < z < 3.5 or 7 < z < 8 else ('drum0' if th > 2.3 else ('drum1' if th > 1.2 else 'drum2'))),
             lambda dx, dy, x_, y_: 'drum2' if abs(dx - 1.5) < 1 and abs(dy) < 1 else ('drum0' if dx < 0 else 'drum1'))
    Cr.outlined()


def frame(f, parts):
    cv, g, Sh, L, Rf, Lw = parts
    P = cv.P
    D = Layer(cv)
    wall_b(D, cv, B1 + 0.003, 1.05, 2.45, 0, 33, lambda a, z, x, y: door(a, z, x, y, f))
    for k in range(3):                                                  # the side windows, lit now and then
        b0 = B0 + 0.3 + k * 0.5
        wall_a(D, cv, A1 + 0.003, b0, b0 + 0.3, 17, 29,
               lambda b, z, x, y, b0=b0, k=k: glass(B1 - b, z, B1 - b0 - 0.3, B1 - b0, 17, 29, False, f in SIDE_LIT[k]))
    for k in range(3):
        b0 = B0 + 0.3 + k * 0.5
        box(D, cv, A1, b0 - 0.03, A1 + 0.06, b0 + 0.33, 15, 17, 'wS0', 'wS2', 'wS0')   # the sills
    D.outlined()
    if f in WELD:                                                       # sparks from the welder, small and fast
        r = np.random.RandomState(f)
        sx, sy = P(2.06, B1 + 0.003, 5)
        for _ in range(WELD[f]):
            D.px(sx + r.randint(-4, 5), sy + r.randint(-4, 2), ['litC', 'butter', 'wW0'][r.randint(3)])
    Ex, St = Layer(cv), Layer(cv)
    exhaust(Ex, St, cv, f)
    A = Layer(cv)
    air_top(A, cv, f)
    K = Layer(cv)
    Hk = crane(K, cv, f)
    V = Layer(cv)
    cart(V, cv, f)
    Cr = Layer(cv)
    crates(Cr, cv)
    return cv, composite(cv, [g, Sh, L, Rf, D, Lw, A, Ex, K, Hk, St, V, Cr])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('workshop-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
