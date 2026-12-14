"""Comms spire, redrawn to sit beside the PixelLab buildings. The same spire: a banded drum, a very tall violet needle
tapering to a point with beacons blinking up it in turn, lit slits here and there, the glowing antenna ring near the
top with its spokes and antenna tips, and the equipment shed, on the original lot with its three lawns, its path and
shrubs. Built as the Decision Wizard's PixelLab spire stands (his note: "learn just a bit from the structure of the
spire we made with pixel lab"): the needle slender, flaring out in a curve at its foot onto a tier with a recessed
band, faceted with two seams, a slim ring round it at each band with gold bolts at its ends, and small lights running
up the seams. From the top band up, the needle and ring as round 3 drew them ("I like the top part you made, keep
it"). A drum with a stone plinth, bands, seams and a door at the end of the path, a shed with siding, a door, a lamp
and a dish on its roof, and lilac paving in tiles with lawns, tufts and flowers.
Motion: the antenna ring turns slowly, its spokes and tips passing behind the needle and in front; a broadcast ripple
rings out from it now and then and fades; the beacons blink up the needle in turn; lights run up the seams; a glow
chases round the ring; the dish on the shed pans to and fro; the slits light and go dark."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, prism, rounded_rect, circle, composite, ramp, HX, HY, ID, NAME
from detail import (add_colors, hn, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, ab_at, DARK,
                    rich_lot, cylinder, ellipse_mask, fixed_save)
from detail3 import report
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked

N, DELAY, HEIGHT = 40, 200, 329
TOP, RING_Z, RX, RY = 245, 199, 23, 9.6                 # the needle's height over the drum, the ring, as before
COLLARS = (30, 68, 104, 138, 171)
BEACONS = (42, 88, 134, 180, TOP)
TAU = 2 * math.pi
rnd = np.random.RandomState(8)
WINDOWS = [(int(z), int(side), rnd.rand()) for z, side in zip(rnd.randint(8, 186, 16), rnd.randint(0, 2, 16))]

add_colors({
    'tw0': '#FFFFFF', 'vl0': '#F3EFFF', 'vl1': '#E0D8FB', 'vl2': '#CDC1F8', 'vl3': '#B7A5F0', 'vl4': '#A390E2',
    'vl5': '#8E7BD0', 'vl6': '#7A67C2', 'vl7': '#6F5DB4', 'vl8': '#54468F',
    'stone0': '#D9CFE6', 'stone1': '#BDB0D2', 'stone2': '#9C8DB8', 'stone3': '#7E6F9E',
    'ts0': '#D4CBE3', 'ts1': '#BFB3D3', 'ts2': '#A99BC2', 'ts3': '#8E80AB',
})
NEEDLE = ['vl0', 'vl1', 'vl1', 'vl2', 'vl3', 'vl4', 'vl5', 'vl6', 'vl7']
STEP = {'tw0': 'vl1', 'vl0': 'vl2', 'vl1': 'vl2', 'vl2': 'vl3', 'vl3': 'vl4', 'vl4': 'vl5', 'vl5': 'vl6', 'vl6': 'vl7',
        'vl7': 'vl8', 'vl8': 'vl8'}


KEEP = COLLARS[-1]                                       # from the top band up, the needle as round 3 drew it ("I like the top part")
TIER_H, TIER_R = 9, 22                                   # the tier the needle stands on, over the drum


def taper(z):
    return max(1.9, 12.4 - z / 22)


def width(z):
    """The needle's half width: slender, narrowing gently up to the top band and flaring out in a curve at its foot,
    as the Decision Wizard's spire stands; from the top band up, as before."""
    if z >= KEEP:
        return taper(z)
    u = 1 - z / KEEP
    return taper(KEEP) + (KEEP - z) / 44 + 10.5 * u ** 6


def needle(S, cx, cy0, f):
    """The needle, row by row from the tier up, as the Decision Wizard's spire is built: faceted, two seams running up
    it, lit on the left with a bright line and shaded on the right; at each band a ring round it, curving with the
    round, a lit edge over two dark rows, gold lights at its ends and between; two columns of small lights up the seams,
    running upward; slits lit warm. From the top band up, as round 3 drew it."""
    rings = {}                                                   # each band's ring, per column: how far it dips there
    for zc in COLLARS[:-1]:
        w = width(zc) + 1                                        # a slim collar, a pixel proud of the shaft
        for x in range(round(cx - w), round(cx + w)):
            nx = (x + 0.5 - cx) / w
            rings[x, zc] = round(0.5 * w * 0.45 * (1 - nx * nx) ** 0.5)
    for (x, zc), dip in rings.items():                           # its ends, outside the shaft, drawn here
        w = width(zc) + 1
        nx = (x + 0.5 - cx) / w
        if abs(x + 0.5 - cx) >= width(zc):
            end = 'butter' if (zc // 30 + f // 6 + (nx > 0)) % 5 else 'goldDk'
            S.px(x, cy0 - zc + dip, end); S.px(x, cy0 - zc + dip + 1, 'vl7' if nx > 0 else 'vl6')
            S.px(x, cy0 - zc + dip - 1, 'vl1' if nx < 0 else 'vl4')
    wb = width(TIER_H)                                           # its foot stands on the tier round, not cut flat:
    for x in range(round(cx - wb), round(cx + wb)):              # each column runs down to the foot's curve on the tier's top
        nx = (x + 0.5 - cx) / wb
        yb = cy0 - TIER_H + wb * 0.5 * (1 - nx * nx) ** 0.5
        t = (nx + 0.75) / 1.75
        for y in range(int(cy0 - TIER_H), int(yb) + 1):
            col = 'vl1' if nx < -0.82 else ('tw0' if -0.62 < nx < -0.42 else ramp(t, NEEDLE, x, y))
            S.px(x, y, STEP[col] if y >= int(yb) else col)        # a shade where it meets the tier
    for z in range(TIER_H, TOP):
        w = width(z)
        y = cy0 - z
        for x in range(round(cx - w), round(cx + w)):
            nx = (x + 0.5 - cx) / w
            t = (nx + 0.75) / 1.75
            col = 'vl1' if nx < -0.82 else ('tw0' if -0.62 < nx < -0.42 and z < KEEP else ramp(t, NEEDLE, x, y))
            if z < KEEP:
                seam = abs(nx + 0.3) < 0.55 / w or abs(nx - 0.36) < 0.55 / w
                if seam:
                    col = STEP[col]                                  # the facets' seams
                band = None
                for zc in COLLARS[:-1]:
                    d = (zc - rings.get((x, zc), 0)) - z               # rows below the ring's top at this column
                    if -1 <= d <= 1:
                        band = (zc, d)
                if band:
                    zc, d = band
                    if d == -1:
                        col = 'tw0' if nx < -0.2 else ('vl1' if nx < 0.4 else 'vl3')    # the ring's lit edge
                    else:
                        col = ('vl7' if nx < -0.3 else 'vl8') if d == 0 else ('vl6' if nx < -0.3 else 'vl7')
                        if d == 0 and (abs(nx + 0.82) < 0.6 / w or abs(nx - 0.78) < 0.6 / w or abs(nx + 0.1) < 0.6 / w):
                            on = (zc // 30 + f // 6 + (nx > 0)) % 5 != 0
                            col = 'butter' if on else 'goldDk'                     # gold lights on the ring
                elif seam and z % 6 == 0 and not any(abs(z - c) < 5 for c in COLLARS):
                    lit = ((z // 6) - f + (3 if nx > 0 else 0)) % 8 < 2
                    col = 'butter' if lit else 'gold'                   # small lights up the seams, running upward
            S.px(x, y, col)
        for (wz, side, ph) in WINDOWS:                             # slits, lit warm now and then, low down where it is wide
            if z == wz and w > 7 and z < KEEP and not any(abs(z - c) < 5 for c in COLLARS):
                x = round(cx - w * 0.68) if side == 0 else round(cx + w * 0.05)
                on = ((f / N + ph) % 1.0) < 0.72
                S.px(x, y, 'butter' if on else 'g4'); S.px(x + 1, y, 'gold' if on else 'g5')


def tier(T, cx, cy0):
    """The tier the needle stands on, over the drum: a short round step with a dark recessed band and a lit top."""
    def side(th, z, x, y):
        if 3 <= z < 6:
            return 'vl6' if th > 2.0 else ('vl7' if th > 0.9 else 'vl8')        # the recessed band
        if z >= 7:
            return 'vl0' if th > 1.8 else ('vl2' if th > 0.9 else 'vl3')        # its lip
        return 'vl2' if th > 2.2 else ('vl3' if th > 1.4 else ('vl4' if th > 0.6 else 'vl5'))
    cylinder(T, cx, cy0, TIER_R, TIER_H, side, lambda dx, dy, x, y: 'tw0' if dx < -TIER_R * 0.3 else ('vl0' if dx < TIER_R * 0.3 else 'vl1'))


def beacons(B, cx, cy0, f):
    for i, z in enumerate(BEACONS):
        on = (f // 4) % 5 == i or (i == 4 and (f // 2) % 2 == 0)
        y = cy0 - z
        if i < 4:
            for dx in (-1, 0, 1):
                B.px(cx + dx, y + 1, 'vl2' if dx < 1 else 'vl5')       # its housing
            for dx in (-1, 0, 1):
                B.px(cx + dx, y, 'neonP' if on else ('vl5' if dx < 1 else 'vl6'))
            B.px(cx - 1, y - 1, 'flowerHi' if on else 'vl4'); B.px(cx, y - 1, 'neonP' if on else 'vl5')
        else:
            for dy in (0, 1, 2):
                B.px(cx, y - dy, 'neonP' if on else 'p4'); B.px(cx + 1, y - dy, 'neonP' if on else 'p5')
            if on:
                B.px(cx, y - 2, 'flowerHi')


def ring(R, F, cx, ry_, f):
    """The antenna ring: its far half behind the needle, its near half in front, a lit top, a glowing face chasing
    round, and spokes and tips that turn with it."""
    rot = TAU * f / N / 4 + 0.08 * math.sin(TAU * f / N)       # a quarter turn a loop, a little uneven
    for x in range(cx - RX, cx + RX + 1):
        nx = (x + 0.5 - cx) / RX
        if abs(nx) >= 1:
            continue
        s = math.sqrt(1 - nx * nx)
        yb = ry_ - RY * s
        R.px(x, yb - 1, 'vl2'); R.px(x, yb, 'vl4'); R.px(x, yb + 1, 'vl6')
        yf = ry_ + RY * s
        ang = math.atan2(s, nx)                                    # round the near half, 0 at the right
        lit = ((ang / math.pi * 8 - f * 0.4) % 8) < 1.6
        F.px(x, yf - 1, 'tw0' if nx < -0.2 else ('vl0' if nx < 0.4 else 'vl1'))
        F.px(x, yf, 'neonP' if lit else ('vl2' if nx < 0.3 else 'vl3'))
        F.px(x, yf + 1, 'neonP' if lit and abs(nx) < 0.9 else 'vl5')
        F.px(x, yf + 2, 'vl7')
    hub = ry_ - 7
    for k in range(4):                                             # spokes from the ring up to the needle
        th = k * TAU / 4 + rot
        px_, py_ = cx + RX * math.cos(th) * 0.94, ry_ + RY * math.sin(th) * 0.94
        L = F if math.sin(th) > 0 else R
        L.line(px_, py_, cx, hub, 'vl5' if math.sin(th) > 0 else 'vl6')
        th2 = th + TAU / 8                                         # an antenna tip between each pair
        tx, ty = round(cx + RX * math.cos(th2)), round(ry_ + RY * math.sin(th2))
        L = F if math.sin(th2) > 0 else R
        L.line(tx, ty - 2, tx, ty - 7, 'vl4' if math.cos(th2) < 0 else 'vl6')
        L.px(tx, ty - 8, 'neonC' if (f + k * 5) % 20 < 12 else 'vl3')


def ripple(Rp, Rb, cx, ry_, f):
    """A broadcast ripple ringing out from the ring now and then: a thin ring of light that grows and rises a little,
    its near half bright and its far half behind the needle, breaking up as it fades."""
    t = (f / N * 2) % 1.0
    if t > 0.6:
        return
    u = t / 0.6
    rx = 25 + 32 * u
    ryy = rx * 0.42
    cy = ry_ - 3 * u
    n = int(rx * 7)
    for i in range(n):
        a = TAU * i / n
        x, y = cx + rx * math.cos(a), cy + ryy * math.sin(a)
        if u > 0.55 and int(i / (n / 24)) % 2:
            continue                                               # breaking into arcs as it fades
        if u > 0.8 and int(i / (n / 48)) % 2:
            continue
        near = math.sin(a) > 0
        (Rp if near else Rb).px(x, y, ('tw0' if u < 0.5 else 'vl0') if near else ('vl1' if u < 0.5 else 'vl2'))


def drum_facade(s, z, shade, x, y):
    lit = shade < 0.5
    if 0.98 <= s < 1.2 and z < 9:                                  # the door at the end of the path, lit warm
        if z >= 8 or s < 1.0 or s >= 1.18:
            return 'vl5'
        if 1.085 <= s < 1.095:
            return 'vl6'
        return 'litC' if z >= 6 else ('butter' if z > 1 else 'gold')
    if z < 2:
        return ramp(shade, ['stone1', 'stone2', 'stone3'], x, y)
    if z < 3:
        return 'stone0' if lit else 'stone1'
    if 9 <= z < 11:
        return ramp(shade, ['vl5', 'vl5', 'vl6', 'vl7'], x, y) if z < 10 else ramp(shade, ['vl3', 'vl4', 'vl5', 'vl6'], x, y)
    if 8 <= z < 9:
        return ramp(shade, ['vl2', 'vl3', 'vl4', 'vl5'], x, y)     # the band's shadow
    if z >= 13:
        return 'tw0' if lit else 'vl1'
    if (s % 0.4) < 0.03:
        return ramp(shade, ['vl2', 'vl3', 'vl4', 'vl5'], x, y)
    return ramp(shade, ['vl1', 'vl1', 'vl2', 'vl3', 'vl3', 'vl4', 'vl5'], x, y)


def drum_roof(cv):
    def fn(x, y):
        a, b = ab_at(cv, x, y, 14)
        d = math.hypot(a - 2.0, b - 2.0)
        front = (a + b) > 4.0
        if d > 0.7:
            return 'tw0' if front else 'vl1'
        if d > 0.6:
            return 'vl2'
        if d > 0.575:
            return 'vl4' if not front else 'vl1'
        return 'vl1' if hn(x, y, 9) > 0.05 else 'vl2'
    return fn


def shed(E, cv, f):
    a0, b0, a1, b1, h = 2.85, 2.5, 3.35, 3.0, 15

    def left(a, z, x, y):
        if z >= h - 1:
            return 'tw0'
        if z < 1:
            return 'stone1'
        if 2.97 <= a < 3.2 and z < 12:                             # the door
            if z >= 11 or a < 2.99:
                return 'vl6'
            if a >= 3.18:
                return 'vl7'
            if 7 <= z < 10 and 3.03 <= a < 3.14:
                return 'g4' if z >= 9 else 'g6'                    # its small window
            if 5 <= z < 6 and 3.13 <= a < 3.16:
                return 'gold'
            return 'vl5' if int(z) % 3 else 'vl6'
        if 12 <= z < 13 and 2.97 <= a < 3.2:
            return 'vl3'                                           # the lintel's shadow
        return 'vl1' if int(z) % 3 else 'vl2'

    def right(b, z, x, y):
        if z >= h - 1:
            return 'vl2'
        if z < 1:
            return 'stone2'
        if 2.62 <= b < 2.88 and 5 <= z < 11:                       # a vent grille
            return 'vl6' if int(z) % 2 else 'vl4'
        return 'vl3' if int(z) % 3 else 'vl4'
    box(E, cv, a0, b0, a1, b1, 0, h, left, right,
        lambda a, b, x, y: 'tw0' if (a > a1 - 0.03 or b > b1 - 0.03) else ('vl2' if (a < a0 + 0.03 or b < b0 + 0.03) else 'vl1'))
    box(E, cv, 2.95, b1, 3.22, b1 + 0.08, 12, 13, 'vl2', 'vl4', 'tw0')   # a little canopy over the door
    E.outlined()


def dish(D, cv, f):
    """A dish on the shed's roof, panning slowly to and fro: a shallow bowl tipped up to the sky, sampled in 3D and
    drawn far to near, its hollow shaded by the light and its back in shade, a lit rim, a feed arm with a cyan horn."""
    P = cv.P
    x, y = P(3.12, 2.72, 15)
    x, y = round(x), round(y)
    for dz in range(0, 6):
        D.px(x, y - dz, 'vl3'); D.px(x + 1, y - dz, 'vl6')
    D.px(x - 1, y, 'vl4'); D.px(x + 2, y, 'vl6')
    az = math.radians(140 + 38 * math.sin(TAU * f / N + 0.3) + 6 * math.sin(TAU * 2 * f / N))   # it faces left, panning
    el = math.radians(32)
    d = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))     # its axis, in plot px (A, B, Z)
    e1 = (-math.sin(az), math.cos(az), 0.0)
    e2 = (d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0])
    lgt = (-0.35, 0.75, 0.85)
    ln = math.sqrt(sum(c * c for c in lgt))
    lgt = tuple(c / ln for c in lgt)
    cx, cy, cz = 0.0, 0.0, 9.0                                     # the bowl's bottom, over the post
    r, k = 7.5, 3.2
    pts = []
    for i in range(14):
        rho = (i + 0.5) / 14
        for j in range(int(12 + 60 * rho)):
            ph = TAU * j / int(12 + 60 * rho)
            u, v, w = rho * r * math.cos(ph), rho * r * math.sin(ph), k * rho * rho
            X = cx + e1[0] * u + e2[0] * v + d[0] * w
            Y = cy + e1[1] * u + e2[1] * v + d[1] * w
            Z = cz + e1[2] * u + e2[2] * v + d[2] * w
            gu, gv = -2 * k * rho * math.cos(ph) / r, -2 * k * rho * math.sin(ph) / r   # the hollow's normal, local
            nx = e1[0] * gu + e2[0] * gv + d[0]
            ny = e1[1] * gu + e2[1] * gv + d[1]
            nz = e1[2] * gu + e2[2] * gv + d[2]
            pts.append((X + Y + Z, X, Y, Z, (nx, ny, nz), rho))
    for depth, X, Y, Z, n, rho in sorted(pts):
        sx, sy = x + 0.5 + (X - Y) * 0.5, y - Z + (X + Y) * 0.25
        inside = n[0] + n[1] + n[2] > 0
        dl = (n[0] * lgt[0] + n[1] * lgt[1] + n[2] * lgt[2]) / math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
        if rho > 0.9:
            c = 'tw0' if dl > 0.3 else ('vl1' if dl > -0.2 else 'vl4')
        elif inside:
            c = 'vl1' if dl > 0.55 else ('vl2' if dl > 0.2 else 'vl3')
        else:
            c = 'vl5' if dl > 0 else 'vl6'
        D.px(sx, sy, c)
    fx = x + 0.5 + (d[0] * 9 - d[1] * 9) * 0.5
    fy = y - (cz + d[2] * 9) + (d[0] * 9 + d[1] * 9) * 0.25
    D.line(x + 0.5, y - cz, fx, fy, 'vl6')                         # the feed arm and its horn
    D.px(fx, fy, 'neonC'); D.px(fx + 1, fy, 'cyanDim')
    D.outlined()


def static_parts():
    cv = Canvas(380)
    P = cv.P

    def path(a, b, x, y):
        if not (1.85 <= a < 2.35 and b >= 2.7):
            if 1.82 <= a < 2.38 and b >= 3.1:
                return 'grass5'
            return None
        jw = 1.0 / (2 * HY)
        if a < 1.85 + jw or a >= 2.35 - jw:
            return 'joint'
        r = (b - 3.1) % 0.3
        if r < jw:
            return 'joint'
        if r < 2 * jw:
            return 'tileHi'
        return 'tileLo' if hn(x, y, 6) < 0.04 else 'tile'
    shrubs = [(0.45, 1.4), (0.5, 2.6), (3.6, 0.6), (2.9, 3.6)]
    g, Sh = rich_lot(cv, lawns=[(0, 3.1, 4, 4), (0, 0, 0.9, 3.1), (3.2, 0, 4, 1.2)], shrubs=shrubs, seed=8, extra=path)
    sh = shadow_mask(cv, cast(cv, circle(2.0, 2.0, 0.75, 32), 14))
    sh |= shadow_mask(cv, [[P(1.8, 2.15), P(2.15, 1.8), P(3.48, 0.95), P(3.33, 0.86)]])   # the needle's long shadow, narrowing
    sh |= shadow_mask(cv, cast(cv, rect(2.85, 2.5, 3.35, 3.0), 15))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    darken(g, sh)
    B = Layer(cv)
    prism(cv, B, circle(2.0, 2.0, 0.75, 64), 0, 14, facade=drum_facade, roof_fn=drum_roof(cv))
    B.outlined()
    return cv, g, Sh, B


def frame(f, parts):
    cv, g, Sh, B = parts
    P = cv.P
    cx, cy0 = P(2.0, 2.0, 14)
    cx = round(cx)
    ry_ = cy0 - RING_Z
    R, F = Layer(cv), Layer(cv)
    ring(R, F, cx, ry_, f)
    R.outlined()
    S = Layer(cv)
    tier(S, cx + 0.5, cy0)
    needle(S, cx, cy0, f)
    beacons(S, cx, cy0, f)
    S.outlined()
    F.outlined()
    Rp, Rq = Layer(cv), Layer(cv)
    ripple(Rp, Rq, cx + 0.5, ry_, f)
    E = Layer(cv)
    shed(E, cv, f)
    Ln = Layer(cv)                                                 # the lamp over the shed's door, blinking slowly
    x, y = P(3.085, 3.0, 14)
    on = (f // 6) % 2 == 0
    Ln.px(x, y, 'neonP' if on else 'p5'); Ln.px(x + 1, y, 'neonP' if on else 'p6')
    D = Layer(cv)
    dish(D, cv, f)
    return cv, composite(cv, [g, Sh, B, Rq, R, S, F, Rp, E, Ln, D])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('comms-spire-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
    print(report('comms-spire', frames))
