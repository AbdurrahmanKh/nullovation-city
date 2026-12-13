"""Detail passes for the generics, redrawn to sit beside the PixelLab buildings: walls with material, real shading
lit from the top left, frames and glass, trims that cast short shadows, roof units, and a plot with texture.

Everything planar is painted per pixel through `para`: each pixel is traced back to the point of the face it shows,
so a facade function can lay siding, seams, windows and shadows in the face's own units (tiles across, pixels up).
Light comes from the top left: faces turned to +b (the front-left ones) are lit, faces turned to +a are in shade,
and cast shadows fall to the right, a little down."""
import math
import numpy as np
import kit
from kit import Layer, HX, HY, W, ID, NAME

# ---------------- colors: the kit's named palette, extended in place ----------------
MORE = {
    'inkS': '#2B2542', 'board': '#3B3456', 'boardHi': '#4E466E',          # the city's ink, for dark boards and signs
    'tileHi': '#E2D6EE', 'tileLo': '#CDBEDD', 'joint': '#B9A8D0', 'slabL': '#A792C1', 'slabR': '#8974A5', 'slabEdge': '#5E4F7A',
    'grass0': '#B4D9A0', 'grass1': '#9CC98A', 'grass2': '#84B46C', 'grass3': '#6A9E62', 'grass4': '#4F8257', 'grass5': '#3A675B',
    'bush0': '#A9D58C', 'bush1': '#86BD6E', 'bush2': '#64A05E', 'bush3': '#4A8052', 'bush4': '#356247',
    'shTile': '#B5A3CC', 'shTile2': '#A08EBB', 'shGrass': '#5E9265',
    'smoke0': '#F4F0FA', 'smoke1': '#DCD3EA', 'smoke2': '#C2B6D6',
    'litC': '#FFF2B8', 'flame': '#FFD36E',
}
for _n, _h in MORE.items():
    if _n not in kit.C:
        kit.C[_n] = _h
        kit.RGB[_n] = tuple(int(_h[i:i + 2], 16) for i in (1, 3, 5))
        kit.NAMES.append(_n)
        ID[_n] = len(kit.NAMES)
        NAME[ID[_n]] = _n


def add_colors(cols):
    """A building's own colors, added to the kit's palette once."""
    for n, h in cols.items():
        if n not in kit.C:
            kit.C[n] = h
            kit.RGB[n] = tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
            kit.NAMES.append(n)
            ID[n] = len(kit.NAMES)
            NAME[ID[n]] = n
    assert len(kit.NAMES) < 256


def hn(x, y, k=0):
    """Stable noise in 0..1 for a pixel: the same every frame, so texture never crawls."""
    h = (int(x) * 374761393 + int(y) * 668265263 + k * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536.0


# ---------------- painting planar faces ----------------
def para(L, p0, pu, pv, fn):
    """Paint the parallelogram p0 + u (pu - p0) + v (pv - p0), u and v in 0..1: fn(u, v, x, y) gives a color or None."""
    ux, uy = pu[0] - p0[0], pu[1] - p0[1]
    vx, vy = pv[0] - p0[0], pv[1] - p0[1]
    det = ux * vy - uy * vx
    if abs(det) < 1e-9:
        return
    xs = (p0[0], pu[0], pv[0], pu[0] + vx)
    ys = (p0[1], pu[1], pv[1], pu[1] + vy)
    for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys)))):
        for x in range(int(math.floor(min(xs))), int(math.ceil(max(xs)))):
            dx, dy = x + 0.5 - p0[0], y + 0.5 - p0[1]
            u = (dx * vy - dy * vx) / det
            v = (ux * dy - uy * dx) / det
            if 0 <= u < 1 and 0 <= v < 1:
                c = fn(u, v, x, y) if callable(fn) else fn
                if c:
                    L.px(x, y, c)


def wall_b(L, cv, b, a0, a1, z0, z1, fn):
    """The plane b = const (a front-left face, in the light): fn(a, z, x, y)."""
    P = cv.P
    para(L, P(a0, b, z0), P(a1, b, z0), P(a0, b, z1),
         fn if not callable(fn) else (lambda u, v, x, y: fn(a0 + u * (a1 - a0), z0 + v * (z1 - z0), x, y)))


def wall_a(L, cv, a, b0, b1, z0, z1, fn):
    """The plane a = const (a front-right face, in shade): fn(b, z, x, y). Left to right on screen is b1 to b0."""
    P = cv.P
    para(L, P(a, b1, z0), P(a, b0, z0), P(a, b1, z1),
         fn if not callable(fn) else (lambda u, v, x, y: fn(b1 + u * (b0 - b1), z0 + v * (z1 - z0), x, y)))


def flat(L, cv, a0, b0, a1, b1, z, fn):
    """A level surface at height z: fn(a, b, x, y)."""
    P = cv.P
    para(L, P(a0, b0, z), P(a1, b0, z), P(a0, b1, z),
         fn if not callable(fn) else (lambda u, v, x, y: fn(a0 + u * (a1 - a0), b0 + v * (b1 - b0), x, y)))


def box(L, cv, a0, b0, a1, b1, z0, z1, left, right, top):
    """A box: its lit front-left face, its shaded front-right face and its top. Each is a color or a function."""
    wall_b(L, cv, b1, a0, a1, z0, z1, left)
    wall_a(L, cv, a1, b0, b1, z0, z1, right)
    if top:
        flat(L, cv, a0, b0, a1, b1, z1, top)


def ab_at(cv, x, y, z=0.0):
    """The point of the plane at height z that a pixel shows."""
    X, Y = (x + 0.5 - cv.cx) / HX, (y + 0.5 - cv.top + z) / HY
    return (X + Y) / 2, (Y - X) / 2


def shelf(c, z, z0, cols):
    """Siding: boards `c` px tall; the top row of each board catches the light, the bottom row is the seam."""
    r = (z - z0) % c
    return cols[0] if r >= c - 1 else (cols[2] if r < 1 else cols[1])


# ---------------- shading after the fact ----------------
DARK = {   # one step into shade, for cast shadows: each color to its own darker self
    'tile': 'shTile', 'tileHi': 'tile', 'tileLo': 'shTile', 'joint': 'shTile2', 'shTile': 'shTile2', 'l1': 'tile', 'l2': 'l4', 'l3': 'l4', 'l4': 'l5',
    'rim': 'tile', 'pave': 'lsteel', 'lsteel': 'slabK', 'white': 'l1', 'slabK': 'slabShade',
    'grass0': 'grass2', 'grass1': 'grass3', 'grass2': 'grass3', 'grass3': 'grass4', 'grass4': 'grass5', 'grass5': 'grass5',
    'lawn': 'leaf', 'lawnHi': 'lawn', 'leaf': 'leafDk', 'lawnEdge': 'lawnDark', 'flower': 'rose', 'flowerHi': 'pink',
    'asphalt': 'steel', 'steel': 'l8', 'dirt': 'dirtDk', 'dirtHi': 'dirt', 'gravel': 'dirtHi', 'dirtDk': 'woodDk',
    'butter': 'gold', 'peach': 'coral', 'coral': 'coralDk', 'l5': 'l6', 'l6': 'l7', 'l7': 'l8',
}


def darken(L, mask, table=None, keep=()):
    """Turn the masked pixels of a layer one step darker, color by color (unknown colors stay)."""
    table = table or DARK
    for n, d in table.items():
        if n in keep:
            continue
        sel = mask & (L.c == ID[n])
        L.c[sel] = ID[d]


def shadow_mask(cv, polys):
    """A boolean mask from screen polygons."""
    M = Layer(cv)
    for pts in polys:
        M.poly(pts, 'ink')
    return M.c > 0


SUN = (0.55, -0.42)       # the way shadows fall on the ground, in tiles per tile of height: right, a little down


def cast(cv, foot, h, k=0.014):
    """The shadow polygons of an upright shape with footprint `foot` (plot tiles) and height h (px) on the ground."""
    P = cv.P
    da, db = SUN[0] * h * k, SUN[1] * h * k
    polys = [[P(a, b) for (a, b) in foot], [P(a + da, b + db) for (a, b) in foot]]
    n = len(foot)
    for i in range(n):
        (a0, b0), (a1, b1) = foot[i], foot[(i + 1) % n]
        polys.append([P(a0, b0), P(a1, b1), P(a1 + da, b1 + db), P(a0 + da, b0 + db)])
    return polys


def rect(a0, b0, a1, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


# ---------------- the plot ----------------
def rich_lot(cv, lawns=(), shrubs=(), seed=1, joints=0.5, flowers=5, slab=5, extra=None):
    """The lot's own shape (a 5 px slab under the diamond, as lot.lot draws it), at the PixelLab plots' detail:
    lilac paving in square tiles with joints, a few tiles a shade off and a crack or two, lawns with an edge,
    tufts and flowers, a light rim on the front edges, and a dark outline drawn inside the silhouette, so the
    plot covers exactly the pixels it did."""
    P = cv.P
    g = Layer(cv)
    Lc, B, R, Tp = P(0, 4), P(4, 4), P(4, 0), P(0, 0)
    g.poly([Lc, B, (B[0], B[1] + slab), (Lc[0], Lc[1] + slab)], 'slabL')
    g.poly([B, R, (R[0], R[1] + slab), (B[0], B[1] + slab)], 'slabR')
    g.poly([Tp, R, B, Lc], 'tile')
    rnd = np.random.RandomState(seed)
    jw = 1.0 / (2 * HY)                                         # one pixel of joint, measured along a or b
    off = {(i, j): rnd.rand() for i in range(-1, 12) for j in range(-1, 12)}
    lawn_rects = [tuple(r) for r in lawns]

    def in_lawn(a, b, pad=0.0):
        for (a0, b0, a1, b1) in lawn_rects:
            if a0 + pad <= a < a1 - pad and b0 + pad <= b < b1 - pad:
                return (a0, b0, a1, b1)
        return None
    surf_top = Layer(cv)
    surf_top.poly([Tp, R, B, Lc], 'tile')
    surf = surf_top.c > 0
    ys, xs = np.nonzero(surf)
    for y, x in zip(ys, xs):
        a, b = ab_at(cv, x, y)
        own = extra(a, b, x, y) if extra else None               # a surface of the building's own (a yard)
        if own:
            g.px(x, y, own)
            continue
        lw = in_lawn(a, b)
        if lw:
            a0, b0, a1, b1 = lw
            d_edge = min(a - a0, a1 - a, b - b0, b1 - b)
            # the lawn sits a step below the paving: a dark edge, and the paving's lip shades its back rows
            if d_edge < jw * 1.0:
                col = 'grass5'
            elif (a - a0 < jw * 2.2 and a0 > 0.01) or (b - b0 < jw * 2.2 and b0 > 0.01):
                col = 'grass4'
            else:
                n, m = hn(x // 4, y // 2, seed), hn(x, y, seed + 1)   # patches a few pixels across, and a rare speck
                col = 'grass1' if n < 0.1 else ('grass3' if n > 0.94 else 'grass2')
                if m < 0.012:
                    col = 'grass0' if col != 'grass3' else 'grass2'
            g.px(x, y, col)
            continue
        ia, ib = int(a / joints), int(b / joints)
        fa, fb = a / joints - ia, b / joints - ib
        if fa < jw / joints or fb < jw / joints:
            col = 'joint'
        elif fa < 2 * jw / joints or fb < 2 * jw / joints:
            col = 'tileHi'                                       # each tile's back edges catch the light
        else:
            t = off.get((ia, ib), 0.5)
            col = 'tileLo' if t < 0.18 else 'tile'
            if hn(x, y, 3) < 0.025:
                col = 'tileHi' if hn(x, y, 4) < 0.5 else 'tileLo'
        g.px(x, y, col)
    for (a0, b0, a1, b1) in lawn_rects:                          # tufts and flowers on the lawns
        n = int((a1 - a0) * (b1 - b0) * 12)
        for _ in range(n):
            x, y = P(rnd.uniform(a0 + 0.1, a1 - 0.08), rnd.uniform(b0 + 0.1, b1 - 0.08))
            x, y = int(x), int(y)
            g.px(x, y, 'grass4'); g.px(x + 1, y, 'grass3'); g.px(x, y - 1, 'grass0'); g.px(x + 2, y - 1, 'grass1')
        for _ in range(int(flowers * (a1 - a0) * (b1 - b0) / 3)):
            x, y = P(rnd.uniform(a0 + 0.12, a1 - 0.1), rnd.uniform(b0 + 0.12, b1 - 0.1))
            x, y = int(x), int(y)
            c = ['flower', 'white', 'lavender'][rnd.randint(3)]
            g.px(x, y, c); g.px(x + 1, y + 1, 'grass4')
    for _ in range(3):                                           # a crack or two in the paving
        a, b = rnd.uniform(0.2, 3.8, 2)
        if in_lawn(a, b, -0.1):
            continue
        x, y = P(a, b)
        for k in range(rnd.randint(4, 8)):
            g.px(x + k, y + (k // 2) + (1 if hn(k, a * 100) < 0.3 else 0), 'joint')
    for k in range(int(2 * HX * 4) + 2):                         # the rim of light on the front edges
        t = k / (2 * HX * 4)
        for (x, y, c) in ((Lc[0] + (B[0] - Lc[0]) * t, Lc[1] + (B[1] - Lc[1]) * t + 0.5, 'white'),
                          (B[0] + (R[0] - B[0]) * t, B[1] + (R[1] - B[1]) * t + 0.5, 'rim')):
            if g.get(int(x), int(y)):                            # only on the plot's own pixels
                g.px(x, y, c)
    m = g.c > 0
    # the outline, inside the silhouette, so the plot covers exactly the pixels it did
    inner = m.copy()
    inner[1:, :] &= m[:-1, :]; inner[:-1, :] &= m[1:, :]; inner[:, 1:] &= m[:, :-1]; inner[:, :-1] &= m[:, 1:]
    g.c[m & ~inner] = ID['ink']
    S = Layer(cv)
    for (a, b) in shrubs:
        shrub(S, *P(a, b), seed=int(a * 10 + b * 7))
    S.outlined()
    return g, S


def shrub(L, x, y, r=7, ry=None, seed=0):
    """A round shrub lit from the top left: five greens, leaf clumps, a highlight, the outline added by the layer."""
    ry = ry or r * 0.72
    cx, cy = x, y - ry + 1
    for yy in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for xx in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = (xx + 0.5 - cx) / r, (yy + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d > 1:
                continue
            bump = 0.18 * math.sin(xx * 1.7 + seed) * math.sin(yy * 2.3 + seed)   # leaf clumps
            t = (dx * 0.55 + dy * 0.85) + bump + (hn(xx, yy, seed) - 0.5) * 0.25
            col = 'bush0' if t < -0.62 else ('bush1' if t < -0.15 else ('bush2' if t < 0.35 else ('bush3' if t < 0.75 else 'bush4')))
            L.px(xx, yy, col)


def ground_shadow(g, cv, polys, table=None):
    darken(g, shadow_mask(cv, polys), table)


# ---------------- round things ----------------
def cone(L, cx, cy, rx, hc, fn, ry=None, smax=lambda th: 1.0):
    """An upright cone (a parasol, a traffic cone): its rim an iso ellipse centred at (cx, cy), its tip hc px above.
    fn(theta, s, x, y) colors each pixel: theta round the axis (0 = screen right, +pi/2 = toward the viewer),
    s from the tip (0) to the rim (1). smax(theta) lets the rim scallop past 1."""
    ry = ry or rx / 2
    top = cy - hc
    for y in range(int(top) - 1, int(cy + ry * 1.2) + 2):
        for x in range(int(cx - rx * 1.15) - 1, int(cx + rx * 1.15) + 2):
            X, Yh = x + 0.5 - cx, y + 0.5 - cy + hc
            qa = hc * hc / (ry * ry) - 1
            qb = -2 * hc * Yh / (ry * ry)
            qc = X * X / (rx * rx) + Yh * Yh / (ry * ry)
            roots = []
            if abs(qa) < 1e-9:
                if qb:
                    roots = [-qc / qb]
            else:
                disc = qb * qb - 4 * qa * qc
                if disc >= 0:
                    sq = math.sqrt(disc)
                    roots = sorted([(-qb - sq) / (2 * qa), (-qb + sq) / (2 * qa)])
            for s in roots:
                if s <= 1e-6:
                    continue
                th = math.atan2((Yh / s - hc) / ry, X / (s * rx))
                if s <= smax(th):
                    c = fn(th, s, x, y)
                    if c:
                        L.px(x, y, c)
                    break


def cylinder(L, cx, cy, rx, h, side, top, ry=None):
    """An upright cylinder standing on the iso ellipse centred at (cx, cy): side(theta, z, x, y) paints its front
    half (theta from 0 at the right to pi at the left), top(dx, dy, x, y) its lid."""
    ry = ry or rx / 2
    for y in range(int(cy - h - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            X = x + 0.5 - cx
            if abs(X) > rx:
                continue
            yb = ry * math.sqrt(max(0.0, 1 - (X / rx) ** 2))        # the front of the base ellipse below this column
            Yl = y + 0.5 - (cy - h)
            if (X / rx) ** 2 + (Yl / ry) ** 2 <= 1:
                c = top(X, Yl, x, y) if callable(top) else top
            elif cy - h <= y + 0.5 <= cy + yb:
                th = math.acos(max(-1.0, min(1.0, X / rx)))
                c = side(th, cy + yb - (y + 0.5), x, y) if callable(side) else side
            else:
                continue
            if c:
                L.px(x, y, c)


def ellipse_mask(cv, cx, cy, rx, ry):
    yy, xx = np.mgrid[0:cv.h, 0:W]
    return ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1


# ---------------- small things ----------------
def puff(L, x, y, r, fade=0.0, seed=0, ymin=-1):
    """A puff of steam or smoke: light on its top left, a darker lower right, breaking up into dither as it fades."""
    for yy in range(int(y - r) - 1, int(y + r) + 2):
        for xx in range(int(x - r) - 1, int(x + r) + 2):
            dx, dy = (xx + 0.5 - x) / r, (yy + 0.5 - y) / (r * 0.85)
            d = dx * dx + dy * dy
            if d > 1:
                continue
            if fade > 0 and hn(xx, yy, seed) < fade * (0.6 + 0.4 * d) or yy < ymin:
                continue
            t = dx * 0.6 + dy * 0.8
            L.px(xx, yy, 'smoke0' if t < -0.25 else ('smoke1' if t < 0.45 else 'smoke2'))


def glyphs(L, x0, y0, rows, col, slope=0.5, scale=1):
    """A little bitmap on a b = const face: each column drops by `slope` px, as the face's lines do."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                for sx in range(scale):
                    xx = x0 + i * scale + sx
                    L.px(xx, y0 + j + math.floor((i * scale + sx) * slope), col(ch) if callable(col) else col)


def fixed_save(name, cv, frames, delays, out_dir, height, disposal=2):
    """kit.save, with the canvas cut to the art's agreed height (the art reaches the top row in some frame)."""
    stack = np.stack(frames)
    top = cv.h - height
    assert not (stack[:, :top] > 0).any(), (name, 'art above the agreed height')
    assert (stack[:, top] > 0).any(), (name, 'art does not reach the agreed height')
    return kit.save(name, cv, frames, delays, out_dir, disposal=disposal)


# ---------------- added for the home, hangar, research lab and habitat pod ----------------
def upright(L, cv, foot, z0, z1, fn, samples=4000, ztop=None):
    """An upright wall on any convex footprint (plot tiles, counter-clockwise seen from above), painted per pixel:
    fn(a, b, z, na, nb, x, y) gives a color or None, with (na, nb) the wall's outward normal there. Each screen column
    shows the wall's front-most point, as kit.prism finds it. ztop(a, b), when given, is the wall's top height there."""
    P = cv.P
    pts = foot + [foot[0]]
    segs, total = [], 0.0
    for i in range(len(foot)):
        (a0, b0), (a1, b1) = pts[i], pts[i + 1]
        ln = math.hypot(a1 - a0, b1 - b0)
        segs.append((a0, b0, a1, b1, total, ln))
        total += ln
    cols = {}
    for k in range(samples):
        s = total * k / samples
        for (a0, b0, a1, b1, s0, ln) in segs:
            if ln and s0 <= s < s0 + ln:
                t = (s - s0) / ln
                a, b = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
                na, nb = (b1 - b0) / ln, -(a1 - a0) / ln
                if na + nb > 0:
                    xi = int(math.floor(P(a, b)[0]))
                    if xi not in cols or a + b > cols[xi][0]:
                        cols[xi] = (a + b, a, b, na, nb)
                break
    for xi, (_, a, b, na, nb) in cols.items():
        _, ybase = P(a, b)
        zt = ztop(a, b) if ztop else z1
        for y in range(int(math.floor(ybase - zt)), int(math.floor(ybase - z0))):
            z = ybase - (y + 0.5)
            c = fn(a, b, z, na, nb, xi, y)
            if c:
                L.px(xi, y, c)


def pane(u, z, u0, u1, z0, z1, frame, on=False, lit=True, cross=True, fw=0.035, warm=('litC', 'butter', 'gold')):
    """A framed window, u along the face left to right on screen, z up. frame: (its light side, its dark side, the
    mullions). Glass with a diagonal streak of reflection, the head shading its top; lit warm when `on`, a brighter
    streak and a darker foot, so it reads as a room at night. None outside the window."""
    if not (u0 <= u < u1 and z0 <= z < z1):
        return None
    if u < u0 + fw or z >= z1 - 1:
        return frame[0]
    if u >= u1 - fw or z < z0 + 1:
        return frame[1]
    m = (u0 + u1) / 2
    if cross and (abs(u - m) < 0.017 or abs(z - (z0 + z1) / 2) < 0.5):
        return frame[2]
    t = (u - u0) / (u1 - u0) * 12 - (z - z0)
    if on:
        if z < z0 + 2.5:
            return warm[2]
        return warm[0] if -3 < t < 0 else warm[1]
    if z >= z1 - 2.5:
        return 'g5' if lit else 'g7'
    if -4 < t < -1:
        return 'g0' if lit else 'g3'
    if -6 < t < -5:
        return 'g1' if lit else 'g4'
    return 'g3' if lit else 'g5'


def lit_ramp(t, cols, x, y):
    """A ramp from lit (t = 0) to shaded (t = 1) with a checker dither at each step, as kit.ramp, but the dither only
    in a thin band at each boundary, so faces stay calm."""
    t = min(max(t, 0.0), 0.9999) * (len(cols) - 1)
    i = int(t)
    f = t - i
    if i + 1 < len(cols) and 0.42 < f < 0.58 and (x + y) % 2 == 0:
        return cols[i + 1]
    if i + 1 < len(cols) and f >= 0.58:
        return cols[i + 1]
    return cols[i]

