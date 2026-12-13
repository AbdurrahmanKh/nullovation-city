"""Kiosk, redrawn to sit beside the PixelLab buildings. The same stall: the counter window under a striped awning,
the neon sign on the roof whose glyphs flicker in a wave and half fail, the steaming cup, a table with stools under
a striped parasol, on a small lawn-and-paving plot. Now in a lead color: teal siding with a white cornice and a
lilac stone plinth, a warm lit interior behind the counter, a pink-and-white awning with a scalloped valance, lilac
paving in square tiles, lawns with tufts and flowers, and a lamp post with bunting strung to the stall.
Motion: steam puffs rise and drift from the cup, the bunting flutters in uneven gusts, the parasol's hem ripples,
the lamp's orb bobs, and the sign's glyphs flicker in a wave, half failing now and then, with a ticker below."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, HX, HY
from detail import (add_colors, hn, para, wall_b, wall_a, flat, box, shelf, darken, shadow_mask, cast, rect,
                    rich_lot, shrub, cone, cylinder, ellipse_mask, puff, glyphs, fixed_save)
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked
N, DELAY, HEIGHT = 40, 150, 133
A0, B0, A1, B1, H = 1.45, 1.45, 2.55, 2.5, 38
FAIL = {17, 18, 31}
TAU = 2 * math.pi

add_colors({
    'kT0': '#DDF7F2', 'kT1': '#AEE8E0', 'kT2': '#8CD9CF', 'kT3': '#6CC2BA', 'kT4': '#58A9A8', 'kT5': '#468D93', 'kT6': '#356E7A',
    'roseDk': '#B65F86', 'stone0': '#D9CFE6', 'stone1': '#BDB0D2', 'stone2': '#9C8DB8', 'stone3': '#7E6F9E',
})
SIDING_LIT = ['kT1', 'kT2', 'kT3']
SIDING_SHADED = ['kT3', 'kT4', 'kT5']        # under the awning, on the lit face
SIDING_DARK = ['kT4', 'kT5', 'kT6']          # the face in shade
AW = (A0 - 0.04, A1 + 0.04, B1 + 0.34, H - 4, H - 11)   # the awning: a from, a to, its front edge b, z at the wall, z at the edge


def siding(z, x, y, cols):
    c = shelf(4, z, 3, cols)
    if c == cols[1] and hn(x, y, 7) < 0.025:
        c = cols[0] if hn(x, y, 8) < 0.5 else cols[2]
    return c


def plinth(z, lit):
    if z >= 2.5:
        return 'stone0' if lit else 'stone1'
    return ('stone1' if z >= 1 else 'stone2') if lit else ('stone2' if z >= 1 else 'stone3')


def wall_left(a, z, x, y):
    """The lit front-left face: siding, the cornice and its shadow, the awning's shadow, the plinth."""
    if z >= H - 3:
        return 'white' if z >= H - 1 else 'l1'
    if z >= H - 4:
        return 'l3'
    if z < 3:
        return plinth(z, True)
    if a > A1 - 0.035 and z < H - 4:
        return 'kT0' if z > 4 else 'kT1'                  # the lit corner
    if z >= H - 5:
        return 'kT4'                                       # the cornice's short shadow
    if 15 <= z < H - 4:
        return siding(z, x, y, SIDING_SHADED if z > 17 or hn(x, y, 2) < 0.5 else SIDING_LIT)
    if 5 <= z < 8 and 1.52 < a < 2.5:
        return siding(z, x, y, SIDING_SHADED)              # the counter's shadow
    return siding(z, x, y, SIDING_LIT)


def wall_right(b, z, x, y):
    if z >= H - 3:
        return 'l1' if z >= H - 1 else 'l3'
    if z >= H - 4:
        return 'l4'
    if z < 3:
        return plinth(z, False)
    if z >= H - 5:
        return 'kT6'
    return siding(z, x, y, SIDING_DARK)


def roof(a, b, x, y):
    """A teal standing-seam roof behind a white parapet: the coping, the parapet's inner faces on the back edges."""
    e = 0.06
    if a < A0 + e or b < B0 + e:
        return 'l1'
    if a > A1 - e or b > B1 - e:
        return 'white'
    if b < B0 + e + 0.06:
        return 'l2'                                        # the inner face turned to the light
    if a < A0 + e + 0.06:
        return 'kT5'                                       # the parapet's shadow on the roof
    r = (b - B0) % 0.16
    if r < 0.035:
        return 'kT1'                                       # a seam, catching the light
    if r < 0.065:
        return 'kT4'
    return 'kT3' if hn(x, y, 11) < 0.04 else 'kT2'


def window(a, z, x, y):
    """The counter window, open, lit warm inside: shelves, cups, an espresso machine."""
    a0, a1, z0, z1 = 1.6, 2.4, 6, 20
    if not (a0 <= a < a1 and z0 <= z < z1):
        return None
    fw = 0.04
    if z >= z1 - 1 or a < a0 + fw:
        return 'white'                                     # the frame: lit on its top and left
    if a >= a1 - fw or z < z0 + 1:
        return 'l3'
    if z >= z1 - 3:
        return 'gold'                                      # the head shades the top of the room
    if 2.1 <= a < 2.3 and 10 <= z < 16:                    # the espresso machine
        if z >= 15:
            return 'l3'
        return 'lsteel' if a < 2.16 else ('steel' if a > 2.25 else 'l4')
    if 12 <= z < 13:
        return 'goldDk'                                    # a shelf, and cups along it
    if 13 <= z < 15 and a < 2.06:
        k = int((a - 1.65) / 0.07)
        if (a - 1.65) % 0.07 < 0.045:
            return ['pink', 'kT3', 'white', 'lavender', 'coral', 'kT3'][k % 6]
    if 16 <= z < 17 and int((a - a0) / 0.06) % 3 == 0:
        return 'flame'                                     # a string of little bulbs
    return 'litC' if z >= 11 else 'lit1'


def awning(L, cv, f):
    P = cv.P
    aa0, aa1, be, zw, ze = AW
    n = 9

    def top(u, v, x, y):
        k = int(u * n)
        pink = k % 2 == 0
        if v < 0.13:
            return 'flowerHi' if pink else 'white'         # the fold at the wall catches the light
        if v > 0.86:
            return 'rose' if pink else 'l1'
        return 'pink' if pink else 'white'
    para(L, P(aa0, B1, zw), P(aa1, B1, zw), P(aa0, be, ze), top)

    def valance(a, z, x, y):                               # the scalloped valance, hanging off the front edge
        u = (a - aa0) / (aa1 - aa0)
        k = int(u * n)
        t = u * n - k
        lift = 0.5 + 0.5 * math.sin(TAU * f / N * 2 - k * 0.9)          # a ripple running along the hem
        bottom = ze - 1.2 - (2.6 + 0.9 * lift) * math.sin(math.pi * t)
        if z < bottom:
            return None
        pink = k % 2 == 0
        if z < bottom + 1:
            return 'roseDk' if pink else 'l4'
        if z >= ze - 1:
            return 'rose' if pink else 'l3'
        return 'pink' if pink else 'l1'
    wall_b(L, cv, be, aa0, aa1, ze - 5, ze, valance)

    def side(b, z, x, y):                                  # the awning's right end, a triangle in shade
        t = (b - B1) / (be - B1)
        if z > zw - t * (zw - ze) or z < zw - t * (zw - ze) - 3 - 3 * t:
            return None
        return 'roseDk' if z < zw - t * (zw - ze) - 1.5 else 'rose'
    wall_a(L, cv, aa1, B1, be, ze - 6, zw, side)


def counter(L, cv):
    box(L, cv, 1.55, B1, 2.45, B1 + 0.2, 7, 10,
        lambda a, z, x, y: 'peach' if z >= 9 else 'coral',
        lambda b, z, x, y: 'coralDk',
        lambda a, b, x, y: 'flowerHi' if b > B1 + 0.16 else 'peach')
    P = cv.P
    for (a, c0, c1) in ((1.72, 'white', 'l3'), (1.82, 'kT2', 'kT4')):   # a cup and a tip jar on the counter
        x, y = P(a, B1 + 0.1, 10)
        x, y = int(x), int(y)
        L.px(x, y - 1, c0); L.px(x + 1, y - 1, c1); L.px(x, y - 2, c0); L.px(x + 1, y - 2, c1)


def sign(Sg, cv, f):
    P = cv.P
    a0s, a1s, bs, z0, z1 = 1.52, 2.48, 1.9, H + 2, H + 19
    fail = f in FAIL
    for (a, b_) in ((1.62, 1.92), (2.38, 1.92)):                         # two posts, lit on the left
        box(Sg, cv, a - 0.03, b_ - 0.03, a + 0.03, b_ + 0.03, H, z0, 'lsteel', 'steel', 'l1')
    box(Sg, cv, a0s, bs, a1s, bs + 0.07, z0, z1, 'inkS', 'board', 'boardHi')   # the board's edges
    bs += 0.07

    def face(a, z, x, y):
        tube_v = abs(a - (a0s + 0.06)) < 0.018 or abs(a - (a1s - 0.06)) < 0.018
        inside_a = a0s + 0.045 <= a <= a1s - 0.045
        tube_h = inside_a and (z1 - 3 <= z < z1 - 2 or z0 + 2 <= z < z0 + 3)
        in_z = z0 + 2 <= z < z1 - 2
        if (tube_v and in_z) or tube_h:
            dead = fail and a > a0s + 0.55 * (a1s - a0s)
            return 'rose' if dead else 'neonP'
        if z >= z1 - 1:
            return 'boardHi'
        return 'board' if (z1 - 4 <= z < z1 - 3 or z0 + 3 <= z < z0 + 4) and inside_a else 'inkS'
    wall_b(Sg, cv, bs, a0s, a1s, z0, z1, face)
    G = [['.#.', '#.#', '###', '#.#', '.#.'], ['###', '..#', '.#.', '#..', '###'], ['#.#', '#.#', '.#.', '#.#', '#.#'],
         ['##.', '#.#', '##.', '#.#', '##.'], ['.##', '#..', '.#.', '..#', '##.']]
    for k in range(5):                                                   # the glyphs, flickering in a wave
        on = ((k + f // 2) % 5 < 3) and not (fail and k > 2)
        lit = 'neonC' if k % 2 else 'neonP'
        dim = 'g6' if k % 2 else 'p5'
        x, y = P(1.665 + k * 0.142, bs, z0 + 12)
        glyphs(Sg, int(x), int(round(y)), G[k], lit if on else dim)
    x, y = P(1.62, bs, z0 + 4)                                           # a ticker of dots, running left
    for i in range(0, 24, 2):
        on = ((i // 2 + f) % 8) < 3 and not (fail and i > 12)
        Sg.px(int(x) + i, int(round(y)) + i // 2, 'neonC' if on else 'g6')
    Sg.outlined()


def cup(Cup, cv, f):
    """The steaming neon cup on the roof: a teal mug with a cyan neon edge, coffee in it, and steam rising."""
    P = cv.P
    cx, cy = P(2.3, 1.62, H)
    cx, cy = round(cx), round(cy)

    def side(th, z, x, y):
        if th > 2.6:
            return 'neonC'
        return 'kT1' if th > 2.0 else ('kT2' if th > 1.2 else ('kT4' if th > 0.5 else 'kT5'))

    def lid(dx, dy, x, y):
        return 'woodDk' if (dx / 3.2) ** 2 + ((dy - 0.3) / 1.4) ** 2 <= 1 else 'kT0'
    cylinder(Cup, cx, cy, 5, 9, side, lid)
    for (dx, dy) in ((5, -7), (6, -7), (7, -6), (7, -5), (7, -4), (6, -3), (5, -3)):   # the handle
        Cup.px(cx + dx, cy + dy, 'neonC' if dy < -5 else 'kT4')
    Cup.outlined()


def steam(St, x, y, f, ymin):
    """Puffs rising and drifting right on the breeze, growing and breaking up; they never rise past the sign's top."""
    for k in range(6):
        t = (f / N * 2 + k / 6) % 1.0
        if t > 0.94:
            continue
        rise = t * (y - ymin - 2) + 1.2 * math.sin(TAU * f / N + k)
        drift = 11 * t + 1.6 * math.sin(t * 6 + k * 1.7 + TAU * f / N)
        r = 2.0 + 3.2 * math.sqrt(t)
        puff(St, x + drift, y - rise, r, fade=max(0.0, (t - 0.5) * 2.0), seed=k, ymin=ymin)


def table(U, cv, f):
    P = cv.P
    ux, uy = P(3.15, 2.95)
    ux, uy = round(ux), round(uy)
    for (a, b) in ((2.85, 3.22), (3.46, 2.7)):                           # two stools
        sx, sy = P(a, b)
        cylinder(U, round(sx), round(sy), 3.6, 8,
                 lambda th, z, x, y: ('white' if th > 2.2 else ('l1' if th > 1.2 else 'l3')) if z < 6 else ('pink' if th > 1.5 else 'rose'),
                 lambda dx, dy, x, y: 'flowerHi' if dx + dy < -2 else 'pink')
    U.line(ux, uy - 1, ux, uy - 9, 'l4'); U.line(ux + 1, uy - 1, ux + 1, uy - 9, 'l5')   # the pedestal
    cylinder(U, ux + 0.5, uy, 3.5, 1, 'l5', 'l3')
    cylinder(U, ux + 0.5, uy - 9, 10, 2, lambda th, z, x, y: 'l3' if th > 1.4 else 'l4',
             lambda dx, dy, x, y: 'white' if dx < 2 else 'l1')
    x, y = ux - 4, uy - 12                                              # a cup on the table, steaming a little
    U.px(x, y, 'white'); U.px(x + 1, y, 'l3'); U.px(x, y - 1, 'white'); U.px(x + 1, y - 1, 'l3')
    for (lo, hi) in ((-11, -9), (-10, -9)):
        pass
    U.line(ux, uy - 12, ux, uy - 30, 'wood'); U.line(ux + 1, uy - 12, ux + 1, uy - 30, 'woodDk')
    ph = TAU * f / N

    def hem(th):                                                         # the hem ripples in the breeze
        k = (th + math.pi) / (TAU / 8)
        return 1.0 + 0.09 * math.sin(math.pi * (k % 1)) + 0.025 * math.sin(th * 3 + ph * 2) * (0.6 + 0.4 * math.sin(ph + 1))

    def canopy(th, s, x, y):
        k = int((th + math.pi + 0.2) / (TAU / 8)) % 8
        pink = k % 2 == 0
        light = math.cos(th - 2.6)                                        # turned to the top left
        if s > 1.0:
            return 'roseDk' if pink else 'l4'
        if s > 0.9:
            return 'rose' if pink else 'l3'
        if light > 0.35:
            return ('flowerHi' if s < 0.5 else 'pink') if pink else 'white'
        if light > -0.4:
            return 'pink' if pink else 'l1'
        return 'rose' if pink else 'l3'
    cone(U, ux + 0.5, uy - 27, 21, 10, canopy, ry=7, smax=hem)
    U.px(ux, uy - 38, 'gold'); U.px(ux + 1, uy - 38, 'goldDk'); U.px(ux, uy - 39, 'butter')
    U.outlined()


def lamp(Lp, cv, f):
    """A lamp post on the lawn, its orb hovering over a ring and bobbing, with the bunting's far end tied on."""
    P = cv.P
    x, y = P(0.62, 3.55)
    x, y = round(x), round(y)
    cylinder(Lp, x + 0.5, y, 2.5, 3, 'l5', 'l3')
    for z in range(3, 34):
        Lp.px(x, y - z, 'l4'); Lp.px(x + 1, y - z, 'l6')
    for dx in range(-2, 4):
        Lp.px(x + dx, y - 34, 'l3' if dx < 1 else 'l5')
    bob = round(1.2 * math.sin(TAU * f / N * 2 + 0.5))
    oy = y - 39 + bob
    for dy in range(-2, 3):
        for dx in range(-2, 4):
            if (dx - 0.5) ** 2 + dy * dy <= 6.5:
                Lp.px(x + dx, oy + dy, 'litC' if dx + dy < 0 else ('butter' if dx + dy < 3 else 'gold'))
    Lp.outlined()
    return (x + 1, y - 33)


def bunting(Bt, p0, p1, f):
    """A string of flags between the stall and the lamp, fluttering in uneven gusts."""
    (x0, y0), (x1, y1) = p0, p1
    n = 70
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 7 * math.sin(math.pi * t)))
    for (x, y) in pts:
        Bt.px(x, y, 'l5')
    cols = ['pink', 'kT2', 'lavender', 'coral', 'white', 'kT3', 'pink']
    gust = 0.55 + 0.45 * math.sin(TAU * f / N + 0.8) ** 2
    for k in range(7):
        t = (k + 0.75) / 7.5
        x, y = pts[int(t * n)]
        sw = gust * 2.2 * math.sin(TAU * f / N * 3 + k * 1.3) + 0.6 * math.sin(TAU * f / N * 5 + k)
        c = cols[k]
        for dy in range(1, 9):
            half = (8 - dy) * 0.42
            xs = x + sw * dy / 6
            for dx in range(int(round(xs - half)), int(round(xs + half)) + 1):
                Bt.px(dx, y + dy, c if dx <= xs else ({'pink': 'rose', 'kT2': 'kT4', 'lavender': 'violet', 'coral': 'coralDk', 'white': 'l3', 'kT3': 'kT5'}[c]))
    Bt.outlined()


def static_parts():
    cv = Canvas(260)
    P = cv.P
    g, Sh = rich_lot(cv, lawns=[(0, 3.1, 4, 4), (0, 0, 0.9, 3.1)], shrubs=[(0.45, 1.3), (0.5, 2.5), (1.1, 3.62), (3.4, 3.55)], seed=10)
    shadows = cast(cv, rect(A0, B0, A1, B1), H)
    ux, uy = P(3.15, 2.95)
    sh = shadow_mask(cv, shadows) | ellipse_mask(cv, ux + 11, uy - 1, 17, 6.5)
    for (a, b) in ((0.45, 1.3), (0.5, 2.5), (1.1, 3.62), (3.4, 3.55)):
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    for (a, b) in ((2.85, 3.22), (3.46, 2.7)):
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 3, y, 4, 2)
    x, y = P(0.62, 3.55)
    sh |= ellipse_mask(cv, x + 4, y, 5, 2)
    darken(g, sh)
    L = Layer(cv)
    box(L, cv, A0, B0, A1, B1, 0, H, wall_left, wall_right, roof)
    wall_b(L, cv, B1 + 0.002, 1.6, 2.4, 6, 22, window)
    wall_a(L, cv, A1 + 0.002, B0, B1, 3, H - 5, poster)
    counter(L, cv)
    L.outlined()
    x, y = P(3.38, 1.5)                                                  # the scooter's shadow on the paving
    darken(g, ellipse_mask(cv, x + 3, y + 1, 17, 5.5))
    return cv, g, Sh, L


def turbine(L, cv, f):
    """A turbine vent on the roof's left corner, its vanes turning in the breeze."""
    P = cv.P
    x, y = P(1.62, 2.28, H)
    cylinder(L, round(x), round(y), 3.2, 3, lambda th, z, x_, y_: 'l2' if th > 1.6 else 'l4', 'l3')
    ph = math.pi * 12 * f / N + 0.4 * math.sin(TAU * f / N)          # twelve half turns a loop, a little uneven

    def side(th, z, x_, y_):
        v = (th * 3 + ph) % math.pi
        if v < 0.55:
            return 'l5' if th < 1.5 else 'l4'
        return 'white' if th > 2.3 else ('l1' if th > 1.3 else 'l3')
    cylinder(L, round(x), round(y) - 3, 4, 5, side, lambda dx, dy, x_, y_: 'white' if dx + dy < -1 else 'l1')
    L.px(round(x), round(y) - 10, 'l4'); L.px(round(x) - 1, round(y) - 10, 'l3')
    L.outlined()


def scooter(L, cv, f):
    """A pastel hover scooter parked by the stall, bobbing over two cyan pads (they glow at night)."""
    bob = 1.6 * math.sin(TAU * f / N * 2 + 0.7) + 0.5 * math.sin(TAU * f / N * 3)
    z0 = 5 + round(bob)
    a0, a1, b0, b1 = 3.1, 3.68, 1.41, 1.61
    P = cv.P
    for a in (3.2, 3.58):                                              # the pads under the deck, glowing
        x, y = P(a, b1 - 0.02, z0 - 2)
        x, y = round(x), round(y)
        for dx in range(-2, 3):
            L.px(x + dx, y, 'neonC' if abs(dx) < 2 else 'g4')
        L.px(x, y + 1, 'g4' if f % 8 < 5 else 'neonC')
    box(L, cv, a0, b0, a1, b1, z0, z0 + 3,                              # the deck, teal, a glow strip along its foot
        lambda a, z, x, y: 'neonC' if z < z0 + 1 else ('kT1' if z >= z0 + 2 else 'kT2'),
        lambda b, z, x, y: 'kT5' if z < z0 + 1 else 'kT4', lambda a, b, x, y: 'kT1' if b > b1 - 0.04 else 'kT0')
    box(L, cv, 3.14, b0 + 0.02, 3.32, b1 - 0.02, z0 + 3, z0 + 12,      # the cargo box, a pink cup on its side
        lambda a, z, x, y: 'wW' if False else ('white' if z >= z0 + 11 else ('pink' if 3.19 < a < 3.28 and z0 + 5 <= z < z0 + 9 else 'l1')),
        lambda b, z, x, y: 'l3', lambda a, b, x, y: 'white')
    box(L, cv, 3.35, b0 + 0.03, 3.53, b1 - 0.03, z0 + 3, z0 + 6,       # the seat
        lambda a, z, x, y: 'pink', lambda b, z, x, y: 'rose', lambda a, b, x, y: 'flowerHi' if a < 3.41 else 'pink')
    box(L, cv, 3.55, b0 + 0.01, 3.65, b1 - 0.01, z0 + 3, z0 + 13,      # the front shield, a teal stripe across it
        lambda a, z, x, y: 'kT3' if z0 + 7 <= z < z0 + 9 else 'white', lambda b, z, x, y: 'kT4' if z0 + 7 <= z < z0 + 9 else 'l3', 'white')
    x, y = P(3.6, b1 + 0.06, z0 + 15)
    x2, y2 = P(3.6, b0 - 0.06, z0 + 15)
    L.line(x, y, x2, y2, 'l5')                                          # the handlebar and its pink grips
    L.px(round(x), round(y), 'pink'); L.px(round(x2), round(y2), 'rose')
    hx, hy = P(3.65, (b0 + b1) / 2, z0 + 10)
    L.px(round(hx), round(hy), 'litC'); L.px(round(hx) + 1, round(hy), 'butter')   # its headlight
    L.outlined()


def poster(b, z, x, y):
    """On the shaded side: a round porthole with a reflection, and a small menu poster in a pink frame."""
    pa, pz, r = 1.75, 24, 5.2
    du, dz = (b - pa) * HX * 1.0, z - pz
    d = math.hypot(du, dz)
    if d < r:
        if d > r - 1.2:
            return 'l1' if du + dz > 0 else 'l3'
        if -1.5 < du - dz < 1.0 and du > -3:
            return 'g1'                                                   # the reflection across the glass
        return 'g5' if dz > 0 else 'g4'
    if 2.05 <= b < 2.35 and 7 <= z < 18:
        if b < 2.075 or b >= 2.325 or z < 8 or z >= 17:
            return 'rose'
        if z >= 15:
            return 'pink'
        if (z % 2 == 0) and b < 2.25 - (z % 4) * 0.02:
            return 'l4'
        return 'white'
    return None


def frame(f, parts):
    cv, g, Sh, L = parts
    P = cv.P
    La = Layer(cv)
    awning(La, cv, f)
    La.outlined()
    Tv = Layer(cv)
    turbine(Tv, cv, f)
    Sc = Layer(cv)
    scooter(Sc, cv, f)
    Ns = Layer(cv)
    x0, y0 = P(1.61, B1 + 0.002, 18.5)
    x1, y1 = P(2.39, B1 + 0.002, 18.5)
    Ns.line(x0, y0, x1, y1, 'neonC' if f not in (4, 5, 23, 24, 25, 33) else 'g6')    # a neon strip at the window head
    Sg = Layer(cv)
    sign(Sg, cv, f)
    Cup = Layer(cv)
    cup(Cup, cv, f)
    St = Layer(cv)
    cx, cy = P(2.3, 1.62, H)
    steam(St, cx + 1, cy - 12, f, 128)
    U = Layer(cv)
    table(U, cv, f)
    Lp = Layer(cv)
    top = lamp(Lp, cv, f)
    Bt = Layer(cv)
    bunting(Bt, P(A0 + 0.02, B1, H - 6), top, f)
    return cv, composite(cv, [g, Sh, Lp, Bt, L, Tv, Ns, La, Sg, Cup, St, Sc, U])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('kiosk-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
