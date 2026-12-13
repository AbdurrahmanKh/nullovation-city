"""Habitat pod, redrawn to sit beside the PixelLab buildings. The same pod: the lavender banded pod under its dome, a
violet belt with rivets where they meet, four portholes glowing on and off, the airlock with its door and a light
strip, the antenna on top, the solar panel on its post, a cyan hover glow round its foot and a hologram flickering by
the door, on the original plot. Now with material: a pod shaded round its curve, in three bands of panels with seams
and a ring of feet, a dome of panels between ribs with a gloss on its lit shoulder, portholes in violet rings with
glass that reflects or glows warm, an airlock of panels with a framed door, a keypad and a vent on its roof, a solar
panel of cells in a white frame, a projector for the hologram, and the hover glow spilling on the ground.
Motion: the hologram turns as a wireframe globe and glitches now and then, the hover glow runs round the foot and
breathes on the ground, the vent puffs vapor, the portholes glow on and off and the antenna blinks."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, circle, HX, HY
from shapes import dome, LIGHT as L3
from detail import (add_colors, hn, para, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, rich_lot, ab_at,
                    cylinder, ellipse_mask, upright, lit_ramp, puff, fixed_save, DARK)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
N, DELAY, HEIGHT = 40, 200, 136
CA, CB, RT, HW_, HD = 2.15, 1.95, 0.97, 29, 29          # the original's centre, radius, wall height and dome rise
RXP = RT * HX * math.sqrt(2)                             # the pod's half-width on screen
TAU = 2 * math.pi
PORTS = (-52, -18, 16, 50)

add_colors({
    'pd0': '#F7F3FF', 'pd1': '#E7DFFC', 'pd2': '#D4C8F8', 'pd3': '#BEADF2', 'pd4': '#A693E4', 'pd5': '#8E7BD0',
    'pd6': '#7564B8', 'pd7': '#5C4D98',
    'pv0': '#2F9DB0',
})
RAMP = ['pd0', 'pd1', 'pd2', 'pd3', 'pd4', 'pd5', 'pd6', 'pd7']
LH = (-0.54, 0.84)                                       # the light, in the plot plane: from the left on screen


def tone(t, x, y, cols=RAMP):
    return lit_ramp(t, cols, x, y)


def wall(a, b, z, na, nb, x, y, f):
    """The pod's wall: three bands of panels, seams between them lit on their lower lip, panel joints round it,
    the violet belt with rivets at the top, and the hover glow at its foot, a brighter run going round."""
    dot = na * LH[0] + nb * LH[1]
    t = 0.1 + (1 - dot) * 0.42
    az = math.degrees(math.atan2(nb, na))
    if z < 3:
        run = (az + 360 * f / N * 1.0) % 120
        if run < 14:
            return 'g0' if z >= 1 else 'g1'
        return 'neonC' if (z >= 1 or (x + f) % 2) else 'g2'
    if z < 4:
        return tone(t + 0.25, x, y, ['pd3', 'pd5', 'pd7'])                 # the skirt's shadow over the glow
    if z >= HW_ - 3:                                                        # the belt
        if z >= HW_ - 1:
            return tone(t, x, y, ['pd2', 'pd3', 'pd5'])
        if z < HW_ - 2.5:
            return tone(t, x, y, ['pd6', 'pd7'])
        if int(x) % 6 == 0:
            return tone(t, x, y, ['pd1', 'pd2', 'pd3'])                     # rivets
        return tone(t, x, y, ['pd4', 'pd5', 'pd6'])
    for zs in (11, 20):                                                     # the seams
        if zs <= z < zs + 1:
            return tone(t + 0.22, x, y)
        if zs - 1 <= z < zs:
            return tone(t - 0.12, x, y)
    band = 0.1 if z < 11 else (0.0 if z < 20 else 0.05)
    if (az + 7) % 30 < 2.2:
        return tone(t + band + 0.13, x, y)                                  # panel joints round the wall
    if hn(x, y, 4) < 0.025:
        band += 0.1
    return tone(t + band, x, y)


def dome_color(n, p, x, y):
    """The dome: panels between meridian ribs and a ring rib, shaded round it, a gloss on its lit shoulder, a cap."""
    a, b, z = p
    ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    nn = (n[0] / ln, n[1] / ln, n[2] / ln)
    d = nn[0] * L3[0] + nn[1] * L3[1] + nn[2] * L3[2]
    t = 0.08 + (1 - d) * 0.5
    el = math.degrees(math.asin(max(-1, min(1, nn[2]))))
    az = math.degrees(math.atan2(nn[1], nn[0]))
    if el < 5:
        return tone(t, x, y, ['pd2', 'pd3', 'pd5', 'pd6'])                  # the belt runs on round the dome's foot
    if el > 80:
        return 'pd1' if d > 0.7 else 'pd3'                                  # the cap round the antenna
    if 78 < el <= 80:
        return 'pd5'
    if d > 0.93 and el < 60:
        return 'pd0'                                                        # the gloss
    w = 2.0 / max(0.25, math.cos(math.radians(el)))
    if (az + 7) % 30 < w:
        return tone(t + 0.14, x, y)                                         # the meridian ribs
    if abs(el - 42) < 1.6:
        return tone(t + 0.14, x, y)                                         # a ring rib
    if abs(el - 44.5) < 1.0:
        return tone(t - 0.1, x, y)                                          # its lit upper lip
    return tone(t, x, y)


def portholes(Pt, cv, f):
    """Four portholes in violet rings, glowing warm two at a time, or glass reflecting when dark."""
    P = cv.P
    cx, _ = P(CA, CB)
    for i, ang in enumerate(PORTS):
        px_ = cx + RXP * math.sin(math.radians(ang))
        py_ = P(CA, CB, 15)[1] + RXP / 2 * math.cos(math.radians(ang))
        sq = max(0.55, math.cos(math.radians(ang)))
        on = (i + f // 5) % 3 != 0
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                X, Y = (dx + 0.5) / sq, dy + 0.5
                d = math.hypot(X, Y)
                if d > 4.6:
                    continue
                if d > 3.2:
                    col = 'pd3' if X + Y < -1.5 else ('pd5' if X + Y < 2 else 'pd7')
                elif on:
                    col = 'litC' if (X + Y < -1.2) else ('butter' if Y < 1.6 else 'gold')
                else:
                    col = 'g1' if -1.8 < X - Y < -0.4 and Y < 1 else ('g4' if Y < 0.5 else 'g5')
                Pt.px(px_ + dx, py_ + dy, col)
    Pt.outlined()


def airlock(A, cv, f):
    """The airlock: panels on a lilac frame, a framed door with a round window, a light strip over it, a keypad,
    a step; on its roof a vent pipe."""
    a0, a1, b0, b1, h = 1.55, 2.25, 2.75, 3.15, 19

    def left(a, z, x, y):
        if z >= h - 2:
            return 'pd0' if z >= h - 1 else 'pd1'
        if z < 2:
            return 'pd4' if z >= 1 else 'pd5'
        if 1.75 <= a < 2.05 and z < 15:                                    # the door, in its frame
            if a < 1.78 or z >= 14:
                return 'pd0'
            if a >= 2.02:
                return 'pd5'
            if abs(a - 1.9) * HX < 2.6 and abs(z - 10) < 2.6:
                du, dz = (a - 1.9) * HX, z - 10
                return 'g1' if du + dz < -0.5 else ('g3' if du < 1 else 'g4')    # its round window
            return 'pd2' if a < 1.81 else ('pd3' if z > 2 else 'pd4')
        if 2.1 <= a < 2.16 and 7 <= z < 11:
            return 'neonC' if (z >= 9 and (f // 4) % 3) else ('pd6' if z < 9 else 'g4')   # the keypad
        if (a - a0) % 0.18 < 0.025 or int(z - 2) % 8 == 7:
            return 'pd3'
        return 'pd1' if hn(x, y, 9) > 0.03 else 'pd2'

    def right(b, z, x, y):
        if z >= h - 2:
            return 'pd3' if z >= h - 1 else 'pd4'
        if z < 2:
            return 'pd6'
        if (b1 - b) % 0.18 < 0.025 or int(z - 2) % 8 == 7:
            return 'pd6'
        return 'pd4' if hn(x, y, 10) > 0.03 else 'pd5'
    box(A, cv, a0, b0, a1, b1, 0, h, left, right,
        lambda a, b, x, y: 'pd0' if (a < a0 + 0.04 or b > b1 - 0.04) else ('pd1' if a < a1 - 0.04 and b > b0 + 0.05 else 'pd2'))
    box(A, cv, 1.73, b1, 2.07, b1 + 0.1, 0, 1.5, 'pd2', 'pd4', 'pd1')                 # the step
    A.outlined()
                                                                      # the light strip over the door
    on = (f // 3) % 4 != 0
    x0, y0 = cv.P(1.72, b1 + 0.004, 17)
    x1, y1 = cv.P(2.08, b1 + 0.004, 17)
    A.line(x0, y0, x1, y1, 'neonP' if on else 'pd4')
    A.line(x0, y0 + 1, x1, y1 + 1, 'p0' if on else 'pd3')


def breather(Br, cv):
    """A breather pipe up the pod's right flank, on brackets, a cap on top; it puffs vapor."""
    x, y = cv.P(2.92, 1.28)
    x, y = round(x), round(y)
    cylinder(Br, x + 0.5, y, 2.6, 3, lambda th, z, x_, y_: 'pd2' if th > 1.6 else 'pd5', 'pd1')
    for z in range(3, 44):
        Br.px(x - 1, y - z, 'pd1'); Br.px(x, y - z, 'pd3'); Br.px(x + 1, y - z, 'pd5')
        if z in (12, 30):
            Br.px(x - 1, y - z, 'pd5'); Br.px(x, y - z, 'pd6'); Br.px(x + 1, y - z, 'pd7')
    cylinder(Br, x + 0.5, y - 44, 3, 2, lambda th, z, x_, y_: 'pd1' if th > 1.6 else 'pd4', 'inkS')
    Br.outlined()
    return (x, y - 47)


def vapor(St, top, f, ymin):
    """Vapor from the vent, in puffs now and then, rising and leaning right."""
    x, y = top
    for k in range(5):
        t = (f / N * 2 + k / 5) % 1.0
        if t > 0.9:
            continue
        r = 1.6 + 3.8 * math.sqrt(t)
        yy = max(y - 2 - 26 * t, ymin + r)
        puff(St, x + 1 + 16 * t + 1.2 * math.sin(TAU * f / N + k), yy, r, fade=max(0.0, (t - 0.45) * 1.9),
             seed=k, ymin=ymin)


def antenna(T, cv, f):
    tx, ty = cv.P(CA, CB, HW_ + HD)
    tx, ty = round(tx), round(ty)
    for z in range(0, 11):
        T.px(tx, ty - z, 'pd3'); T.px(tx + 1, ty - z, 'pd6')
    for dx in (-2, -1, 2, 3):
        T.px(tx + dx, ty - 6, 'pd4' if dx < 0 else 'pd6')
    on = (f // 4) % 2 == 0
    for dx, dy in ((0, -11), (1, -11), (0, -12), (1, -12)):
        T.px(tx + dx, ty + dy, ('neonP' if (dx, dy) != (0, -12) else 'p0') if on else ('pd5' if dx else 'pd4'))
    T.outlined()


def solar(Sp, cv):
    """The solar panel on its post: a white frame, teal cells with a reflection, its thickness underneath."""
    sx, sy = cv.P(3.35, 1.05)
    sx, sy = round(sx), round(sy)
    for z in range(0, 14):
        Sp.px(sx, sy - z, 'pd3'); Sp.px(sx + 1, sy - z, 'pd6')
    for dx in range(-2, 4):
        Sp.px(sx + dx, sy, 'pd5' if dx > 0 else 'pd3')
    c0, c1, c2, c3 = (sx - 13, sy - 17), (sx + 2, sy - 25), (sx + 13, sy - 19), (sx - 2, sy - 11)
    for k in range(1, 3):                                   # its edge, seen under the front rim
        Sp.line(c0[0], c0[1] + k, c3[0], c3[1] + k, 'pd5')
        Sp.line(c3[0], c3[1] + k, c2[0], c2[1] + k, 'pd6')

    def cell(u, v, x, y):
        if u < 0.06 or v < 0.08:
            return 'pd0'
        if u > 0.95 or v > 0.92:
            return 'pd3'
        if (u * 4) % 1 < 0.1 or (v * 3) % 1 < 0.12:
            return 'pd2'
        t = u * 1.2 - v
        if -0.15 < t < 0.05:
            return 'g1'
        return 'teal' if v < 0.5 else 'dteal'
    para(Sp, c0, c1, c3, lambda u, v, x, y: cell(u, v, x, y))
    Sp.outlined()


def hologram(Hg, cv, f):
    """A projector on a small pedestal by the door, throwing a turning wireframe globe in pink and cyan, scanlines
    through it; now and then it glitches sideways or drops out."""
    P = cv.P
    bx, by = P(1.35, 3.3)
    bx, by = round(bx), round(by)
    cylinder(Hg, bx + 0.5, by, 3, 3, lambda th, z, x_, y_: 'pd2' if th > 1.6 else 'pd5', 'pd1')
    cylinder(Hg, bx + 0.5, by - 3, 2, 1, 'pd6', lambda dx, dy, x_, y_: 'neonC')
    Hg.outlined()
    if f % 9 == 4 or f in (21, 22):
        return
    glitch = 2 if f in (13, 31) else 0
    cx, cy = bx + 0.5 + glitch, by - 17
    r = 8.2
    ph = TAU * f / N * 2
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        if (y + f) % 4 == 0:
            continue                                        # scanlines
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            X, Y = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
            d = X * X + Y * Y
            if d > 1.0:
                continue
            Z = math.sqrt(max(0.0, 1 - d))
            lon = (math.atan2(X, Z) + ph) % (TAU / 4)
            lat = math.asin(max(-1, min(1, -Y)))
            line = lon < 0.24 or abs(lat) < 0.08 or abs(abs(lat) - 0.72) < 0.08 or d > 0.74
            if line:
                Hg.px(x, y, 'neonP' if (d > 0.74 or abs(lat) < 0.08) else 'neonC')
            elif (x + y) % 2 == 0 and (x // 2 + y) % 2 == 0:
                Hg.px(x, y, 'g1')                            # a faint body of light
    for k in range(5):                                       # the beam up from the lens
        Hg.px(bx + (k % 2), by - 4 - k, 'g1' if (k + f) % 2 else 'neonC')


def static_parts():
    cv = Canvas(260)
    P = cv.P
    lawns = [(0, 3.1, 1.75, 4), (2.25, 3.1, 4, 4), (0, 0, 0.9, 3.1)]
    shrubs = [(0.45, 1.3), (3.3, 3.5), (0.6, 3.6)]
    g, Sh = rich_lot(cv, lawns=lawns, shrubs=shrubs, seed=2)
    sh = shadow_mask(cv, cast(cv, [(CA + RT * 0.8 * math.cos(t), CB + RT * 0.8 * math.sin(t)) for t in np.linspace(0, TAU, 32, endpoint=False)], 44))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    sh |= shadow_mask(cv, cast(cv, rect(1.55, 2.75, 2.25, 3.15), 19))
    x, y = P(3.35, 1.05)
    sh |= ellipse_mask(cv, x + 8, y - 2, 10, 3)
    x, y = P(1.35, 3.3)
    sh |= ellipse_mask(cv, x + 3, y, 4, 1.6)
    darken(g, sh)
    Sp = Layer(cv)
    solar(Sp, cv)
    return cv, g, Sh, Sp


def ground_glow(g, cv, f):
    """The hover glow on the ground round the foot, breathing in and out."""
    P = cv.P
    cx, cy = P(CA, CB)
    br = 0.5 + 0.5 * math.sin(TAU * f / N)
    rx, ry = RXP + 4 + 3 * br, RXP / 2 + 2 + 1.5 * br
    table = {'tile': 'gm', 'tileHi': 'g1', 'tileLo': 'gm', 'joint': 'gs', 'shTile': 'gs', 'shTile2': 'gs',
             'rim': 'g1', 'grass1': 'g3', 'grass2': 'g4', 'grass3': 'g4', 'grass4': 'g5', 'grass0': 'g2', 'grass5': 'g5'}
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2
            if d > 1 or y < cy - 2:
                continue
            e = (d - 0.72) / 0.28                          # 0 at the foot, 1 at the glow's edge
            if e < 0.35 or hn(x, y, 41) > 1 - e:
                n = g.get(x, y)
                if n in table:
                    g.px(x, y, table[n])


def frame(f, parts):
    cv, g0, Sh, Sp = parts
    P = cv.P
    g = Layer(cv)
    g.c = g0.c.copy()
    ground_glow(g, cv, f)
    L = Layer(cv)
    upright(L, cv, circle(CA, CB, RT, 120), 0, HW_, lambda a, b, z, na, nb, x, y: wall(a, b, z, na, nb, x, y, f))
    dome(L, cv, CA, CB, HW_, RT, dome_color, zs=HD / RT)
    L.outlined()
    Pt = Layer(cv)
    portholes(Pt, cv, f)
    T = Layer(cv)
    antenna(T, cv, f)
    A = Layer(cv)
    airlock(A, cv, f)
    Br = Layer(cv)
    top = breather(Br, cv)
    St = Layer(cv)
    vapor(St, top, f, cv.h - HEIGHT + 2)
    Hg = Layer(cv)
    hologram(Hg, cv, f)
    return cv, composite(cv, [g, Sh, Sp, L, Pt, T, Br, A, St, Hg])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('habitat-pod-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
