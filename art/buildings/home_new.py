"""Home, redrawn to sit beside the PixelLab buildings. The same house: pink, gabled, its gable end to the right, the
door at the head of the path between two front windows, two windows down the side, the chimney behind the ridge, a
low white fence and a sky-blue mailbox on the front lawn, a round tree on the left and a lamp on the paving, on the
original lawns. Now with material: pink clapboard siding with white corner boards on a lilac stone footing, the
eaves' shadow along the wall, rose shingles in staggered rows with a ridge cap and white rake and fascia boards, a
round attic window in the gable, framed four-pane windows with sills and flower boxes, a panelled wood door with a
fanlight, a step and a porch lamp, a brick chimney with a cap, a stepping-slab path, pickets with points, a tree
in leafy clumps, and lilac paving and lawns with tufts and flowers.
Motion: smoke trails from the chimney on the breeze, the tree's leaves stir in uneven gusts, and the windows light
and go dark at the times they did."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, HX, HY
from detail import (add_colors, hn, para, wall_b, wall_a, flat, box, shelf, darken, shadow_mask, cast, rect,
                    rich_lot, cylinder, ellipse_mask, puff, pane, fixed_save, DARK)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
N, DELAY, HEIGHT = 40, 250, 142                          # the loop of today's home: 40 frames of 250 ms, 10 s
A0, A1, B0, B1, ZE, ZR = 1.35, 2.7, 1.4, 2.65, 33, 52    # the original's footprint, eaves and ridge
BM = (B0 + B1) / 2
OA, OB = 0.05, 0.08                                      # the roof's overhang, at the ends and at the eaves
TAU = 2 * math.pi
LIT = {(0, 0): set(range(40)), (1, 0): set(range(8, 28)), (0, 1): set(range(22, 40)) | set(range(0, 5)), (1, 1): set()}

add_colors({
    'hW0': '#FFE8EE', 'hW1': '#FAD3DD', 'hW2': '#EFBECB', 'hW3': '#E1A9B9',       # the siding in the light
    'hS0': '#EDBACA', 'hS1': '#DDA5B8', 'hS2': '#C98FA5', 'hS3': '#AE7891',       # and in shade
    'hR0': '#F7BDCD', 'hR1': '#E996AF', 'hR2': '#D47896', 'hR3': '#B65F7E', 'hR4': '#8E4866', 'hR5': '#6B3550',
    'hT0': '#FFFFFF',
    'stone0': '#D9CFE6', 'stone1': '#BDB0D2', 'stone2': '#9C8DB8', 'stone3': '#7E6F9E',
    'door0': '#C79C88', 'door1': '#AC8270', 'door2': '#8C6656',
    'brk0': '#DCD0EC', 'brk1': '#C3B3DF', 'brk2': '#A592C8', 'brk3': '#8070A6',
})
SID_LIT = ['hW0', 'hW1', 'hW2']
SID_SHADE = ['hS0', 'hS1', 'hS2']
FR_LIT = ('hT0', 'l3', 'l1')                             # window frames: white, a shade on their far sides
FR_SHADE = ('l1', 'l4', 'l3')


def siding(z, x, y, cols):
    c = shelf(4, z, 3, cols)
    if c == cols[1] and hn(x, y, 7) < 0.02:
        c = cols[0] if hn(x, y, 8) < 0.5 else cols[2]
    return c


def footing(u, z, lit):
    """The lilac stone footing: two courses of blocks, lit on top."""
    if z >= 2:
        return 'stone0' if lit else 'stone1'
    if (u * 6.5 + (0.5 if z >= 1 else 0)) % 1 < 0.12:
        return 'stone2' if lit else 'stone3'
    return 'stone1' if lit else 'stone2'


def gable_top(b):
    return ZE + (ZR - ZE) * (1 - abs(b - BM) / (B1 - BM))


def wall_left(a, z, x, y):
    """The lit front face: siding, white corner boards, the eaves' shadow, the footing."""
    if z < 3:
        return footing(a, z, True)
    if a > A1 - 0.045:
        return 'hT0' if a > A1 - 0.02 else 'white'     # the near corner board, in full light
    if a < A0 + 0.04:
        return 'l1'
    if z >= ZE - 2:
        return 'hR4' if z >= ZE - 1 else 'hW3'         # under the eaves: the soffit's shadow
    if z >= ZE - 4:
        return 'hW3' if hn(x, y, 3) < 0.5 or z >= ZE - 3 else 'hW2'
    return siding(z, x, y, SID_LIT)


def wall_right(b, z, x, y):
    """The gable end, in shade: siding up into the gable, corner boards, the rake's shadow, a round attic window."""
    zt = gable_top(b)
    if z > zt:
        return None
    if z < 3:
        return footing(b, z, False)
    if b > B1 - 0.045:
        return 'l3'                                    # the near corner board, in shade
    if b < B0 + 0.04:
        return 'l4'
    if z >= zt - 2.5 and z >= ZE - 2:
        return 'hS3'                                   # the rake's shadow
    du, dz = (b - BM) * HX * 1.0, z - 43.5
    d = math.hypot(du, dz)
    if d < 4.2:                                        # the attic window, lit warm
        if d > 3.0:
            return 'l1' if du + dz > 0 else 'l4'
        if -1.2 < du - dz < 0.6:
            return 'litC'
        return 'butter' if dz > -1 else 'gold'
    if ZE - 1 <= z < ZE + 1:
        return 'l4' if z >= ZE else 'hS3'              # a trim board where the gable starts
    return siding(z, x, y, SID_SHADE)


def roof_slope(u, v, x, y):
    """The front slope, eave (v = 0) to ridge (v = 1): rose shingles in staggered rows, each tile lit on its upper
    left edge, a dark joint under each row, rounded corners; a ridge cap along the top."""
    rows, tabs = 8, 10
    if v > 0.955:
        return 'hR0' if v > 0.985 else 'hR1'           # the ridge cap
    rv = v * rows
    ri = int(rv)
    r = rv - ri
    ru = u * tabs + (0.5 if ri % 2 else 0)
    ti = int(ru)
    t = ru - ti
    edge = 0.13 * (1 - math.sin(math.pi * t)) ** 2      # the tile's rounded foot
    if r < 0.2 + edge:
        return 'hR4'                                   # the shadow line under the row above
    if t < 0.07 or t > 0.96:
        return 'hR3'                                   # the joint between tiles
    if t < 0.16 or r > 0.86:
        return 'hR1'                                   # the lit upper-left edge
    n = hn(ti * 7 + ri, ri * 3, 2)                     # a tile or two a shade off
    base = 'hR2' if n > 0.2 else 'hR3'
    if hn(x, y, 5) < 0.03:
        return 'hR1'
    return base


def roof(L, cv):
    P = cv.P
    a0, a1, be = A0 - OA, A1 + OA, B1 + OB
    # the rake board on the gable end: the front slope's edge, then the back slope's, white with a shaded foot
    rise = (ZR + 1 - (ZE - 1)) / (be - BM)

    def zf(b):
        return ZE - 1 + rise * (be - b) if b >= BM else ZE - 1 + rise * (b - (B0 - OB))

    def rake(b, z, x, y):
        top = zf(b)
        if not (top - 3 <= z < top + 0.5):
            return None
        return 'hT0' if z >= top - 1 else ('l3' if z >= top - 2 else 'l4')
    wall_a(L, cv, a1, B0 - OB, be, ZE - 5, ZR + 2, rake)
    para(L, P(a0, be, ZE - 1), P(a1, be, ZE - 1), P(a0, BM, ZR + 1), roof_slope)
    # the fascia along the eaves: a white board, a gutter's lit lip on it
    wall_b(L, cv, be, a0, a1, ZE - 4, ZE - 1, lambda a, z, x, y: 'hT0' if z >= ZE - 2 else ('l1' if z >= ZE - 3 else 'l3'))


def chimney(L, cv):
    """Lilac brick, courses every 3 px with staggered joints, a white cap, a dark flue."""
    ca0, ca1, cb0, cb1, z0, z1 = 1.6, 1.82, 1.62, 1.84, ZR - 8, ZR + 11

    def brick(u, z, x, y, lit):
        if z >= z1 - 2:
            return ('hT0' if z >= z1 - 1 else 'l1') if lit else ('l3' if z >= z1 - 1 else 'l4')
        if z >= z1 - 3:
            return 'brk3'                              # the cap's shadow
        course = int((z - z0) // 3)
        if (z - z0) % 3 < 1:
            return 'brk2' if lit else 'brk3'
        if (u * 7 + (0.5 if course % 2 else 0)) % 1 < 0.14:
            return 'brk2' if lit else 'brk3'
        n = hn(x, y, 13)
        if lit:
            return 'brk0' if n < 0.25 else 'brk1'
        return 'brk2' if n < 0.15 else 'brk1' if n < 0.2 else 'brk2'
    box(L, cv, ca0, cb0, ca1, cb1, z0, z1,
        lambda a, z, x, y: brick((a - ca0) / 0.22, z, x, y, True),
        lambda b, z, x, y: brick((cb1 - b) / 0.22, z, x, y, False),
        lambda a, b, x, y: 'inkS' if (ca0 + 0.05 < a < ca1 - 0.04 and cb0 + 0.05 < b < cb1 - 0.04) else 'hT0')


def door(a, z, x, y):
    """A panelled wood door in a white frame, a fanlight lit warm over it, a brass knob."""
    if not (1.9 <= a < 2.3 and z < 23):
        return None
    if a < 1.93 or z >= 22:
        return 'hT0'
    if a >= 2.27:
        return 'l3'
    if z >= 18:                                         # the fanlight
        if z >= 21:
            return 'l1'
        return 'litC' if (a - 1.93) * 20 - (z - 18) * 1.2 > 2 and a < 2.12 else 'butter'
    if z >= 17:
        return 'l1'
    if 2.19 <= a < 2.22 and 8 <= z < 10:
        return 'goldDk' if a >= 2.205 else 'gold'
    pu = (a - 1.93) / 0.34
    if 0.12 < pu < 0.44 or 0.56 < pu < 0.88:            # two raised panels, lit on their top left
        if 9 <= z < 15 or 2 <= z < 7:
            zz = z - (9 if z >= 9 else 2)
            top = 5 if z >= 9 else 4
            if zz >= top or pu < 0.16 or (0.56 < pu < 0.6):
                return 'door0'
            if zz < 1 or (0.4 < pu < 0.44) or pu > 0.84:
                return 'door2'
            return 'door1'
    if z < 1:
        return 'door2'
    return 'door1' if hn(x, y, 17) > 0.06 else 'door2'


def window_front(a, z, x, y, f):
    for (k, a0) in ((0, 1.5), (1, 2.35)):
        c = pane(a, z, a0, a0 + 0.3, 11, 25, FR_LIT, on=f in LIT[(k, 0)], lit=True)
        if c:
            return c
    return None


def window_side(b, z, x, y, f):
    for (k, b0) in ((1, 1.62), (0, 2.12)):
        u0 = B1 - (b0 + 0.32)
        c = pane(B1 - b, z, u0, u0 + 0.32, 11, 25, FR_SHADE, on=f in LIT[(k, 1)], lit=False)
        if c:
            return c
    return None


def sills(L, cv):
    for a0 in (1.5, 2.35):                               # front sills, and flower boxes under them
        box(L, cv, a0 - 0.03, B1, a0 + 0.33, B1 + 0.05, 10, 11, 'hT0', 'l3', 'hT0')
        box(L, cv, a0 - 0.01, B1, a0 + 0.31, B1 + 0.09, 6, 10,
            lambda a, z, x, y: 'coral' if z >= 9 else ('coralDk' if z < 7 else 'peach' if hn(x, y, 4) < 0.1 else 'coral'),
            lambda b, z, x, y: 'coralDk', None)
    for b0 in (1.62, 2.12):
        box(L, cv, A1, b0 - 0.03, A1 + 0.05, b0 + 0.35, 10, 11, 'l3', 'l4', 'l1')


def flowers_in_boxes(L, cv):
    P = cv.P
    rnd = np.random.RandomState(4)
    for a0 in (1.5, 2.35):
        for k in range(7):
            a = a0 + 0.02 + k * 0.042
            x, y = P(a, B1 + 0.05, 10)
            x, y = int(x), int(round(y))
            L.px(x, y, 'bush2'); L.px(x, y - 1, 'bush1')
            c = ['pink', 'hT0', 'lavender', 'flower'][rnd.randint(4)]
            L.px(x, y - 2 - (k % 2), c)
            if k % 2 == 0:
                L.px(x + 1, y - 2, 'bush3')


def porch(L, cv):
    """A stone step under the door, and a lamp beside it."""
    box(L, cv, 1.88, B1, 2.32, B1 + 0.12, 0, 2, 'stone0', 'stone2', 'stone0')
    P = cv.P
    x, y = P(1.86, B1 + 0.01, 16)
    x, y = round(x), round(y)
    for (dx, dy, c) in ((0, -1, 'board'), (1, -1, 'board'), (0, 0, 'litC'), (1, 0, 'butter'), (0, 1, 'butter'),
                        (1, 1, 'gold'), (0, 2, 'board'), (1, 2, 'board')):
        L.px(x + dx, y + dy, c)


def fence(F, cv):
    """Pickets with points along the front lawn, lit on their left, on two rails."""
    P = cv.P
    for k in range(12):
        a = 2.15 + k * 0.1
        x, y = P(a, 3.25)
        x, y = round(x), round(y)
        for z in range(0, 7):
            F.px(x, y - z, 'hT0'); F.px(x + 1, y - z, 'l3')
        F.px(x, y - 7, 'hT0')
    for (z, c0, c1) in ((2, 'l1', 'l4'), (5, 'hT0', 'l3')):
        x0, y0 = P(2.13, 3.25, z)
        x1, y1 = P(3.27, 3.25, z)
        F.line(x0, y0, x1, y1, c0)
        F.line(x0, y0 + 1, x1, y1 + 1, c1)
    F.outlined()


def mailbox(Mb, cv):
    """The sky-blue mailbox on a wood post, a pink flag up."""
    P = cv.P
    x, y = P(1.35, 3.0)
    x, y = round(x), round(y)
    for z in range(0, 9):
        Mb.px(x, y - z, 'door0'); Mb.px(x + 1, y - z, 'door2')
    box(Mb, cv, 1.29, 2.96, 1.45, 3.06, 9, 13,
        lambda a, z, x, y: 'skyHi' if z >= 12 or a < 1.31 else 'sky',
        lambda b, z, x, y: 'skyDk', lambda a, b, x, y: 'skyHi')
    x, y = P(1.45, 3.0, 13)
    x, y = round(x), round(y)
    for dy in range(0, 5):
        Mb.px(x + 1, y - dy, 'l4')
    Mb.px(x + 2, y - 4, 'neonP'); Mb.px(x + 3, y - 4, 'neonP'); Mb.px(x + 2, y - 3, 'rose'); Mb.px(x + 3, y - 3, 'rose')
    Mb.outlined()


def lamp(Lp, cv):
    """A lantern on a post on the paving, lit warm."""
    P = cv.P
    x, y = P(3.3, 2.75)
    x, y = round(x), round(y)
    cylinder(Lp, x + 0.5, y, 2.4, 3, lambda th, z, x_, y_: 'l6' if th > 1.6 else 'l8', 'l5')
    for z in range(3, 22):
        Lp.px(x, y - z, 'l6'); Lp.px(x + 1, y - z, 'l8')
    for dx in range(-1, 3):
        Lp.px(x + dx, y - 22, 'l8')
    for dy in range(23, 27):
        Lp.px(x - 1, y - dy, 'l7'); Lp.px(x + 2, y - dy, 'l8')
        Lp.px(x, y - dy, 'litC' if dy > 24 else 'butter'); Lp.px(x + 1, y - dy, 'butter' if dy > 24 else 'gold')
    for dx in range(-2, 4):
        Lp.px(x + dx, y - 27, 'l5' if dx < 1 else 'l7')
    for dx in range(-1, 3):
        Lp.px(x + dx, y - 28, 'l7')
    Lp.px(x, y - 29, 'l5')
    Lp.outlined()


def tree(T, cv, f):
    """A round tree in leafy clumps, each lit on its top left, the whole lit from the top left; the clumps stir in
    uneven gusts, the top ones most."""
    P = cv.P
    x0, y0 = P(0.8, 3.15)
    x0, y0 = round(x0), round(y0)
    for z in range(0, 7):                               # the trunk: bark lit on the left
        T.px(x0 - 1, y0 - z, 'door0'); T.px(x0, y0 - z, 'door1'); T.px(x0 + 1, y0 - z, 'door2')
    T.px(x0 - 2, y0, 'door1'); T.px(x0 + 2, y0, 'door2')
    r = 12
    cx, cy = x0 + 0.5, y0 - 5 - r
    ph = TAU * f / N
    gust = 0.6 + 0.4 * math.sin(ph + 0.7) * math.sin(2 * ph + 0.3)
    clumps = [(-6, -6, 6.5), (2, -8, 6.5), (7, -2, 6), (-8, 1, 6), (-2, -1, 7), (4, 4, 6.5), (-5, 6, 6), (1, 7, 5.5)]
    clumps.sort(key=lambda c: c[1])                      # back (top) clumps first, the front ones over them
    for k, (ox, oy, rr) in enumerate(clumps):
        lift = (1 - (oy + 9) / 18)                       # the top of the tree moves most
        sx = ox + gust * lift * 2.2 * math.sin(ph * 2 + k * 1.9) + 0.7 * math.sin(ph * 3 + k)
        sy = oy + gust * lift * 1.0 * math.sin(ph * 2 + k * 2.3 + 1)
        ccx, ccy = cx + sx, cy + sy
        for yy in range(int(ccy - rr) - 1, int(ccy + rr) + 2):
            for xx in range(int(ccx - rr) - 1, int(ccx + rr) + 2):
                dx, dy = (xx + 0.5 - ccx) / rr, (yy + 0.5 - ccy) / (rr * 0.9)
                d = dx * dx + dy * dy
                wob = 0.12 * math.sin(math.atan2(dy, dx) * 5 + k)   # leafy edges
                if d > 1 + wob:
                    continue
                gx, gy = (xx + 0.5 - cx) / r, (yy + 0.5 - cy) / r
                t = 0.45 * (dx * 0.6 + dy * 0.8) + 0.65 * (gx * 0.6 + gy * 0.8) + (hn(xx, yy, k) - 0.5) * 0.22
                if d > 0.78 + wob and dx * 0.6 + dy * 0.8 > 0.1:
                    t += 0.45                            # each clump's shaded rim, so they read apart
                col = 'bush0' if t < -0.55 else ('bush1' if t < -0.12 else ('bush2' if t < 0.3 else ('bush3' if t < 0.7 else 'bush4')))
                T.px(xx, yy, col)
    T.outlined()


def static_parts():
    cv = Canvas(260)
    P = cv.P

    def path(a, b, x, y):
        """The path from the door across the front lawn: stepping slabs with grass between."""
        if not (1.9 <= a < 2.3 and 2.9 <= b < 4):
            return None
        if a < 1.92 or a >= 2.28:
            return 'grass5' if (a < 1.905 or a >= 2.295) else 'grass4'   # the lawn's edge along it
        k = (b - 2.9) / 0.22
        r = k - math.floor(k)
        if r < 0.09 or a >= 2.265:
            return 'joint'
        if r < 0.18 or a < 1.935:
            return 'tileHi'                            # each slab's back edge catches the light
        return 'tileLo' if hn(x, y, 9) < 0.05 or int(k) % 3 == 1 and hn(x, y, 10) < 0.3 else 'tile'
    lawns = [(0, 2.9, 4, 4), (0, 0, 1.1, 2.9), (3.1, 0, 4, 1.1)]
    shrubs = [(0.5, 1.1), (0.55, 2.4), (1.3, 3.5), (3.6, 0.6)]
    g, Sh = rich_lot(cv, lawns=lawns, shrubs=shrubs, seed=11, extra=path)
    sh = shadow_mask(cv, cast(cv, rect(A0, B0, A1, B1), 44))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    x, y = P(0.8, 3.15)
    sh |= ellipse_mask(cv, x + 12, y - 1, 15, 5)          # the tree's
    x, y = P(3.3, 2.75)
    sh |= ellipse_mask(cv, x + 4, y, 5, 2)                # the lamp's
    x, y = P(1.35, 3.0)
    sh |= ellipse_mask(cv, x + 4, y, 4, 1.6)              # the mailbox's
    sh |= shadow_mask(cv, cast(cv, rect(2.15, 3.235, 3.25, 3.265), 7))   # the fence's
    darken(g, sh)
    L = Layer(cv)
    chimney(L, cv)
    box(L, cv, A0, B0, A1, B1, 0, ZE, wall_left, None, None)
    wall_a(L, cv, A1, B0, B1, 0, ZR, wall_right)
    wall_b(L, cv, B1 + 0.002, 1.9, 2.3, 0, 23, door)
    roof(L, cv)
    sills(L, cv)
    porch(L, cv)
    L.outlined()
    Fl = Layer(cv)
    flowers_in_boxes(Fl, cv)
    F = Layer(cv)
    fence(F, cv)
    Mb = Layer(cv)
    mailbox(Mb, cv)
    Lp = Layer(cv)
    lamp(Lp, cv)
    return cv, g, Sh, L, Fl, F, Mb, Lp


def smoke(St, cv, f):
    """Smoke from the chimney, trailing right on the breeze, growing and breaking up; it never rises past the
    chimney's cap, the top of the art."""
    P = cv.P
    mx, my = P(1.71, 1.73, ZR + 11)
    ymin = cv.h - HEIGHT
    for k in range(6):
        t = (f / N * 2 + k / 6) % 1.0
        if t > 0.94:
            continue
        r = 2.0 + 4.2 * math.sqrt(t)
        x = mx + 2 + 46 * t + 1.8 * math.sin(TAU * f / N + k * 1.3)
        y = my - 1 - 3 * t + 1.2 * math.sin(TAU * f / N * 2 + k)
        y = max(y, ymin + r * 0.85 + 1)
        puff(St, x, y, r, fade=max(0.0, (t - 0.5) * 2.0), seed=k, ymin=ymin + 1)


def mower(Mw, g, cv, f):
    """A little hover mower gliding along the front lawn and back, pausing at each end: a pink shell lit on its
    left, a white lid with a visor looking the way it goes, a cyan glow under it, a blinking tip."""
    P = cv.P
    p = (f / N) % 1.0
    ease = lambda t: t * t * (3 - 2 * t)
    if p < 0.42:
        u, d = ease(p / 0.42), 1
    elif p < 0.5:
        u, d = 1.0, 0
    elif p < 0.92:
        u, d = 1 - ease((p - 0.5) / 0.42), -1
    else:
        u, d = 0.0, 0
    a = 2.5 + 1.15 * u
    b = 3.66 - 0.06 * math.sin(math.pi * u)
    x, y = P(a, b)
    x, y = round(x), round(y)
    hov = 3 + round(0.6 * math.sin(TAU * f / N * 4))
    darken(g, ellipse_mask(cv, x + 2, y + 1, 7, 2.6))
    for dx in range(-5, 7):                              # the glow under it
        Mw.px(x + dx, y - 1, 'neonC' if abs(dx - 0.5) < 4 else 'cyanDim')
    cy = y - hov

    def side(th, z, x_, y_):
        if z < 1:
            return 'rose'
        return 'flowerHi' if th > 2.3 else ('pink' if th > 1.1 else 'rose')

    def lid(dx, dy, x_, y_):
        e = dx * (1 if d >= 0 else -1)
        if 1.5 < e < 4.5 and -1.2 < dy < 1.6:
            return 'inkS' if e > 2.5 else 'board'          # the visor, looking ahead
        return 'hT0' if dx + dy < -1.5 else ('white' if dx + dy < 2 else 'l1')
    cylinder(Mw, x + 0.5, cy, 6, 3, side, lid)
    Mw.px(x - 2, cy - 4, 'l4'); Mw.px(x - 2, cy - 5, 'l4')
    Mw.px(x - 2, cy - 6, 'neonP' if (f // 3) % 4 else 'rose')
    Mw.outlined()


def frame(f, parts):
    cv, g0, Sh, L, Fl, F, Mb, Lp = parts
    g = Layer(cv)
    g.c = g0.c.copy()
    Mw = Layer(cv)
    mower(Mw, g, cv, f)
    W_ = Layer(cv)
    wall_b(W_, cv, B1 + 0.002, 1.5, 2.65, 11, 25, lambda a, z, x, y: window_front(a, z, x, y, f))
    wall_a(W_, cv, A1 + 0.002, 1.62, 2.44, 11, 25, lambda b, z, x, y: window_side(b, z, x, y, f))
    T = Layer(cv)
    tree(T, cv, f)
    St = Layer(cv)
    smoke(St, cv, f)
    return cv, composite(cv, [g, Sh, L, W_, Fl, St, T, F, Mb, Lp, Mw])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('home-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
