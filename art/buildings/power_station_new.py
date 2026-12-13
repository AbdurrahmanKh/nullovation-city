"""Power station, redrawn to sit beside the PixelLab buildings. The same station: the pale block with fins down its
lit face, a gold band round its top, hazard stripes on its plinth, the control room's window, two vents on the roof
puffing steam, and the core: the orb floating over its gold ring in a turning cage, energy arcs and sparks, on the
original lot with its lawns, path and shrubs. Now with material: fins that stand off the wall and cast short
shadows, panel seams, a stone plinth, a gold band lit on its top edge with a shadow under it, diagonal hazard
stripes, a framed control room window with consoles glowing inside and a sill, a steel door with a warning sign,
a parapet and a seamed roof with conduits, louvered vents, a gold ring with a glowing pool, cage bars rounded by
the light, a cage ring whose near half passes in front of the orb, and an orb shaded as a ball.
Motion: the cage turns slowly, its bars passing behind and in front of the orb; the orb breathes and its inner
bands swirl; arcs crackle up from the pool, never the same twice; sparks orbit; motes rise up the beam; the pool
ripples; steam puffs rise and drift from the vents; a scan line runs down the control room's screens."""
import math
import numpy as np
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'kit'))   # the shared 256 px kit, in art/kit
from kit import Canvas, Layer, composite, ramp, HX, HY, ID, NAME
from detail import (add_colors, hn, wall_b, wall_a, flat, box, darken, shadow_mask, cast, rect, ab_at, DARK,
                    rich_lot, cylinder, ellipse_mask, puff, glyphs, fixed_save)
from detail3 import sphere, report
NC = pathlib.Path(__file__).resolve().parents[2]        # the source folder, wherever it is unpacked

N, DELAY, HEIGHT = 40, 150, 164
A0, B0, A1, B1, H = 0.95, 1.05, 3.05, 3.0, 40
TAU = 2 * math.pi
TOP_ROW = 300 - HEIGHT
FINS = [A0 + 0.12 + k * 0.19 for k in range(10)]

add_colors({
    'tw0': '#FFFFFF', 'tw1': '#F2EEF8', 'tw2': '#E0D8EC', 'tw3': '#CBC1DC',
    'ts0': '#D4CBE3', 'ts1': '#BFB3D3', 'ts2': '#A99BC2', 'ts3': '#8E80AB',
    'stone0': '#D9CFE6', 'stone1': '#BDB0D2', 'stone2': '#9C8DB8', 'stone3': '#7E6F9E',
    'asph1': '#908BA5', 'asph2': '#7F7996', 'asph3': '#6B6584',
    'gA': '#70D6D0', 'gB': '#4A9EA3',
    'orb0': '#E9FFFD', 'orb1': '#9FF7F2', 'orb2': '#5FD9DF', 'orb3': '#36AFBE', 'orb4': '#2A7F96',
})


def wall_left(a, z, x, y):
    if z >= H - 6:                                              # the gold band, lit on its top edge
        if z >= H - 1:
            return 'butter'
        return 'goldDk' if z < H - 5 else 'gold'
    if z >= H - 7:
        return 'tw3'                                            # the band's shadow on the wall
    if z < 5:
        return 'stone0' if z >= 4 else ('stone1' if z >= 1 else 'stone2')
    if z < 6:
        return 'tw3'
    for aa in FINS:                                             # each fin's short shadow on the wall, to its right
        if aa + 0.06 <= a < aa + 0.1 and z < H - 8:
            return 'tw3'
    if int(z - 5) % 11 == 0:
        return 'tw2'                                            # a seam between the panels
    return 'tw1' if hn(x, y, 3) > 0.03 else 'tw2'


def wall_right(b, z, x, y):
    if z >= H - 6:
        if z >= H - 1:
            return 'gold'
        return 'craneDk' if z < H - 5 else 'goldDk'
    if z >= H - 7:
        return 'ts3'
    if z < 6:                                                   # the plinth's hazard stripes, on the diagonal
        if z >= 5:
            return 'ts0'
        u = (B1 - b) * HX
        return 'gold' if int((u + z) / 4) % 2 == 0 else 'asph3'
    r = (B1 - b) % 0.33
    if r < 0.03:
        return 'ts2'
    if r < 0.05:
        return 'ts0'                                            # the next panel's lit lip
    if int(z - 6) % 11 == 0:
        return 'ts2'
    return 'ts1' if hn(x, y, 4) > 0.03 else 'ts2'


def roof(a, b, x, y):
    e = 0.05
    if a < A0 + e or b < B0 + e:
        return 'tw2'
    if a > A1 - e or b > B1 - e:
        return 'tw0'
    if b < B0 + e + 0.05:
        return 'tw1'                                            # the parapet's inner face, lit
    if a < A0 + e + 0.09:
        return 'ts1'                                            # its inner face in shade, and its shadow
    if (b - B0) % 0.35 < 0.03:
        return 'ts0'                                            # the membrane's seams
    return 'tw2' if hn(x, y, 12) > 0.04 else 'ts0'


def control_window(b, z, x, y, f):
    """The control room's window: a frame lit on top, glass with a reflection, and inside, a console of screens
    glowing cyan and pink, an operator's head against them, and a scan line running down the glass now and then."""
    b0, b1, z0, z1 = 1.4, 2.0, 10, 29
    if not (b0 <= b < b1 and z0 <= z < z1):
        return None
    fw = 0.03
    if z >= z1 - 1:
        return 'ts0'
    if b >= b1 - fw:
        return 'ts0'
    if z < z0 + 1 or b < b0 + fw:
        return 'ts3'
    if z >= z1 - 3:
        return 'g8'                                             # the head's shadow on the glass
    u = (b1 - fw - b) / (b1 - b0 - 2 * fw)                      # across the window, left to right on screen
    if abs(u - 0.5) < 0.025:
        return 'ts2'                                            # the mullion
    t = u * 10 - (z - z0) * 0.5
    if 1.2 < t < 2.4 or 6.0 < t < 6.6:
        return 'gB'                                             # a reflection across the glass
    if 0.62 < u < 0.74 and 15 <= z < 20:
        return 'g8' if z < 19 or 0.64 < u < 0.72 else None     # the operator's head and shoulders
    if 13 <= z < 18:                                            # the console's screens
        k = int(u * 6)
        if (u * 6) % 1 < 0.75:
            return ['neonC', 'cyanDim', 'neonP', 'neonC', 'cyanDim', 'neonC'][k] if z >= 14 else 'g6'
    if 11 <= z < 13:
        return 'g6'
    return 'g7' if (z + int(u * 20)) % 5 else 'g8'


def door(b, z, x, y):
    b0, b1 = 2.32, 2.66
    if not (b0 <= b < b1 and z < 17):
        return None
    if z >= 16 or b >= b1 - 0.03:
        return 'ts0'
    if b < b0 + 0.03:
        return 'ts3'
    if 11 <= z < 14 and 2.4 <= b < 2.58:
        return 'g4' if z >= 13 else 'g7'                        # its small window
    if 5 <= z < 9 and 2.44 <= b < 2.54:                         # a warning sign: a gold triangle
        w = (z - 5) * 0.012
        return 'gold' if abs(b - 2.49) <= 0.05 - w else None
    if 7 <= z < 8 and 2.6 <= b < 2.63:
        return 'gold'                                           # the handle
    return 'asph1' if int(z) % 3 else 'asph2'


def static_parts():
    cv = Canvas(300)
    P = cv.P

    def path(a, b, x, y):
        if not (2.1 <= a < 2.6 and b >= 3.1):
            if 2.07 <= a < 2.63 and b >= 3.1:
                return 'grass5'
            return None
        jw = 1.0 / (2 * HY)
        if a < 2.1 + jw or a >= 2.6 - jw:
            return 'joint'
        r = (b - 3.1) % 0.3
        if r < jw:
            return 'joint'
        if r < 2 * jw:
            return 'tileHi'
        return 'tileLo' if hn(x, y, 6) < 0.04 else 'tile'
    shrubs = [(0.45, 1.1), (0.45, 2.5), (3.4, 3.55)]
    g, Sh = rich_lot(cv, lawns=[(0, 3.1, 4, 4), (0, 0, 0.9, 3.1)], shrubs=shrubs, seed=7, extra=path)
    sh = shadow_mask(cv, cast(cv, rect(A0, B0, A1, B1), H))
    for (a, b) in shrubs:
        x, y = P(a, b)
        sh |= ellipse_mask(cv, x + 5, y, 7, 3)
    darken(g, sh)
    L = Layer(cv)
    box(L, cv, A0, B0, A1, B1, 0, H, wall_left, wall_right, roof)
    for aa in FINS:                                             # the fins stand off the lit face
        box(L, cv, aa, B1, aa + 0.06, B1 + 0.07, 6, H - 8,
            lambda a, z, x, y: 'tw0', lambda b, z, x, y: 'ts0' if z < H - 9 else 'tw2', 'tw0')
    wall_a(L, cv, A1 + 0.002, 2.32, 2.66, 0, 17, door)
    box(L, cv, A1, 1.37, A1 + 0.06, 2.03, 8, 10, 'tw1', 'ts1', 'tw0')   # the window's sill
    roof_things(L, cv)
    L.outlined()
    return cv, g, Sh, L


def roof_things(L, cv):
    P = cv.P

    def hazard(a, b, x, y):                                     # a dashed ring painted round the core
        d = math.hypot(a - 2.0, b - 2.0)
        if abs(d - 0.7) < 0.03:
            return 'craneDk' if int((math.atan2(b - 2.0, a - 2.0) + math.pi) / (TAU / 28)) % 2 else 'tw0'
        return None
    flat(L, cv, 1.25, 1.25, 2.75, 2.75, H, hazard)
    box(L, cv, 1.12, 2.42, 1.42, 2.7, H, H + 2, 'tw1', 'ts1',   # a roof hatch
        lambda a, b, x, y: 'tw0' if (a > 1.38 or b > 2.66) else ('ts0' if (a < 1.15 or b < 2.45) else 'tw2'))
    x, y = P(2.05, B1 + 0.003, H - 0.5)                         # a lightning mark on the band, over the fins
    glyphs(L, int(x), int(round(y)), ['..#', '.#.', '###', '.#.', '#..'], 'craneDk', slope=0.5)
    for k in range(2):                                          # a conduit along the roof to the ring, lit on top
        a0 = 2.55 + k * 0.08
        box(L, cv, a0, 1.55, a0 + 0.05, 2.05, H, H + 2, 'ts0', 'ts2', 'tw1')
    for (va, vb) in ((1.2, 1.3), (2.7, 1.3)):                   # two vents: louvered boxes with a dark grille on top
        box(L, cv, va, vb, va + 0.3, vb + 0.3, H, H + 13,
            lambda a, z, x, y: 'tw0' if z >= H + 12 else ('ts1' if (H + 3 <= z < H + 11 and int(z) % 2 == 0) else 'tw1'),
            lambda b, z, x, y: 'ts0' if z >= H + 12 else ('ts3' if (H + 3 <= z < H + 11 and int(z) % 2 == 0) else 'ts1'),
            lambda a, b, x, y, va=va, vb=vb: 'tw0' if (a < va + 0.04 or b < vb + 0.04 or a > va + 0.26 or b > vb + 0.26)
            else ('asph3' if int((a - va) / 0.05) % 2 else 'asph2'))


def core(Cb, Cf, cv, f, rnd):
    """The core: the gold ring and its glowing pool, the beam and its motes, the cage turning, the orb, the arcs."""
    P = cv.P
    cx, cy = P(2.0, 2.0, H)
    cx, cy = round(cx), round(cy)
    oy = cy - 30
    t = TAU * f / N
    pulse = 0.5 + 0.5 * math.sin(t) + 0.15 * math.sin(3 * t)

    def ring_side(th, z, x, y):
        return 'gold' if th > 2.3 else ('goldDk' if th > 0.9 else 'craneDk')

    def ring_top(dx, dy, x, y):
        e = (dx / 23) ** 2 + (dy / 9) ** 2
        if e > 0.72:
            return 'butter' if dx + 2 * dy < -12 else 'gold'
        if e > 0.55:
            return 'craneDk' if dy < 0 else 'goldDk'
        q = math.sqrt(e / 0.55)                                 # the pool: rings rippling outward
        w = (q * 2.5 - f / N * 4) % 1.0
        if q > 0.82:
            return 'asph3' if dy < 0 else 'dteal'
        return 'neonC' if w < 0.25 else ('orb2' if w < 0.6 else 'orb3')
    cylinder(Cb, cx, cy, 23, 4, ring_side, ring_top, ry=9)
    Cb.outlined()
    top = cy - 4
    ty = oy - 17
    for dy in range(4, 16):                                     # the beam, dithered, with motes rising up it
        for dx in range(-3, 4):
            if (dx + dy + f) % 2 == 0 and abs(dx) <= 3 - dy // 7:
                Cb.px(cx + dx, top - dy, 'neonC')
    for k in range(3):
        m = (f / N * 5 + k / 3) % 1.0
        Cb.px(cx + (k - 1), top - 3 - round(m * 12), 'orb0')
    rot = TAU * f / N / 2 + 0.25 * math.sin(t)                  # half a turn a loop, a little uneven
    bars = []
    for k in range(6):
        th = k * math.pi / 3 + rot
        bars.append((math.cos(th), cx + 20 * math.sin(th)))
    Rb = Layer(cv)                                              # the cage ring's far half, behind the orb
    for x in range(cx - 21, cx + 22):
        nx = (x + 0.5 - cx) / 20.5
        if abs(nx) < 1:
            yb = ty - 5 * math.sqrt(1 - nx * nx)
            Rb.px(x, yb, 'ts1'); Rb.px(x, yb + 1, 'ts3')
    for c, x in bars:                                           # far bars, darker
        if c < 0:
            x = round(x)
            y0, y1 = top - 1 + round(7 * c), ty + round(4.5 * c)
            for y in range(y1, y0 + 1):
                Rb.px(x, y, 'ts2'); Rb.px(x + 1, y, 'ts3')
    Cb.c[Rb.c > 0] = Rb.c[Rb.c > 0]
    for k in range(3):                                          # sparks, far side of their orbit
        s = TAU * ((f / N) * 2 + k / 3)
        if math.sin(s) < 0:
            Cb.px(cx + 27 * math.cos(s), oy + 9 * math.sin(s), 'butter')

    O = Layer(cv)                                               # the orb, breathing, shaded as a ball
    swirl = t

    def orb(nx, ny, nz, x, y):
        q = math.hypot(nx + 0.12, ny + 0.12)                    # rings round a centre a little up and left, as a ball lit there
        lit_ = -0.6 * nx - 0.7 * ny + 0.4 * nz
        band = math.sin(math.atan2(ny, nx) * 2 + swirl) * math.sin(q * 9 - swirl * 0.5)
        if -0.7 < nx < -0.38 and -0.72 < ny < -0.46 and (nx + 0.54) ** 2 + (ny + 0.6) ** 2 < 0.018:
            return 'tw0'                                        # the glint
        if q < 0.2 + pulse * 0.12:
            return 'orb0'
        if q < 0.42 + pulse * 0.12:
            return 'neonC'
        if q < 0.66 + pulse * 0.08:
            return 'orb1' if band < 0.55 else 'neonC'
        if lit_ < -0.5:
            return 'orb4'
        if lit_ < -0.15:
            return 'orb3'
        return 'orb2' if band < 0.6 else 'orb1'
    sphere(O, cx + 0.5, oy, 17.5, orb)
    O.outlined()

    for c, x in bars:                                           # near bars, rounded by the light
        if c >= 0:
            x = round(x)
            y0, y1 = top - 1 + round(7 * c), ty + round(4.5 * c)
            for y in range(y1, y0 + 1):
                Cf.px(x, y, 'tw0' if c > 0.5 else 'tw2'); Cf.px(x + 1, y, 'ts2')
    for x in range(cx - 21, cx + 22):                           # the cage ring's near half, in front of the orb
        nx = (x + 0.5 - cx) / 20.5
        if abs(nx) < 1:
            yf = ty + 5 * math.sqrt(1 - nx * nx)
            Cf.px(x, yf - 1, 'tw0' if nx < 0.2 else 'tw2'); Cf.px(x, yf, 'tw2' if nx < 0.2 else 'ts1'); Cf.px(x, yf + 1, 'ts3')
    for dx in (-1, 0, 1, 2):                                    # a cap at the cage's top
        Cf.px(cx + dx, ty - 6, 'tw0' if dx < 1 else 'ts1')
    Cf.px(cx, ty - 7, 'neonC'); Cf.px(cx + 1, ty - 7, 'neonC' if f % 10 < 6 else 'orb3')
    A = Layer(cv)                                               # arcs from the pool up to the orb, never the same twice
    for _ in range(1 + (f % 3 == 0)):
        x, y = cx + rnd.randint(-11, 12), top - 1
        while y > oy + 14:
            nxp, nyp = x + rnd.randint(-2, 3), y - rnd.randint(2, 4)
            A.line(x, y, nxp, nyp, 'neonC' if rnd.rand() < 0.75 else 'orb0')
            x, y = nxp, nyp
    if f % 7 in (2, 3):                                         # now and then an arc leaps from the orb to a bar
        c, bx = max(bars, key=lambda cb: cb[0])
        x, y = cx + (8 if bx > cx else -8), oy + 4
        for _ in range(6):
            nxp = x + (2 if bx > x else -2) + rnd.randint(-1, 2)
            nyp = y + rnd.randint(-2, 3)
            A.line(x, y, nxp, nyp, 'neonC')
            x, y = nxp, nyp
    for k in range(3):                                          # sparks, near side
        s = TAU * ((f / N) * 2 + k / 3)
        if math.sin(s) >= 0:
            sx, sy = cx + 27 * math.cos(s), oy + 9 * math.sin(s)
            A.px(sx, sy, 'orb0'); A.px(sx + 1, sy, 'butter'); A.px(sx, sy - 1, 'butter')
    return O, A


def steam(St, cv, f):
    P = cv.P
    for (va, vb, ph) in ((1.2, 1.3, 0.0), (2.7, 1.3, 0.43)):
        x, y = P(va + 0.15, vb + 0.15, H + 14)
        for k in range(4):
            t = (f / N * 2 + ph + k / 4) % 1.0
            if t > 0.9:
                continue
            r = 1.5 + 3.2 * math.sqrt(t)
            puff(St, x + 1 + 9 * t + 1.4 * math.sin(TAU * f / N + k + ph * 7), y - 2 - 28 * t, r,
                 fade=max(0.0, (t - 0.45) * 2.0), seed=k + int(ph * 10), ymin=TOP_ROW)


def frame(f, parts):
    cv, g, Sh, L = parts
    rnd = np.random.RandomState(100 + f)
    W = Layer(cv)
    wall_a(W, cv, A1 + 0.003, 1.4, 2.0, 10, 29, lambda b, z, x, y: control_window(b, z, x, y, f))
    scan = 26 - (f * 3) % 40                                    # the scan line, crossing now and then
    if 11 < scan < 26:
        wall_a(W, cv, A1 + 0.004, 1.43, 1.97, scan, scan + 1, 'neonC')
    Cb, Cf = Layer(cv), Layer(cv)
    O, A = core(Cb, Cf, cv, f, rnd)
    St = Layer(cv)
    steam(St, cv, f)
    return cv, composite(cv, [g, Sh, L, W, Cb, O, Cf, A, St])


if __name__ == '__main__':
    parts = static_parts()
    frames = [frame(f, parts)[1] for f in range(N)]
    out = sys.argv[1] if len(sys.argv) > 1 else str(NC / 'art/out')
    print(fixed_save('power-station-new', parts[0], frames, [DELAY] * N, out, HEIGHT))
    print(report('power-station', frames))
