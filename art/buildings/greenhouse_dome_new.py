"""Greenhouse dome, redrawn to sit beside the PixelLab buildings. The same greenhouse: the original's tall glass dome
on its white ring, plants and grow lights inside, the entrance vestibule, the original lot with its lawns, shrubs
and the water pool at the back right, a bench and a lamp. Now with material: the dome's frame as struts lit on one
side with a short shadow on the glass beside them, sky on its upper glass and the plants seen through the lower
(two palms, leafy beds, pink and coral flowers, a row of grow lamps hanging inside and a ring of them at the base),
a stone ring with vents, a vestibule with lit glass doors, a pool with a coping, lily pads and a bubbler, and
lilac paving in tiles with lawns, tufts and flowers.
Motion: a gardening robot trundles along the front lawn and stops to water the flowers, a sprinkler on the left
lawn sweeps its spray back and forth, a vent near the dome's top breathes out puffs of mist, the bubbler in the pool
jets and rings ripple out, the grow lamps breathe and a glint drifts across the glass."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, prism, rounded_rect, circle, composite, ramp, HX, HY, ID, NAME
from detail import (add_colors, hn, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, ab_at, DARK,
                    rich_lot, shrub, cylinder, ellipse_mask, puff, fixed_save)
from detail3 import tree2, lamp2, bench2, report
from shapes import dome, lit
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked

N, DELAY, HEIGHT = 40, 250, 137
CA, CB, Z0, RD, ZS = 2.0, 2.0, 8, 1.18, 48             # the original's tall dome, on its ring
RING = 1.24
PA0, PB0, PA1, PB1 = 3.15, 0.45, 3.85, 1.55             # the original lot's water pool
TAU = 2 * math.pi
TOP_ROW = 290 - HEIGHT

add_colors({
    'gA': '#70D6D0', 'gB': '#4A9EA3',
    'tw0': '#FFFFFF', 'tw1': '#F2EEF8', 'tw2': '#E0D8EC', 'tw3': '#CBC1DC',
    'ts0': '#D4CBE3', 'ts1': '#BFB3D3', 'ts2': '#A99BC2', 'ts3': '#8E80AB',
    'stone0': '#D9CFE6', 'stone1': '#BDB0D2', 'stone2': '#9C8DB8', 'stone3': '#7E6F9E',
    'gl0': '#B9EDC6', 'gl1': '#8ED7A6', 'gl2': '#69BC8E', 'gl3': '#4E9C7F', 'gl4': '#3A7A6D', 'gl5': '#2E5F5C',
    'w0': '#D2F6F2', 'w1': '#9BE6E0', 'w2': '#6CCDCB', 'w3': '#48A9B0', 'w4': '#357F90',
    'pad0': '#8ACB7A', 'pad1': '#5E9E5E',
})
BEHIND = {'bush0': 'gl0', 'bush1': 'gl1', 'bush2': 'gl2', 'bush3': 'gl3', 'bush4': 'gl4', 'wood': 'wood', 'woodDk': 'woodDk'}


def palm(L, x, y, h, seed):
    """A palm: a ringed trunk leaning a little, and seven drooping fronds lit on their tops."""
    x, y = round(x), round(y)
    for z in range(0, h):
        sway = round(1.5 * math.sin(z / h * 2.2))
        L.px(x + sway, y - z, 'wood' if z % 4 else 'woodDk'); L.px(x + sway + 1, y - z, 'woodDk')
    tx, ty = x + round(1.5 * math.sin(2.2)), y - h
    rnd = np.random.RandomState(seed)
    for k in range(7):
        ang = -math.pi / 2 + (k - 3) * 0.55 + rnd.uniform(-0.15, 0.15)
        ln = 12 + rnd.randint(0, 5)
        for i in range(ln):
            t = i / ln
            fx = tx + math.cos(ang) * i * 1.1
            fy = ty + math.sin(ang) * i * 0.7 + 7 * t * t
            L.px(fx, fy, 'gl0' if math.cos(ang) < 0.1 and t < 0.6 else 'gl1')
            L.px(fx, fy + 1, 'gl2')
            if i % 2 == 0 and 1 < i < ln - 2:
                L.px(fx, fy + 2, 'gl3'); L.px(fx + (1 if math.cos(ang) > 0 else -1), fy + 2, 'gl4')
    L.px(tx, ty, 'gl0'); L.px(tx + 1, ty, 'gl1')


DEEPER = {'bush0': 'gl1', 'bush1': 'gl2', 'bush2': 'gl3', 'bush3': 'gl4', 'bush4': 'gl5'}


def interior(cv):
    """What stands inside the dome, drawn once in screen space, back to front: rows of leafy plants (the back ones
    deeper green), two palms rising through them, and flowers, pink, coral and lilac."""
    P = cv.P
    In = Layer(cv)
    rnd = np.random.RandomState(7)
    items = []
    for i in range(70):                                                  # leaf clumps all over the floor
        r_, th_ = 1.08 * math.sqrt(rnd.rand()), rnd.uniform(0, TAU)
        a, b = CA + r_ * math.cos(th_), CB + r_ * math.sin(th_)
        items.append((a + b, 'clump', a, b, rnd.randint(7, 12), i))
    items += [(3.3, 'palm', 1.55, 1.75, 34, 3), (3.9, 'palm', 2.3, 1.6, 30, 5), (4.3, 'palm', 1.45, 2.85, 22, 9)]
    for depth, kind, a, b, size, seed in sorted(items):
        x, y = P(a, b, Z0)
        if kind == 'palm':
            palm(In, x, y, size, seed)
            continue
        Cl = Layer(cv)
        shrub(Cl, x, y + 2, size, size * 0.85, seed=seed)
        Cl.outlined('gl5' if depth > 4.0 else 'bush4')
        table = BEHIND if depth > 4.15 else DEEPER
        for n, d in table.items():
            Cl.c[Cl.c == ID[n]] = ID[d]
        if depth > 3.7:
            ys, xs = np.nonzero(Cl.c == ID['gl1'])
            if len(ys):
                for j in rnd.choice(len(ys), min(len(ys), 3), replace=False):   # flowers among the leaves
                    c = ['flower', 'flowerHi', 'coral', 'lavender'][rnd.randint(4)]
                    In.px(xs[j], ys[j], c)
                    Cl.c[ys[j], xs[j]] = ID[c]
        m = Cl.c > 0
        In.c[m] = Cl.c[m]
    return In


def glass(f, In, cv):
    glint = -2.5 + 1.4 * (f / N) + 0.08 * math.sin(TAU * f / N)          # the glint drifts slowly across the glass
    breath = 0.5 + 0.5 * math.sin(TAU * f / N * 2 + 0.4)

    def col(n, pt, x, y):
        phi, th = math.atan2(n[1], n[0]), math.asin(max(-1, min(1, n[2])))
        sh = lit(n)
        fm = (phi * 6 / math.pi) % 1
        fp = (th * 9 / math.pi) % 1
        if fm < 0.09 or fp < 0.11:                                         # the frame, lit on one side
            return 'tw0' if sh < 0.3 else ('tw1' if sh < 0.5 else ('tw3' if sh < 0.7 else 'ts1'))
        g_ = abs(((phi - glint + math.pi) % TAU) - math.pi)
        if g_ < 0.07 and th > 0.3:
            return 'tw0'
        if g_ < 0.13 and th > 0.3:
            return 'g0'
        shadow = fm < 0.15 or fp > 0.93                                   # the struts' short shadow on the glass
        if th < 0.12:                                                      # the ring of grow lamps round the base
            if (phi * 9 / math.pi) % 1 < 0.3:
                return 'litC' if fp > 0.5 else 'butter'
        if 0.62 < th < 0.68 and (phi * 18 / math.pi) % 1 < 0.45:          # grow lamps hanging inside, breathing
            return 'butter' if breath > 0.35 or (x + y) % 2 else 'gold'
        if 0.68 <= th < 0.72 and (phi * 18 / math.pi) % 1 < 0.45 and breath > 0.6:
            return 'gl0' if (x + y) % 2 else None                           # their light on the leaves under them
        plant = In.get(x, y)
        upper = th > 0.62 or (th > 0.5 and (x + y) % 2 == 0 and th > 0.56)
        if plant and not upper:
            if shadow:
                return {'gl0': 'gl1', 'gl1': 'gl2', 'gl2': 'gl3', 'gl3': 'gl4', 'gl4': 'gl5'}.get(plant, plant)
            if sh < 0.25 and (x + y) % 31 < 2:
                return 'g1'                                                 # a streak of sky on the glass over the leaves
            return plant
        if upper:                                                          # sky on the upper glass
            if plant and th < 0.95 and not shadow:                         # the palms, pale behind the sky on the glass
                return {'gl0': 'g2', 'gl1': 'gA', 'gl2': 'gA', 'gl3': 'g4', 'gl4': 'gB', 'gl5': 'gB',
                        'wood': 'gB', 'woodDk': 'g5'}.get(plant, 'g3')
            c = ramp(min(1, sh * 1.1), ['g0', 'g1', 'g2', 'g3', 'gA', 'g4'], x, y)
            if (x + 2 * y) % 41 < 3 and sh < 0.6:
                c = 'g0'
            if shadow:
                c = {'g0': 'g1', 'g1': 'g2', 'g2': 'g3', 'g3': 'gA', 'gA': 'g4', 'g4': 'gB'}[c]
            return c
        c = 'gB' if (x + y) % 2 or th > 0.4 else 'g5'                    # the dim air inside, between the plants
        return 'g6' if shadow else c
    return col


def vent_point(cv):
    phi, th = -0.55, 0.62
    a = CA + RD * math.cos(phi) * math.cos(th)
    b = CB + RD * math.sin(phi) * math.cos(th)
    z = Z0 + ZS * RD * math.sin(th)
    return cv.P(a, b, z)


def ring_facade(s, z, shade, x, y):
    if z >= 7:
        return 'tw0' if shade < 0.5 else 'ts0'
    if z < 1:
        return 'stone3' if shade > 0.5 else 'stone2'
    if 2 <= z < 5 and (s % 0.42) < 0.12:                                   # vent grilles
        return 'stone3' if int(z) % 2 == 0 else ('stone2' if shade < 0.5 else 'stone3')
    return ramp(shade, ['stone0', 'stone0', 'stone1', 'stone1', 'stone2'], x, y)


def vestibule(V, cv):
    """The entrance: a white frame and roof slab with a green edge, glass doors lit warm, glass on its side."""
    a0, b0, a1, b1, h = 1.8, 2.95, 2.2, 3.2, 15

    def left(a, z, x, y):
        if z >= h - 2:
            return 'tw0' if z >= h - 1 else 'leaf'
        if z < 1:
            return 'stone1'
        if a < a0 + 0.03 or a >= a1 - 0.03:
            return 'tw1'
        if z >= h - 3:
            return 'tw3'                                                   # the slab's shadow
        if abs(a - 2.0) < 0.012:
            return 'tw2'
        if 1.95 <= a < 1.97 and 5 <= z < 8:
            return 'gold'
        t = (a - a0) * 40 - z
        if -3 < t < 0:
            return 'litC'
        return 'butter' if z > 2 else 'gold'

    def right(b, z, x, y):
        if z >= h - 2:
            return 'ts0' if z >= h - 1 else 'leafDk'
        if z < 1:
            return 'stone2'
        if b < b0 + 0.03 or b >= b1 - 0.03 or z >= h - 3:
            return 'ts1'
        return 'g5' if (x + y) % 9 else 'g4'
    box(V, cv, a0, b0, a1, b1, 0, h, left, right,
        lambda a, b, x, y: 'tw0' if (a > a1 - 0.03 or b > b1 - 0.03) else ('tw2' if (a < a0 + 0.03 or b < b0 + 0.03) else 'tw1'))
    box(V, cv, 1.84, b1, 2.16, b1 + 0.08, 0, 1, 'tw1', 'ts1', 'tw0')       # the step
    V.outlined()


def pool_water(Wl, cv, f):
    """The water: shaded under the coping at the back, sky on it, ripples ringing out from the bubbler, lily pads."""
    P = cv.P
    e = 0.07
    ca, cb = 3.5, 1.0
    t0 = f / N

    def fn(a, b, x, y):
        if a < PA0 + e or b < PB0 + e or a > PA1 - e or b > PB1 - e:
            if a > PA1 - e or b > PB1 - e:
                return 'tw0'                                               # the coping, lit on the front edges
            return 'tw1' if (a < PA0 + e - 0.03 or b < PB0 + e - 0.03) else 'tw3'
        if a < PA0 + e + 0.05 or b < PB0 + e + 0.05:
            return 'w4'                                                    # the coping's shadow on the water
        da, db = (a - ca), (b - cb)
        d = math.hypot(da * 1.0, db * 0.8)
        for k in range(3):                                                 # rings, rising out from the bubbler
            r = ((t0 * 2 + k / 3) % 1.0) * 0.55
            if abs(d - r) < 0.018 and r > 0.06:
                return 'w0' if r < 0.35 else 'w1'
        for (pa, pb, pr) in ((3.3, 1.35, 0.1), (3.7, 0.7, 0.08)):         # lily pads, one in flower
            q = math.hypot(a - pa, (b - pb) * 1.2)
            if q < pr:
                if pa == 3.3 and q < 0.025:
                    return 'flower'
                return 'pad1' if (a - pa) - (b - pb) > 0.03 else 'pad0'
        s_ = (a - b) * 6 + t0 * 3
        if (s_ % 1.0) < 0.08 and (a + b) % 0.3 < 0.12:
            return 'w1'                                                    # glints of sky drifting across
        return 'w3' if a + b < 4.35 else 'w2'
    flat(Wl, cv, PA0, PB0, PA1, PB1, 0, fn)
    x, y = P(ca, cb)
    x, y = round(x), round(y)
    hgt = 5 + round(2 * (0.5 + 0.5 * math.sin(TAU * f / N * 3)))          # the bubbler's jet
    for k in range(hgt):
        Wl.px(x, y - k, 'tw0' if k > hgt - 3 else 'w0'); Wl.px(x + 1, y - k, 'w1')
    rnd = np.random.RandomState(f)
    for _ in range(4):
        dx = rnd.choice([-3, -2, 2, 3])
        Wl.px(x + dx, y - rnd.randint(1, hgt), 'w0')
    Wl.px(x - 1, y, 'w0'); Wl.px(x + 2, y, 'w0')


def sprinkler(Sp, cv, f):
    """An impulse sprinkler on the left lawn, its spray stepping across an arc and sweeping back."""
    P = cv.P
    ha, hb = 0.36, 2.78
    x, y = P(ha, hb)
    x, y = round(x), round(y)
    Sp.px(x, y, 'l6'); Sp.px(x, y - 1, 'steel'); Sp.px(x, y - 2, 'lsteel'); Sp.px(x + 1, y - 2, 'steel')
    u = f / N
    sweep = 0.5 - 0.5 * math.cos(TAU * u)                                  # out across the arc and back
    for back, cols in ((0, ('tw0', 'g1')), (1, ('g0', 'g2')), (2, ('g1', None))):
        uu = max(0.0, sweep - back * 0.05)
        psi = math.radians(105 + 150 * uu)                                 # its heading in the plot, from +a toward +b
        da, db = math.cos(psi), math.sin(psi)
        for i in range(1, 19):
            t = i / 18
            r = 0.72 * t
            a, b = ha + da * r, hb + db * r
            if not (0.04 < a < 0.78 and 0.05 < b < 3.95):
                continue
            z = 3 + 30 * t * (1 - t)
            px_, py_ = P(a, b, z)
            if back and i % (back + 1):
                continue
            Sp.px(px_, py_, cols[0])
            if cols[1] and i < 14:
                Sp.px(px_, py_ + 1, cols[1])
            if back == 0 and i == 18:                                      # the splash where it lands
                gx, gy = P(a, b)
                for (dx, dy) in ((-1, -1), (1, -1), (0, -2), (-2, 0), (2, 0)):
                    Sp.px(gx + dx, gy + dy, 'g0' if dy < -1 else 'tw0')
    return Sp


def robot(Rb, Sh, cv, f):
    """A gardening robot: a white body with a mint band, a dome head with a glowing visor, a coral can; it trundles
    along the front lawn, stopping to water the flowers."""
    P = cv.P
    u = f / N
    if u < 0.2:
        a, d, water = 1.6, 1, True
    elif u < 0.45:
        t = (u - 0.2) / 0.25
        a, d, water = 1.6 + 0.8 * (0.5 - 0.5 * math.cos(math.pi * t)), 1, False
    elif u < 0.7:
        a, d, water = 2.4, -1, True
    else:
        t = (u - 0.7) / 0.3
        a, d, water = 2.4 - 0.8 * (0.5 - 0.5 * math.cos(math.pi * t)), -1, False
    b = 3.66
    x, y = P(a, b)
    x, y = round(x), round(y)
    Sh |= ellipse_mask(cv, x + 3, y + 1, 6, 2.2)
    bob = 0 if water else (f % 2)
    for dx in (-3, 3):                                                     # the wheels
        Rb.px(x + dx, y, 'board'); Rb.px(x + dx, y - 1, 'boardHi')
    cylinder(Rb, x + 0.5, y - 1 - bob, 3.5, 7,
             lambda th, z, xx, yy: ('teal' if 2 <= z < 4 else ('tw0' if th > 2.0 else ('tw1' if th > 1.1 else 'ts1'))),
             'tw1')
    hx, hy = x + 0.5, y - 8 - bob                                          # the head, a small dome
    for yy in range(int(hy) - 4, int(hy) + 1):
        for xx in range(int(hx) - 4, int(hx) + 4):
            dx_, dy_ = (xx + 0.5 - hx) / 3.6, (yy + 0.5 - hy) / 3.6
            if dx_ * dx_ + dy_ * dy_ <= 1:
                c = 'tw0' if dx_ + dy_ < -0.6 else ('tw1' if dx_ < 0.3 else 'ts1')
                Rb.px(xx, yy, c)
    vx = round(hx) + (1 if d > 0 else -3)
    Rb.px(vx, round(hy) - 2, 'neonC'); Rb.px(vx + 1, round(hy) - 2, 'neonC')   # its visor, looking the way it goes
    Rb.px(round(hx), round(hy) - 5, 'l6'); Rb.px(round(hx), round(hy) - 6, 'flower' if f % 6 < 3 else 'rose')
    cx = x + (4 if d > 0 else -5)                                         # the watering can, held out
    cy = y - 4 - bob
    for (dx, dy, c) in ((0, 0, 'coral'), (1, 0, 'coralDk'), (0, -1, 'peach'), (1, -1, 'coral')):
        Rb.px(cx + dx, cy + dy, c)
    sx = cx + (2 if d > 0 else -1)
    Rb.px(sx, cy - 1 if not water else cy, 'coralDk')
    Rb.outlined()
    if water:                                                              # drops from the spout
        for k in range(3):
            dy = (f * 2 + k * 3) % 7
            Rb.px(sx + (1 if d > 0 else -1) * (1 + dy // 4), cy + 1 + dy, 'w1' if k % 2 else 'g0')


def static_parts():
    cv = Canvas(290)
    P = cv.P
    shrubs = [(0.4, 1.3), (0.4, 2.15), (1.2, 3.6), (2.85, 3.62)]
    g, Sh = rich_lot(cv, lawns=[(0, 3.1, 4, 4), (0, 0, 0.8, 3.1)], shrubs=shrubs, seed=6, flowers=9)
    sh = shadow_mask(cv, cast(cv, circle(CA, CB, RING, 32), 62, k=0.0075))
    sh |= shadow_mask(cv, cast(cv, rect(1.8, 2.95, 2.2, 3.2), 15))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    x, y = P(2.55, 3.3)
    sh |= ellipse_mask(cv, x + 9, y + 1, 9, 3)
    x, y = P(1.3, 3.3)
    sh |= ellipse_mask(cv, x + 4, y, 5, 2)
    darken(g, sh)
    In = interior(cv)
    Rg = Layer(cv)
    prism(cv, Rg, circle(CA, CB, RING, 64), 0, Z0, facade=ring_facade, roof='tw1')
    V = Layer(cv)
    vestibule(V, cv)
    Bn = Layer(cv)
    bench2(Bn, cv, 2.55, 3.3)
    Bn.outlined()
    Lp = Layer(cv)
    lamp2(Lp, *P(1.3, 3.3), h=26)
    Lp.outlined()
    return cv, g, Sh, In, Rg, V, Bn, Lp


def frame(f, parts):
    cv, g, Sh, In, Rg, V, Bn, Lp = parts
    P = cv.P
    G = Layer(cv)
    G.c[:] = g.c
    Wl = Layer(cv)
    pool_water(Wl, cv, f)
    D = Layer(cv)
    D.c[:] = Rg.c
    dome(D, cv, CA, CB, Z0, RD, glass(f, In, cv), zs=ZS)
    vx, vy = vent_point(cv)                                                # the vent near the top, propped open
    vx, vy = round(vx), round(vy)
    D.outlined()
    Vt = Layer(cv)                                                         # its pane, propped open on a stay
    for dx in range(-3, 4):
        Vt.px(vx + dx, vy, 'g7'); Vt.px(vx + dx, vy + 1, 'g6')
        Vt.px(vx + dx, vy - 3 - (dx + 3) // 3, 'tw0' if dx < 1 else 'tw1')
        Vt.px(vx + dx, vy - 2 - (dx + 3) // 3, 'tw2' if dx < 1 else 'ts1')
    Vt.px(vx + 3, vy - 1, 'ts2'); Vt.px(vx + 3, vy - 2, 'ts2')
    Vt.outlined()
    D.c[Vt.c > 0] = Vt.c[Vt.c > 0]
    St = Layer(cv)
    for k in range(4):                                                     # mist out of the vent, drifting right
        t = (f / N * 2 + k / 4) % 1.0
        if t > 0.9:
            continue
        r = 1.6 + 3.2 * math.sqrt(t)
        puff(St, vx + 2 + 14 * t + 1.2 * math.sin(TAU * f / N + k), vy - 3 - 26 * t, r,
             fade=max(0.0, (t - 0.4) * 1.8), seed=k, ymin=TOP_ROW + 3)
    Sp = Layer(cv)
    sprinkler(Sp, cv, f)
    Rb = Layer(cv)
    rsh = np.zeros_like(G.c, dtype=bool)
    robot(Rb, rsh, cv, f)
    darken(G, rsh)
    return cv, composite(cv, [G, Wl, Sh, D, V, Bn, Lp, Rb, Sp, St])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('greenhouse-dome-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
    print(report('greenhouse-dome', frames))
