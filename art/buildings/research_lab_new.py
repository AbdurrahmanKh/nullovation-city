"""Research lab, redrawn to sit beside the PixelLab buildings. The same lab: the white block with rounded corners,
a sky-blue plinth and top trim, two rows of ribbon windows on both faces, the door with the neon ticker over it, and
on the roof the AC unit with its fan and the dish sweeping all the way round, a bench on the lawn, on the original
plot. Now in its lead color: sky-blue trims with a white coping and the short shadows they cast, white panels with
seams shaded round the corners from the lit face into a cool blue-lilac shade, ribbon windows in sky-blue frames
with reflections and lit rooms, a double glass door on a step, a ticker with depth on brackets, a roof behind a
parapet with seams, a hatch and vents, a white dish with a shaded bowl and a feed horn, and a slatted bench.
Motion: the dish sweeps round on an uneven rhythm, the ticker's glyphs scroll and stutter, the fan turns, and
windows light and go dark."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, rounded_rect, circle, HX, HY
from detail import (add_colors, hn, para, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, rich_lot, ab_at,
                    cylinder, ellipse_mask, upright, lit_ramp, fixed_save, DARK)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
N, DELAY, HEIGHT = 40, 200, 164
A0, B0, A1, B1, H, RC = 1.0, 0.9, 3.15, 2.95, 57, 0.2   # the original's footprint, height and corner radius
CA, CB = (A0 + A1) / 2, (B0 + B1) / 2
TAU = 2 * math.pi
rnd = np.random.RandomState(3)                           # today's schedule of lit windows
LIT = {(row, k, side): {(s + j) % N for s in [rnd.randint(N)] for j in range(rnd.randint(4, 14))} if rnd.rand() < 0.5 else set()
       for row in range(2) for k in range(6) for side in range(2)}
GLYPHS = rnd.rand(64, 5) > 0.5                           # a strip of glyph columns that scrolls
ROWS = ((15, 25), (33, 42))
FRONT = [1.95 + k * 0.29 for k in range(4)]              # the panes, as today: on the front face along a
SIDE = [1.16 + k * 0.32 for k in range(5)]               # and on the right face along b

add_colors({
    'lW0': '#FFFFFF', 'lW1': '#F3F3FB', 'lW2': '#E4E5F2', 'lW3': '#D3D5EA', 'lW4': '#C0C3E0', 'lW5': '#A9ADD2',
    'lW6': '#9095BF',
    'sk0': '#CFE6FB', 'sk1': '#9CC7F3', 'sk2': '#6FA5DE', 'sk3': '#5282B8', 'sk4': '#3D6698',
    'rf0': '#DCDDEE', 'rf1': '#C9CBE2', 'rf2': '#B4B7D4', 'rf3': '#9EA2C4',
    'bW0': '#D7B09A', 'bW1': '#B98E79', 'bW2': '#8E6A5B',
})
WALL = ['lW0', 'lW1', 'lW2', 'lW3', 'lW4', 'lW5']
SKY = ['sk0', 'sk1', 'sk2', 'sk3', 'sk4']


def shade_of(na, nb):
    """0 on the lit front face, 1 on the right face in shade, a little below 0 where the corner turns to the light."""
    dot = (na * 0.32 + nb * 0.95) / 1.0025
    return (0.95 - dot) / 0.63


def glass(u, z, u0, u1, z0, z1, on, lit):
    """A pane: reflection streaks, the frame's shadow at its head; warm and bright when the room is lit."""
    t = (u - u0) / (u1 - u0) * 11 - (z - z0)
    if on:
        if z >= z1 - 1.5:
            return 'gold'
        return 'litC' if -3 < t < 0 else 'butter'
    if z >= z1 - 2:
        return 'g6' if lit else 'g7'
    if -4 < t < -1.5:
        return 'g1' if lit else 'g3'
    if -5.5 < t < -4.8:
        return 'g2' if lit else 'g4'
    return 'g4' if lit else 'g5'


SIDE_U = [B1 - p - 0.24 for p in SIDE][::-1]              # the side panes, left to right on screen


def ribbon(u, z, row, front, f, lit):
    """A ribbon of panes in one sky-blue frame: a lit head, mullions between the panes, a dark foot."""
    z0, z1 = ROWS[row]
    panes, w = (FRONT, 0.23) if front else (SIDE_U, 0.24)
    lo, hi = panes[0] - 0.035, panes[-1] + w + 0.035
    if not (lo <= u < hi and z0 - 1 <= z < z1 + 1):
        return None
    if z >= z1:
        return 'sk0' if lit else 'sk1'
    if z < z0:
        return 'sk3' if lit else 'sk4'
    for k, p in enumerate(panes):
        if p <= u < p + w:
            key = (row, k, 0) if front else (row, len(panes) - 1 - k, 1)
            return glass(u, z, p, p + w, z0, z1, f in LIT[key], lit)
    return 'sk1' if lit else 'sk2'


def body(a, b, z, na, nb, x, y, f):
    """The walls, round the corners: the plinth, the trim and its coping and shadow, panels with seams, ribbons."""
    t = shade_of(na, nb)
    lit = t < 0.5
    if z < 6:                                            # the sky-blue plinth: a lit top edge, a darker foot
        if z >= 5:
            return lit_ramp(t, ['sk0', 'sk0', 'sk1'], x, y)
        if z < 1:
            return lit_ramp(t, ['sk3', 'sk4'], x, y)
        return lit_ramp(t, ['sk1', 'sk2', 'sk3'], x, y)
    if z >= H - 8:                                       # the top trim, and its white coping
        if z >= H - 1:
            return lit_ramp(t, ['lW0', 'lW2', 'lW3'], x, y)
        if z >= H - 2:
            return lit_ramp(t, ['lW2', 'lW3', 'lW4'], x, y)
        if z < H - 7:
            return lit_ramp(t, ['sk2', 'sk3', 'sk4'], x, y)
        return lit_ramp(t, ['sk1', 'sk2', 'sk3'], x, y)
    if z >= H - 10:
        return lit_ramp(t, ['lW3', 'lW4', 'lW6'], x, y)   # the trim's short shadow on the wall
    if z < 7:
        return lit_ramp(t, ['lW3', 'lW4', 'lW5'], x, y)   # the plinth's lip
    front = nb >= na
    u = a if front else (B1 - b)
    if front and 1.3 <= a < 1.75 and z < 24:
        return None                                      # the door, drawn on its own
    for row in range(2):
        c = ribbon(u, z, row, front, f, lit)
        if c:
            return c
        z0 = ROWS[row][0]                                # the sill's short shadow under it
        panes, w = (FRONT, 0.23) if front else (SIDE_U, 0.24)
        if panes[0] - 0.035 <= u < panes[-1] + w + 0.035 and z0 - 3 <= z < z0 - 1:
            return lit_ramp(t, ['lW3', 'lW4', 'lW6'], x, y)
    pitch, off = (0.29, FRONT[0] - 0.03) if front else (0.32, SIDE_U[0] - 0.04)
    if (z - 7) % 13 < 1 or (u - off) % pitch < 0.013:
        return lit_ramp(t, ['lW2', 'lW4', 'lW5'], x, y)   # the panels' seams
    if t < -0.02:
        return 'lW0'                                     # where the corner turns to the light
    tt = t + (0.08 if hn(x, y, 8) < 0.03 else 0)
    return lit_ramp(tt, ['lW1', 'lW2', 'lW3', 'lW4'], x, y)


def door(a, z, x, y):
    """A double glass door in a sky-blue frame, push bars across it, the glass catching a reflection."""
    if not (1.3 <= a < 1.75 and z < 24):
        return None
    if z >= 23 or a < 1.34:
        return 'sk1' if z >= 23 or a < 1.32 else 'sk2'
    if a >= 1.71:
        return 'sk3'
    if z < 1:
        return 'sk3'
    if abs(a - 1.525) < 0.018:
        return 'sk2'                                     # the meeting stiles
    if 9 <= z < 10:
        return 'lW0' if a < 1.525 else 'lW3'             # the push bars
    leaf0 = 1.34 if a < 1.525 else 1.54
    t = (a - leaf0) / 0.17 * 8 - z * 0.4
    if z >= 21:
        return 'g6'
    if -1.5 < t < 1.2:
        return 'g1'
    return 'g4' if a < 1.525 else 'g5'


def roof(x, y):
    a, b = ab_at(cv_, x, y, H)
    qa, qb = abs(a - CA) - (A1 - A0) / 2 + RC, abs(b - CB) - (B1 - B0) / 2 + RC
    d = math.hypot(max(qa, 0), max(qb, 0)) + min(max(qa, qb), 0) - RC      # 0 on the edge, negative inside
    if d > -0.06:
        return 'lW0' if (a > CA or b > CB) else 'lW1'    # the coping
    if d > -0.12:
        if b < CB and qb > qa:
            return 'lW2'                                 # the back parapet's inner face, in the light
        if a < CA and qa >= qb:
            return 'rf3'                                 # the left one's, in shade
    if d > -0.16 and a < CA and qa >= qb - 0.04:
        return 'rf2'                                     # its shadow on the roof
    if (a - A0) % 0.32 < 0.03:
        return 'rf2'                                     # the membrane's seams
    if (a - A0) % 0.32 < 0.055:
        return 'rf0'
    return 'rf1' if hn(x, y, 12) > 0.03 else 'rf2'


def roof_things(R_, cv):
    P = cv.P
    box(R_, cv, 2.55, 2.25, 2.85, 2.55, H, H + 2, 'lW2', 'lW4',          # a hatch
        lambda a, b, x, y: 'lW1' if (a < 2.58 or b < 2.28) else 'rf0')
    for (a, b) in ((2.75, 1.25), (2.95, 1.75)):                          # two vent pipes with caps
        x, y = P(a, b, H)
        cylinder(R_, round(x), round(y), 2, 5, lambda th, z, x_, y_: 'lW1' if th > 1.6 else 'lW4', 'inkS')
        cylinder(R_, round(x), round(y) - 5, 3, 2, lambda th, z, x_, y_: 'lW0' if th > 1.6 else 'lW3', 'lW1')
    box(R_, cv, 2.08, 1.48, 2.32, 1.72, H, H + 2, 'lW3', 'lW5', 'lW2')  # the dish's base plate
    # the AC unit: a grille on its faces, a coping round its lid, the fan turning (drawn each frame)
    box(R_, cv, 1.3, 2.15, 1.85, 2.6, H, H + 10,
        lambda a, z, x, y: 'lW4' if (H + 2 < z < H + 8 and int(z) % 2 == 0 and 1.36 < a < 1.79) else ('lW0' if z >= H + 9 else 'lW1'),
        lambda b, z, x, y: 'lW6' if (H + 2 < z < H + 8 and int(z) % 2 == 0 and 2.2 < b < 2.55) else ('lW3' if z >= H + 9 else 'lW4'),
        None)
    R_.outlined()


def ac_top(L, cv, f):
    P = cv.P
    ca, cb = 1.575, 2.375
    ph = TAU * 5 * f / N

    def lid(a, b, x, y):
        da, db = (a - ca) / 0.19, (b - cb) / 0.19
        d = math.hypot(da, db)
        if d < 1:
            if d < 0.22:
                return 'lW2'
            ang = (math.atan2(db, da) + ph) % (TAU / 3)
            return 'lW5' if ang < 0.9 else 'inkS'
        if d < 1.15:
            return 'lW4'
        return 'lW0' if (a < 1.34 or b < 2.19) else 'lW2'
    flat(L, cv, 1.3, 2.15, 1.85, 2.6, H + 10, lid)
    L.outlined()


def dish(D, cv, f):
    """The dish on its mast, sweeping round on an uneven rhythm: a white rim, a bowl shaded as a hollow, a feed horn
    with a cyan tip; turned away, its back shell and the ring that holds it."""
    P = cv.P
    ca, cb, cz = 2.2, 1.6, H + 18
    th = TAU * f / N + 0.35 * math.sin(TAU * f / N)       # all the way round, slower on one side
    el = math.radians(38)
    n = (math.cos(el) * math.cos(th), math.cos(el) * math.sin(th), math.sin(el))
    u = (-math.sin(th), math.cos(th), 0.0)
    v = (-math.sin(el) * math.cos(th), -math.sin(el) * math.sin(th), math.cos(el))
    ZS = 30

    def scr(pa, pb, pz):
        return P(ca + pa, cb + pb, cz + pz * ZS)
    for z in range(H + 2, cz - 3):                       # the mast, lit on its left
        x, y = P(ca, cb, z)
        D.px(x - 1, y, 'lW1'); D.px(x, y, 'lW3'); D.px(x + 1, y, 'lW5')
    x, y = P(ca, cb, cz - 3)
    for dx in range(-2, 3):
        D.px(x + dx, y, 'lW4' if dx > 0 else 'lW2')
    c0 = scr(0, 0, 0)
    U = (scr(*u)[0] - c0[0], scr(*u)[1] - c0[1])
    V = (scr(*v)[0] - c0[0], scr(*v)[1] - c0[1])
    Nn = (scr(*n)[0] - c0[0], scr(*n)[1] - c0[1])
    det = U[0] * V[1] - U[1] * V[0]
    facing = n[0] + n[1] > -0.2                           # its face shows when turned toward us
    R0 = 0.51

    def disc(off, rmax, fn):
        cx, cy = c0[0] + Nn[0] * off, c0[1] + Nn[1] * off
        ext = rmax * max(math.hypot(*U), math.hypot(*V)) + 2
        for yy in range(int(cy - ext), int(cy + ext) + 1):
            for xx in range(int(cx - ext), int(cx + ext) + 1):
                dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
                if abs(det) < 1e-6:
                    continue
                p = (dx * V[1] - dy * V[0]) / det
                q = (U[0] * dy - U[1] * dx) / det
                r = math.hypot(p, q)
                if r <= rmax:
                    c = fn(p / R0, q / R0, r / R0, xx, yy)
                    if c:
                        D.px(xx, yy, c)
    if facing:
        disc(-0.09, R0 * 0.9, lambda p, q, r, x, y: 'lW5')                     # the back shell's edge
        disc(0, R0, lambda p, q, r, x, y: ('lW0' if (p * 0.6 + q * 0.8) > 0.2 else ('lW1' if p * 0.6 + q * 0.8 > -0.5 else 'lW3')) if r > 0.86 else
             ('lW4' if r > 0.8 else (('lW1' if (p * 0.55 + q * 0.83) < -0.35 + 0.25 * r else ('lW2' if (p * 0.55 + q * 0.83) < 0.25 else 'lW4'))
                                     if r > 0.18 else 'lW5')))
        fx, fy = c0[0] + Nn[0] * 0.38, c0[1] + Nn[1] * 0.38            # the feed horn on its arm
        D.line(c0[0], c0[1], fx, fy, 'lW5')
        D.px(fx, fy - 1, 'neonC'); D.px(fx + 1, fy - 1, 'neonC'); D.px(fx, fy, 'g1')
    else:
        disc(0, R0, lambda p, q, r, x, y: 'lW1' if r > 0.9 else 'lW3')                  # the rim, seen past the shell
        disc(-0.07, R0 * 0.9, lambda p, q, r, x, y: ('lW2' if q > 0.15 else ('lW3' if q > -0.4 else 'lW4')) if r > 0.3 else 'lW5')
        disc(-0.12, R0 * 0.28, lambda p, q, r, x, y: 'lW4' if r > 0.7 else 'lW6')    # the hub that holds it
    D.outlined()


def ticker(S, cv, f):
    """The neon ticker over the door, on two brackets: a dark board with depth, a pink tube frame round it, cyan
    glyphs scrolling left and stuttering now and then."""
    P = cv.P
    s0, s1, z0, z1 = 1.22, 1.86, 26, 37
    bf = B1 + 0.07
    for a in (1.3, 1.78):                                  # the brackets
        box(S, cv, a - 0.015, B1, a + 0.015, bf, z0 + 3, z0 + 4, 'lW3', 'lW5', 'lW2')
    box(S, cv, s0, B1 + 0.02, s1, bf, z0, z1, 'inkS', 'board', 'boardHi')
    stutter = f in (11, 12, 27)
    dim = f in (12, 28)
    tube = 'rose' if dim else 'neonP'

    def face(a, z, x, y):
        inside = s0 + 0.035 <= a < s1 - 0.035
        if inside and (z1 - 2 <= z < z1 - 1 or z0 + 1 <= z < z0 + 2):
            return tube
        if (s0 + 0.02 <= a < s0 + 0.05 or s1 - 0.05 <= a < s1 - 0.02) and z0 + 1 <= z < z1 - 1:
            return tube
        if z >= z1 - 1:
            return 'boardHi'
        return 'inkS'
    wall_b(S, cv, bf, s0, s1, z0, z1, face)
    off = (f if not stutter else f - 2) % 64
    cols = 15
    for c in range(cols):
        col = GLYPHS[(off + c) % 64]
        a = s0 + 0.075 + c * (s1 - s0 - 0.15) / cols
        for r in range(5):
            if col[r]:
                x, y = P(a, bf + 0.001, z0 + 3 + r * 1.4)
                S.px(x, y, 'neonC' if (c + f) % 9 else 'g0')
    S.outlined()


def bench(Bn, cv):
    """A slatted bench on the lawn, lit on its top, dark iron legs."""
    a, b = 1.95, 3.4
    for aa in (a + 0.03, a + 0.27):
        box(Bn, cv, aa, b, aa + 0.03, b + 0.11, 0, 4, 'l7', 'l8', 'l6')
    for (bb, c0, c1) in ((b, 'bW0', 'bW1'), (b + 0.055, 'bW0', 'bW1')):
        box(Bn, cv, a, bb, a + 0.33, bb + 0.045, 4, 5, c1, 'bW2', c0)
    for aa in (a + 0.03, a + 0.27):
        box(Bn, cv, aa, b - 0.01, aa + 0.03, b + 0.01, 5, 10, 'l7', 'l8', 'l6')
    for z in (6.5, 9):
        box(Bn, cv, a, b - 0.01, a + 0.33, b + 0.015, z, z + 1.5, 'bW0', 'bW1', 'bW0')
    Bn.outlined()


def static_parts():
    global cv_
    cv = Canvas(300)
    cv_ = cv
    P = cv.P
    lawns = [(0, 3.1, 1.3, 4), (1.8, 3.1, 4, 4), (0, 0, 0.9, 3.1)]
    shrubs = [(0.45, 1.0), (0.5, 2.3), (2.7, 3.55), (3.5, 3.5)]
    g, Sh = rich_lot(cv, lawns=lawns, shrubs=shrubs, seed=3)
    sh = shadow_mask(cv, cast(cv, rect(A0 + 0.05, B0 + 0.05, A1 - 0.05, B1 - 0.05), H))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    x, y = P(2.1, 3.45)
    sh |= ellipse_mask(cv, x + 4, y, 8, 3)
    darken(g, sh)
    L = Layer(cv)
    L.poly([P(a, b, H) for (a, b) in rounded_rect(A0, B0, A1, B1, RC, 10)], roof)
    R_ = Layer(cv)
    roof_things(R_, cv)
    Bn = Layer(cv)
    bench(Bn, cv)
    return cv, g, Sh, L, R_, Bn


def frame(f, parts):
    cv, g, Sh, L0, R_, Bn = parts
    P = cv.P
    L = Layer(cv)
    L.c = L0.c.copy()
    upright(L, cv, rounded_rect(A0, B0, A1, B1, RC, 10), 0, H, lambda a, b, z, na, nb, x, y: body(a, b, z, na, nb, x, y, f))
    wall_b(L, cv, B1 + 0.002, 1.3, 1.75, 0, 24, door)
    box(L, cv, 1.25, B1, 1.8, B1 + 0.1, 0, 1.5, 'lW1', 'lW4', 'lW0')     # the step
    L.outlined()
    A = Layer(cv)
    ac_top(A, cv, f)
    S = Layer(cv)
    ticker(S, cv, f)
    D = Layer(cv)
    dish(D, cv, f)
    return cv, composite(cv, [g, Sh, L, R_, A, S, D, Bn])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('research-lab-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
