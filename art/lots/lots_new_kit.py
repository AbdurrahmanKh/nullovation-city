"""Kit for the redrawn park lots (lots_new.py): the city's own colors added to lots_kit's palette, a layer with depth
for painter's order, soft shading with ordered dithering, a textured lawn, cast shadows toward the lower right, and the
small things a park is made of. Light comes from the top left: left faces lit, right faces in shade, highlights top
left, shadows to the lower right. Everything draws on a 256 by 160 canvas whose last 128 rows are the lot."""
import math
import numpy as np
import lots_kit as K

# ---------------- palette: lots_kit's colors plus the city's own (kit.py, the PixelLab lots) ----------------
EXTRA = {
    # lawn, light to dark, and its cast shadow
    'gT': '#B9DCA0', 'gL': '#9AC68A', 'gM': '#86B47C', 'gM2': '#7DAC78', 'gD': '#5F9268', 'gS': '#6E9C7A', 'gSd': '#5A8670',
    # foliage, light to dark
    'fT': '#C2E3A6', 'fL': '#8CC27E', 'fM': '#6FA870', 'fD': '#38665A',
    # mint foliage, for a second kind of tree
    'tT': '#BDEBD3', 'tL': '#8FD3B0', 'tM': '#62B596', 'tD': '#3F8E7A', 'tDD': '#2C6A63',
    # blossom
    'bT': '#FCE4EE', 'bM': '#E99AB6', 'bD': '#B9738F', 'bDD': '#8B5571',
    # bark and wood
    'barkL': '#A8866F', 'barkD': '#6A4F45', 'wd0': '#D3AD8E', 'wd1': '#B58D72', 'wd2': '#93705E', 'wd3': '#6E5446',
    # soil
    'so0': '#A0806A', 'so1': '#84654F', 'so2': '#6A4E40', 'so3': '#523B33',
    # gravel path and its edge
    'pa0': '#EEE8F4', 'pa1': '#DDD5E5', 'pa2': '#CCC1DA', 'pa3': '#BBAED0', 'paS': '#BCB0CF',
    # paving
    'pvL': '#E0D4EA', 'pvD': '#CDBEDD', 'pvS': '#B9A9CF', 'pvSd': '#A796BF',
    # stone
    'st0': '#F7F4FB', 'st1': '#E4DEEC', 'st2': '#CBC1DA', 'st3': '#ABA0C0', 'st4': '#8C80A3', 'st5': '#6C6283',
    # metal
    'm0': '#A49DC0', 'm1': '#7E7799', 'm2': '#5F5876', 'm3': '#433D58',
    # lights (they keep shining at night: warm butter, gold, neon pink and cyan)
    'lit0': '#FFF4C0', 'lit1': '#FFE38A', 'lit2': '#F2C75C', 'lit3': '#FFF2B8',
    'nC': '#3FE0F0', 'nC2': '#6CF6FF', 'nP': '#EE4C93', 'nP2': '#FF6AB4',
    # flowers (none of them counts as a light, so they darken at night)
    'fpk': '#F4A3C3', 'fpkL': '#FBD3E3', 'fpkD': '#D9799F', 'fco': '#F29A74', 'fcoL': '#FFB797', 'fcoD': '#C9705A',
    'fye': '#F2B25C', 'fyeL': '#E8BE6E', 'fyeD': '#C98E3E', 'fla': '#B7A5F0', 'flaL': '#E0D8FB', 'flaD': '#8E7BD0',
    'fbl': '#6FA5DE', 'fblL': '#9CC7F3', 'fblD': '#5282B8', 'fwh': '#F7F2FA',
    # creatures and machines
    'du0': '#FAF8FC', 'du1': '#DCD5E6', 'du2': '#B6ABCA', 'bill': '#F29A74', 'billD': '#D2785A',
    'chk': '#DCBE7A', 'chkD': '#B89A5E', 'bird0': '#C8BEDA', 'bird1': '#9C90B4', 'bird2': '#6F6488',
    'rb0': '#C4F0EB', 'rb1': '#7FD6CE', 'rb2': '#3FA79E', 'rb3': '#2E7F78',
    'pc0': '#FAD4D0', 'pc1': '#FFB797', 'pc2': '#E58F72', 'pc3': '#B96B57',
    'pkD': '#7E4A63',
}
for _k, _v in EXTRA.items():
    assert _k not in K.C, _k
    K.C[_k] = _v
    K.RGB[_k] = tuple(int(_v[i:i + 2], 16) for i in (1, 3, 5))
    K.NAMES.append(_k)
    K.ID[_k] = len(K.NAMES)
    K.NAME[K.ID[_k]] = _k
assert len(K.NAMES) <= 255, len(K.NAMES)
ID, NAME, RGB = K.ID, K.NAME, K.RGB

W = K.W
PAD = 32                          # rows above the lot, to catch anything that would rise past the image's top
HH = 128 + PAD
LT = PAD                          # the lot's top corner


def LP(a, b, z=0):
    return (128 + (a - b) * 32, LT + (a + b) * 16 - z)


def ab(x, y):
    """Screen to plot coordinates on the ground."""
    u, v = (x - 128) / 32, (y - LT) / 16
    return (v + u) / 2, (v - u) / 2


BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5


def ramp(cols, t, x, y, dith=1.0):
    """t 0 = first (lightest) color, 1 = last; ordered dithering between neighbouring steps."""
    n = len(cols)
    v = t * n + BAYER[int(y) % 4][int(x) % 4] * dith
    return cols[min(n - 1, max(0, int(math.floor(v))))]


class Layer(K.Layer):
    def __init__(self, depth=0.0):
        self.c = np.zeros((HH, W), dtype=np.int16)
        self.depth = depth

    def px(self, x, y, col):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < W and 0 <= y < HH and col:
            self.c[y, x] = ID[col]

    def get(self, x, y):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < W and 0 <= y < HH:
            return NAME.get(int(self.c[y, x]))
        return None

    def sprite(self, x, y, rows, legend, flip=False):
        """Paint an ASCII sprite with its bottom-left anchor... rows top to bottom, (x, y) = the anchor cell 'X' or
        the bottom row's first column when there is none."""
        ax, ay = 0, len(rows) - 1
        for j, r in enumerate(rows):
            if 'X' in r:
                ax, ay = r.index('X'), j
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch in '. ':
                    continue
                col = legend.get(ch) if ch != 'X' else legend.get('X')
                if col:
                    dx = i - ax
                    self.px(x + (-dx if flip else dx), y + j - ay, col)

    def mask(self):
        return self.c > 0


def outline_of(m):
    n = np.zeros_like(m)
    n[1:, :] |= m[:-1, :]; n[:-1, :] |= m[1:, :]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
    return n & ~m


# ---------------- lighting ----------------
_LV = np.array([-0.52, -0.62, 0.59]); _LV = _LV / np.linalg.norm(_LV)


def sphere_t(nx, ny):
    """Shade of a round surface at (nx, ny) in -1..1 (screen): 0 lit, 1 dark."""
    r2 = nx * nx + ny * ny
    nz = math.sqrt(max(0.0, 1 - r2))
    lam = nx * _LV[0] + ny * _LV[1] + nz * _LV[2]
    return min(1.0, max(0.0, 0.5 - 0.62 * lam))


class Noise:
    """Smooth value noise in screen space, stretched 2:1 so its clumps lie flat like the iso ground."""
    def __init__(self, seed, cell=8.0, stretch=2.0):
        r = np.random.RandomState(seed)
        self.g = r.rand(64, 64)
        self.cell, self.st = cell, stretch

    def __call__(self, x, y):
        u, v = x / (self.cell * self.st), y / self.cell
        i, j = int(math.floor(u)), int(math.floor(v))
        fu, fv = u - i, v - j
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        g = self.g
        a = g[j % 64, i % 64] * (1 - fu) + g[j % 64, (i + 1) % 64] * fu
        b = g[(j + 1) % 64, i % 64] * (1 - fu) + g[(j + 1) % 64, (i + 1) % 64] * fu
        return a * (1 - fv) + b * fv


# ---------------- ground ----------------
def diamond_mask():
    g = Layer()
    g.poly([(128, LT - 0.5), (257, LT + 64), (128, LT + 128.5), (-1, LT + 64)], 'lw')
    return g.c > 0


DIAMOND = diamond_mask()


def curb(g):
    for k in range(128):                     # the curb line all round, as today, so the lot meets the sidewalk cleanly
        g.px(k, LT + 64 - k / 2, 'pvj'); g.px(255 - k, LT + 64 - k / 2, 'pvj')
        g.px(k, LT + 64 + k / 2, 'pvj'); g.px(255 - k, LT + 64 + k / 2, 'pvj')


def lawn(g, seed, mask=None):
    """Grass with texture: broad lighter and darker clumps, dithered at their edges, and finer mottling."""
    big, fine = Noise(seed, 9), Noise(seed + 1, 3, 1.6)
    m = DIAMOND if mask is None else mask
    for y, x in zip(*np.nonzero(m)):
        v = big(x, y) * 0.75 + fine(x, y) * 0.35 - 0.55
        v += BAYER[y % 4][x % 4] * 0.16
        col = 'lw'
        if v > 0.24:
            col = 'lwh'
        elif v > 0.09:
            col = 'gL'
        elif v < -0.3:
            col = 'gM2'
        elif v < -0.16:
            col = 'gM'
        g.c[y, x] = ID[col]


TUFTS = [
    ['.h.', 'd.d'],
    ['..h..', 'h.d.h', 'd.D.d'],
    ['.h..', 'd.dh', '.D.d'],
    ['h.h', 'dDd'],
]


def tufts(g, rnd, n, ok, kinds=(0, 1, 2, 3)):
    """Little grass tufts: dark blades with a lit tip, where ok(x, y) allows."""
    placed = 0
    tries = 0
    while placed < n and tries < n * 30:
        tries += 1
        x, y = rnd.randint(4, W - 4), rnd.randint(LT + 4, LT + 124)
        if not (DIAMOND[y, x] and ok(x, y)):
            continue
        t = TUFTS[kinds[rnd.randint(len(kinds))]]
        leg = {'h': 'gL' if rnd.rand() < 0.6 else 'gT', 'd': 'lwd', 'D': 'gD'}
        g.sprite(x, y, t, leg)
        placed += 1


def dots(g, rnd, n, ok, cols):
    """Tiny flowers in the grass: a petal pixel pair and a lighter one above."""
    placed, tries = 0, 0
    while placed < n and tries < n * 30:
        tries += 1
        x, y = rnd.randint(4, W - 4), rnd.randint(LT + 4, LT + 124)
        if not (DIAMOND[y, x] and ok(x, y)):
            continue
        c = cols[rnd.randint(len(cols))]
        g.px(x, y, c[0]); g.px(x + 1, y, c[1] if len(c) > 1 else c[0])
        g.px(x, y + 1, 'lwd')
        placed += 1


# ---------------- shadows ----------------
SHADOW = {}


def _shadow_map():
    sm = np.arange(256, dtype=np.int16)
    grass = ['lw', 'lwh', 'gL', 'gM', 'gM2', 'lwd', 'gT', 'gD', 'lws', 'leaf', 'leafd']
    for n in grass:
        sm[ID[n]] = ID['gS']
    for n in ('pa0', 'pa1', 'pa2', 'pa3', 'pv', 'pvh', 'pvL', 'pvD', 'wh', 'wh2', 'pk0'):
        sm[ID[n]] = ID['pvS']
    for n in ('pvj', 'sl', 'pvS', 'paS'):
        sm[ID[n]] = ID['pvSd']
    for n in ('so0', 'so1'):
        sm[ID[n]] = ID['so2']
    for n in ('st0', 'st1'):
        sm[ID[n]] = ID['st2']
    for n in ('st2',):
        sm[ID[n]] = ID['st3']
    for n in ('g0', 'g1', 'g2'):
        sm[ID[n]] = ID['g3']
    for n in ('g3', 'g4'):
        sm[ID[n]] = ID['g5']
    for n in ('g5',):
        sm[ID[n]] = ID['g6']
    sm[ID['gS']] = ID['gSd']
    return sm


SHADOW_MAP = _shadow_map()


class Shadow:
    def __init__(self):
        self.m = np.zeros((HH, W), dtype=bool)

    def ellipse(self, cx, cy, rx, ry):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            d = (y + 0.5 - cy) / ry
            if abs(d) >= 1:
                continue
            half = rx * math.sqrt(1 - d * d)
            x0, x1 = round(cx - half), round(cx + half)
            if 0 <= y < HH:
                self.m[y, max(0, x0):max(0, min(W, x1))] = True

    def from_mask(self, m, dx, dy):
        """The silhouette of an object cast on the ground, sheared down to the right."""
        s = np.zeros_like(m)
        s[max(0, dy):, max(0, dx):] = m[:HH - max(0, dy), :W - max(0, dx)]
        self.m |= s


def apply_shadow(out, m):
    out[m] = SHADOW_MAP[out[m]]


# ---------------- painter's order ----------------
def compose(ground, sprites, top=()):
    out = ground.copy()
    for L in sorted(sprites, key=lambda s: s.depth):
        m = L.c > 0
        out[m] = L.c[m]
    for L in top:
        m = L.c > 0
        out[m] = L.c[m]
    return out


# ---------------- round things: bushes and canopies ----------------
FOLIAGE = {
    'green': ['fT', 'fL', 'fM', 'leaf', 'leafd', 'fD'],
    'mint': ['tT', 'tL', 'tM', 'tD', 'tDD', 'fD'],
    'blossom': ['bT', 'pk0', 'pk1', 'bM', 'bD', 'bDD'],
    'dark': ['fL', 'fM', 'leaf', 'leafd', 'fD', 'fD'],
}


def lumps(L, parts, kind='green', seed=0, sparkle=0.05, outline=True, bias=0.0, whole=0.55):
    """A cloud of round lumps [(cx, cy, rx, ry)], drawn back to front. Each pixel is shaded partly as the whole cloud
    (one ball lit from the top left: a light crown, a dark underside) and partly as its own lump, through a leafy
    clumped texture; a lump's top-left rim over the one behind it takes the next darker tone, glints sit on the lit
    crown, and a dark outline goes round the whole."""
    ramp_ = FOLIAGE[kind]
    rnd = np.random.RandomState(seed)
    tex = Noise(seed + 7, 2.2, 1.0)
    own = np.full((HH, W), -1, dtype=np.int16)
    xs_ = [p[0] - p[2] for p in parts] + [p[0] + p[2] for p in parts]
    ys_ = [p[1] - p[3] for p in parts] + [p[1] + p[3] for p in parts]
    gx, gy = (min(xs_) + max(xs_)) / 2, (min(ys_) + max(ys_)) / 2
    grx, gry = (max(xs_) - min(xs_)) / 2, (max(ys_) - min(ys_)) / 2
    order = sorted(range(len(parts)), key=lambda i: parts[i][1])
    tone = {}
    for i in order:
        cx, cy, rx, ry = parts[i]
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                if nx * nx + ny * ny > 1 or not (0 <= x < W and 0 <= y < HH):
                    continue
                own[y, x] = i
                gt = sphere_t((x + 0.5 - gx) / grx * 0.95, (y + 0.5 - gy) / gry * 0.95)
                lt = sphere_t(nx, ny)
                t = whole * gt + (1 - whole) * lt + bias + (tex(x, y) - 0.5) * 0.42
                k = min(3, max(0, int(math.floor(t * 4 + BAYER[y % 4][x % 4] * 0.35))))
                tone[(y, x)] = k
    for (y, x), k in tone.items():                      # seams: a lump's top-left rim over the lump behind it
        i = own[y, x]
        for dx, dy in ((0, -1), (-1, 0), (-1, -1)):
            yy, xx = y + dy, x + dx
            j = own[yy, xx] if 0 <= yy < HH and 0 <= xx < W else -1
            if j >= 0 and j != i and parts[j][1] < parts[i][1] - 0.5:
                tone[(yy, xx)] = min(4, tone[(yy, xx)] + 1)
    for (y, x), k in tone.items():
        L.px(x, y, ramp_[1 + k])
    keys = [p for p, k in tone.items() if k == 0]
    for _ in range(int(len(tone) * sparkle)):            # leaf glints, only where the crown is lit
        if not keys:
            break
        y, x = keys[rnd.randint(len(keys))]
        L.px(x, y, ramp_[0])
        if rnd.rand() < 0.5:
            L.px(x + 1, y, ramp_[0])
    if outline:
        L.outlined()
    return own >= 0


def bush(L, x, y, r, kind='green', seed=0, n=3, flowers=None, rnd=None):
    """A shrub sitting on the ground at (x, y): a few overlapping lumps; optional flowers dotted on its lit side."""
    rnd = rnd or np.random.RandomState(seed)
    parts = [(x, y - r * 0.75, r, r * 0.78)]
    for k in range(n - 1):
        ang = rnd.uniform(-2.6, -0.4) if k == 0 else rnd.uniform(0.3, 2.8)
        rr = r * rnd.uniform(0.6, 0.8)
        parts.append((x + math.cos(ang) * r * 0.75 + rnd.uniform(-1, 1), y - rr * 0.7 + min(0, math.sin(ang)) * r * 0.25, rr, rr * 0.78))
    m = lumps(L, parts, kind, seed, outline=False)
    if flowers:
        ys, xs = np.nonzero(m)
        for _ in range(int(len(xs) * 0.06)):
            k = rnd.randint(len(xs))
            fx, fy = xs[k], ys[k]
            if m[fy - 1, fx] if fy > 0 else False:
                c = flowers[rnd.randint(len(flowers))]
                L.px(fx, fy, c[0]); L.px(fx, fy - 1, c[1])
    L.outlined()
    return parts


def bush_shadow(S, x, y, r):
    S.ellipse(x + r * 0.45, y + 0.5, r * 1.05, r * 0.42)


def tree(L, S, x, y, r, kind='green', seed=0, trunk=9):
    """A round tree: a two-tone trunk with a root flare, a canopy of lumps, its shadow to the lower right."""
    x, y = round(x), round(y)
    rnd = np.random.RandomState(seed)
    S.ellipse(x + r * 0.55 + 1, y + 1, r * 1.05, r * 0.42)
    for zz in range(0, trunk + 3):
        L.px(x - 1, y - zz, 'barkL'); L.px(x, y - zz, 'bark'); L.px(x + 1, y - zz, 'barkD')
    L.px(x - 2, y, 'barkL'); L.px(x + 2, y, 'barkD')
    cy = y - trunk - r * 0.7
    parts = [(x, cy, r, r * 0.86)]
    for k, ang in enumerate((-2.5, -0.7, 0.4, 2.7, -1.6)):
        ang += rnd.uniform(-0.25, 0.25)
        rr = r * rnd.uniform(0.55, 0.7)
        parts.append((x + math.cos(ang) * r * 0.62, cy + math.sin(ang) * r * 0.5, rr, rr * 0.88))
    m = lumps(L, parts, kind, seed)
    return parts, m


def blossom_dots(L, m, rnd, cols, frac=0.05):
    ys, xs = np.nonzero(m)
    for _ in range(int(len(xs) * frac)):
        k = rnd.randint(len(xs))
        L.px(xs[k], ys[k], cols[rnd.randint(len(cols))])


# ---------------- boxes ----------------
def box(L, a0, b0, a1, b1, z0, z1, top, left, right):
    """An upright box: its +b face (lit, front left), its +a face (shade, front right) and its top."""
    if left:
        L.poly([LP(a0, b1, z1), LP(a1, b1, z1), LP(a1, b1, z0), LP(a0, b1, z0)], left)
    if right:
        L.poly([LP(a1, b0, z1), LP(a1, b1, z1), LP(a1, b1, z0), LP(a1, b0, z0)], right)
    if top:
        L.poly([LP(a0, b0, z1), LP(a1, b0, z1), LP(a1, b1, z1), LP(a0, b1, z1)], top)


def box_shadow(S, a0, b0, a1, b1, h, k=0.5):
    """A short cast shadow toward the lower right: the footprint stretched along +a by k times the height."""
    d = h * k / 32
    pts = [LP(a0, b0), LP(a1 + d, b0), LP(a1 + d, b1), LP(a0 + d, b1), LP(a0, b1)]
    tmp = Layer()
    tmp.poly(pts, 'ol')
    S.m |= tmp.c > 0


# ---------------- small things ----------------
def bench(L, S, a, b, along='a', seat='wood', ln=0.5):
    """A park bench: dark metal legs, a slatted seat and a two-slat back on posts, drawn as crisp 2:1 lines.
    along='a': the bench runs along a and faces +b (down left), its back on the far side; along='b': it runs along b
    and faces +a (down right). The face toward the light is lighter."""
    cols = {'wood': ('wd0', 'wd1', 'wd2', 'wd3'), 'pink': ('pk0', 'pk1', 'pk3', 'pkD'), 'mint': ('rb0', 'rb1', 'rb2', 'rb3'),
            'coral': ('pc0', 'pc1', 'pc2', 'pc3')}[seat]
    t0, t1, t2, t3 = cols
    dp = 0.12
    if along == 'a':
        Q = lambda s, d, z: LP(a + s, b + d, z)          # s along the bench, d toward its front
        box_shadow(S, a, b, a + ln, b + dp, 7, 0.9)
        front_lit = True
    else:
        Q = lambda s, d, z: LP(a + d, b + s, z)
        box_shadow(S, a, b, a + dp, b + ln, 7, 0.9)
        front_lit = False
    seg = lambda s0, s1, d, z, c: L.line(*Q(s0, d, z), *Q(s1, d, z), c)
    for s in (0.04, ln - 0.04):                             # legs: back pair, then front pair
        for z in range(0, 5):
            x, y = Q(s, 0.01, z); L.px(x, y, 'm3')
        for z in range(0, 4):
            x, y = Q(s, dp - 0.01, z); L.px(x, y, 'm2' if front_lit else 'm3'); L.px(x + 1, y, 'm3')
    for k, d in enumerate(np.linspace(0.0, dp, 5)):         # the seat, back to front, a slat line every other row
        seg(0, ln, d, 5, (t1 if k % 2 else t0) if front_lit else (t2 if k % 2 else t1))
    seg(0, ln, dp, 4, t2 if front_lit else t3)               # the seat's front edge
    for s in (0.02, ln - 0.02):                              # posts up to the back
        for z in range(5, 13):
            x, y = Q(s, 0.0, z); L.px(x, y, 'm2')
    seg(0, ln, 0.0, 12, t0); seg(0, ln, 0.0, 11, t1 if front_lit else t2)          # top slat
    seg(0, ln, 0.0, 9, t0 if front_lit else t1); seg(0, ln, 0.0, 8, t1 if front_lit else t2)   # lower slat
    L.outlined()


LAMP = [
    '..oo..',
    '.oMNo.',
    'oMMMNo',
    'oYWWYo',
    'oYWYYo',
    'oYYYEo',
    'oNNNNo',
    '.oMNo.',
]


def lamp(L, S, x, y, h=20, head='warm'):
    """A lamp post: a base, a two-tone post and a lantern whose glass keeps shining at night."""
    x, y = round(x), round(y)
    S.ellipse(x + 4, y + 1, 4, 1.6)
    for zz in range(0, h):
        L.px(x, y - zz, 'm1'); L.px(x + 1, y - zz, 'm3')
    for dx in (-1, 0, 1, 2):
        L.px(x + dx, y, 'm2' if dx < 2 else 'm3'); L.px(x + dx, y - 1, 'm1' if dx < 1 else 'm2')
    lit = {'warm': ('lit0', 'lit1', 'lit2'), 'cyan': ('nC2', 'nC', 'g4'), 'pink': ('nP2', 'nP', 'pk3')}[head]
    L.sprite(x - 2, y - h, LAMP, {'o': 'ol', 'M': 'm1', 'N': 'm2', 'Y': lit[1], 'W': lit[0], 'E': lit[2], 'P': 'm1', 'q': 'm3'})
    L.outlined()


def rock(L, S, x, y, w, h, seed=0, cols=('st1', 'st2', 'st3', 'st4', 'st5')):
    """A low boulder: a broad, flat-topped lump with a smaller one leaning on it, lit from the top left."""
    rnd = np.random.RandomState(seed)
    S.ellipse(x + w * 0.45 + 1, y, w * 0.95, h * 0.45)
    parts = [(x, y - h * 0.45, w * 0.55, h * 0.5), (x + w * rnd.uniform(0.3, 0.5), y - h * 0.25, w * 0.32, h * 0.3)]
    lumps_stone(L, parts, cols, rnd)
    L.outlined()


def lumps_stone(L, parts, cols, rnd):
    for cx, cy, rx, ry in parts:
        for yy in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for xx in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx, ny = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
                if nx * nx + abs(ny) ** 2.6 <= 1:                 # flatter on top than a ball
                    t = sphere_t(nx, ny * 0.8) * 0.8 + 0.25
                    if ny < -0.45:
                        t -= 0.2                                  # its top catches the light
                    L.px(xx, yy, ramp(cols, t, xx, yy, 0.5))


def bin_(L, S, x, y, body=('rb0', 'rb1', 'rb2')):
    """A round litter bin with a lid."""
    x, y = round(x), round(y)
    S.ellipse(x + 3, y + 1, 4.5, 2)
    for yy in range(y - 8, y + 1):
        for dx in range(-3, 4):
            L.px(x + dx, yy, ramp(list(body), (dx + 3.5) / 7, x + dx, yy, 0.8))
    for dx in range(-3, 4):
        L.px(x + dx, y - 9, 'm1'); L.px(x + dx, y - 10, 'm0' if dx < 1 else 'm1')
    L.px(x - 2, y - 11, 'm0'); L.px(x - 1, y - 11, 'm0'); L.px(x, y - 11, 'm1'); L.px(x + 1, y - 11, 'm1')
    for dx in range(-3, 4):
        L.px(x + dx, y - 5, body[2])
    L.outlined()


def flower_clump(L, x, y, petal, rnd, n=5, spread=4):
    """A low clump of flowers on short stems, no outline: green leaves with coloured heads on top."""
    c0, c1, c2 = petal
    for k in range(n):
        fx, fy = x + rnd.randint(-spread, spread + 1), y + rnd.randint(-1, 2)
        L.px(fx, fy, 'leafd'); L.px(fx, fy - 1, 'leaf')
        L.px(fx - 1, fy - 2, c2); L.px(fx, fy - 2, c0); L.px(fx, fy - 3, c1)


# ---------------- creatures, per frame ----------------
def butterfly(L, x, y, f, col, col2):
    x, y = round(x), round(y)
    L.px(x, y, 'ol'); L.px(x, y - 1, 'ol')
    if f % 2 == 0:                                   # wings up
        for dx, dy, c in ((-1, -1, col), (-2, -2, col), (-1, -2, col2), (1, -1, col), (2, -2, col), (1, -2, col2), (-2, -1, col), (2, -1, col)):
            L.px(x + dx, y + dy, c)
    else:                                             # wings flat
        for dx, dy, c in ((-1, 0, col), (-2, 0, col2), (-3, -1, col), (1, 0, col), (2, 0, col2), (3, -1, col), (-2, -1, col), (2, -1, col)):
            L.px(x + dx, y + dy, c)


def drift(f, N, cx, cy, rx, ry, k1=1, k2=2, ph=0.0, ph2=None):
    t = 2 * math.pi * f / N
    return cx + rx * math.sin(k1 * t + ph), cy + ry * math.sin(k2 * t + (ph * 1.7 if ph2 is None else ph2))


# ---------------- night preview (a port of 30-pixel.js nightOf, for checking only) ----------------
NIGHT = {
    '#2B2542': '#0D0A16', '#5A5073': '#0E0B18', '#7A7394': '#3B3456', '#908BA5': '#2E2942',
    '#B6ABCA': '#2A243E', '#CBC2DB': '#373050', '#D6CEE2': '#4A4268', '#E1DAE9': '#3D3656',
    '#F4F1F8': '#564D7C', '#FFFFFF': '#7C72A8',
    '#58AF80': '#1C4A3B', '#74C997': '#256148', '#A9E2BE': '#2F6B56', '#D4F2DE': '#3B5E55',
    '#D9799F': '#7A3558', '#F4A3C3': '#A24D78', '#FBD3E3': '#B7739A',
    '#3FA79E': '#174744', '#7FD6CE': '#2C6E6B', '#C4F0EB': '#3F8B87',
    '#8E7BD0': '#3E3378', '#B7A5F0': '#5B4BA0', '#E0D8FB': '#7E71C0',
    '#6FA5DE': '#274C80', '#9CC7F3': '#3F6BA3',
    '#F2C75C': '#F2C75C', '#FFE38A': '#FFE38A',
    '#F29A74': '#8E4635', '#FFB797': '#B0664F',
    '#EE4C93': '#FF5FA8', '#3FE0F0': '#4FF0FF',
    '#9C7C6B': '#4F3A31',
}


def is_light(r, g, b):
    return (r > 220 and g > 190 and b < 205) or (r > 220 and g < 110 and b > 120) or (g > 200 and b > 220 and r < 120)


def _hsl(r, g, b):
    r, g, b = r / 255, g / 255, b / 255
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2
    if mx == mn:
        return 0.0, 0.0, l
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
    if mx == r:
        h = (g - b) / d + (6 if g < b else 0)
    elif mx == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return h / 6, s, l


def _rgb(h, s, l):
    if not s:
        v = round(l * 255); return [v, v, v]
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    def f(t):
        t = (t + 1) % 1
        return p + (q - p) * 6 * t if t < 1 / 6 else (q if t < 0.5 else (p + (q - p) * (2 / 3 - t) * 6 if t < 2 / 3 else p))
    return [round(f(h + 1 / 3) * 255), round(f(h) * 255), round(f(h - 1 / 3) * 255)]


def night_of(rgb):
    """The tool's night color, without the warm-hue correction (close enough to judge what keeps shining)."""
    key = '#%02X%02X%02X' % tuple(rgb)
    if key in NIGHT:
        return tuple(int(NIGHT[key][i:i + 2], 16) for i in (1, 3, 5))
    if is_light(*rgb):
        return tuple(rgb)
    h, s, l = _hsl(*rgb)
    dh = 0.694 - h
    if dh > 0.5: dh -= 1
    if dh < -0.5: dh += 1
    return tuple(_rgb((h + dh * 0.25 + 1) % 1, min(1, s * 0.55 + 0.05), 0.05 + l * 0.36))
