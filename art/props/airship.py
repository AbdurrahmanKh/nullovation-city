"""Claude's airship (Claude Usage, Round 1, A1: "Build it"): the ship that crosses the city with a lit board saying what
Claude has used, drawn in code at the buildings' pixel size, shown at half size as they are.

    python art/props/airship.py              render into art/out/airship/, with a sheet to look at
    python art/props/airship.py --install    and write src/air/airship.png and airship.json, which build.py embeds

A surface of revolution along the city's a axis, lit from the top left, with hard steps between its shades: a coral
hull with cream bands and seams, lavender fins, a cream cabin with lit windows, and a flat dark board on the side you
see, whose lamps the tool draws (46-airship.js). Nine frames: 0 its nose down right, 8 its nose up left, and seven
between them for its turn at the city's edge, nose toward you, its board out. Frames 0 and 8 are the two approved in the
round's mock, pixel for pixel; the seven are the same ship turned, each pixel the nearest surface along the view."""
import json, math, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'art' / 'out' / 'airship'
S2 = math.sqrt(2)
RIGHT = np.array([1 / S2, -1 / S2, 0]); C30, S30 = math.cos(math.pi / 6), 0.5
UP = np.array([-S30 / S2, -S30 / S2, C30]); EYE = np.array([C30 / S2, C30 / S2, S30])
SUN = np.array([-0.32, 0.58, 0.75]); SUN = SUN / np.linalg.norm(SUN)
hexs = lambda *h: [tuple(int(x[i:i + 2], 16) for i in (1, 3, 5)) for x in h]
CREAM = hexs('#FFFFFF', '#F4F1F8', '#E0D8FB', '#CBC2DB', '#A99CC4', '#8A7DAA')
CORAL = hexs('#FFD0BC', '#FFB797', '#F29A74', '#DB7F63', '#B4624F', '#8E4A45')
LAV = hexs('#E0D8FB', '#CFC4F6', '#B7A5F0', '#9D8BDD', '#7F6DBE', '#655598')
STEEL = hexs('#B6ABCA', '#908BA5', '#7A7394', '#5F5876', '#494263', '#3B3456')
INK = (43, 37, 66); GLASS = hexs('#C4F0EB', '#7FD6CE', '#3FA79E'); LIT = hexs('#FFE38A')[0]
W, H, CX, CY = 190, 170, 95, 84
AN, AT, R = 66.0, 88.0, 27.0
BW, BH = 62, 25                                # the board, in building pixels

def render(nose):
    """nose +1: toward +a (down right on screen); -1: toward -a (up left)."""
    img = np.zeros((H, W, 4), np.uint8)
    P = lambda v: (CX + float(np.dot(v, RIGHT)), CY - float(np.dot(v, UP)))
    def put(x, y, c): img[y, x] = (*c, 255)
    def poly(pts3, col, shade=None):
        pts = [P(np.array(p, float)) for p in pts3]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for y in range(max(0, int(min(ys)) - 1), min(H, int(max(ys)) + 2)):
            for x in range(max(0, int(min(xs)) - 1), min(W, int(max(xs)) + 2)):
                a, b, ins = x + 0.5, y + 0.5, False
                for i in range(len(pts)):
                    (xa, ya), (xb, yb) = pts[i], pts[i - 1]
                    if (ya > b) != (yb > b) and a < (xb - xa) * (b - ya) / (yb - ya) + xa: ins = not ins
                if ins: put(x, y, col(a, b) if callable(col) else col)
    n = nose
    tail = lambda t: -n * AT * t                          # t 0..1 along the tail
    rad = lambda X: R * math.sqrt(max(0, 1 - (X / (AN if X * n > 0 else AT)) ** 2)) * (1 if X * n > 0 else 1 - 0.10 * (abs(X) / AT))
    # the far side fin and the bottom fin, behind the hull
    fin = lambda f: [f(tail(0.62), rad(tail(0.62)) * 0.7), f(tail(0.80), R * 1.12), f(tail(1.02), R * 1.12), f(tail(1.0), 2)]
    poly(fin(lambda X, r: (X, -r, 0)), LAV[3])
    poly(fin(lambda X, r: (X, 0, -r)), LAV[4])
    # the cabin under it: its lit side, its end and windows
    zc0, zc1, yc, x0, x1 = -R - 13, -R + 4, 7, -18, 20
    poly([(x0, yc, zc0), (x1, yc, zc0), (x1, yc, zc1), (x0, yc, zc1)], CREAM[2])
    poly([(x1, -yc, zc0), (x1, yc, zc0), (x1, yc, zc1), (x1, -yc, zc1)], CREAM[4])
    poly([(x0, yc, zc0), (x1, yc, zc0), (x1, yc, zc0 + 3), (x0, yc, zc0 + 3)], CREAM[4])
    for k in range(4):
        a = x0 + 4 + k * 9
        poly([(a, yc, zc0 + 6), (a + 6, yc, zc0 + 6), (a + 6, yc, zc0 + 12), (a, yc, zc0 + 12)], LIT)
    poly([(x1, -4, zc0 + 6), (x1, 4, zc0 + 6), (x1, 4, zc0 + 12), (x1, -4, zc0 + 12)], GLASS[1])
    # the hull
    hull = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            p0 = RIGHT * (x + 0.5 - CX) + UP * (CY - y - 0.5)
            best = None
            for half in (1, -1):                            # the nose half, then the tail half
                A = AN if half == 1 else AT
                Q = np.array([1 / A ** 2, 1 / R ** 2, 1 / R ** 2])
                a, b, c = (EYE * EYE * Q).sum(), 2 * (p0 * EYE * Q).sum(), (p0 * p0 * Q).sum() - 1
                d = b * b - 4 * a * c
                if d < 0: continue
                t = (-b + math.sqrt(d)) / (2 * a); q = p0 + EYE * t
                if q[0] * n * half >= -0.01 and (best is None or t > best[0]):
                    nn = q * Q; best = (t, q, nn / np.linalg.norm(nn), A)
            if not best: continue
            hull[y, x] = True
            _, q, nn, A = best
            lum = float(np.dot(nn, SUN)); v = 0.66 - 0.60 * lum
            u = q[0] * n / A                                 # 1 at the nose
            tab = CORAL
            if u > 0.86: tab = CREAM                         # the nose cap
            elif 0.70 < u < 0.76: tab = CREAM
            elif q[0] * n < 0 and -0.62 < u < -0.52: tab = CREAM   # a band before the tail
            elif u < -0.94: tab = CREAM
            i = min(5, max(0, int(v * 6)))
            th = math.degrees(math.atan2(q[2], q[1]))        # round the hull: 0 facing +b, 90 on top
            seam = any(abs(th - s) * math.pi / 180 * rad(q[0]) < 0.6 for s in (-62, 62, 100)) and abs(u) < 0.93
            if seam: i = min(5, i + 1)
            put(x, y, tab[i])
    # the near side fin and the top fin, on the hull
    def shade_fin(c0, c1, slope=0.5):
        return lambda a, b: c0
    poly([(tail(0.60), 0, rad(tail(0.60)) * 0.96), (tail(0.80), 0, R * 1.28), (tail(1.04), 0, R * 1.28), (tail(0.99), 0, 3)], LAV[1])
    poly([(tail(0.97), 0, R * 1.28), (tail(1.04), 0, R * 1.28), (tail(0.99), 0, 3), (tail(0.95), 0, 6)], LAV[3])
    poly([(tail(0.62), rad(tail(0.62)) * 0.96, 0), (tail(0.80), R * 1.2, 0), (tail(1.03), R * 1.2, 0), (tail(0.99), 3, 0)], LAV[0])
    poly([(tail(0.62), rad(tail(0.62)) * 0.96, 0), (tail(0.80), R * 1.2, 0), (tail(0.80), R * 1.2, -2), (tail(0.62), rad(tail(0.62)) * 0.96, -2)], LAV[3])
    poly([(tail(0.80), R * 1.2, 0), (tail(1.03), R * 1.2, 0), (tail(1.03), R * 1.2, -2), (tail(0.80), R * 1.2, -2)], LAV[3])
    # the board: a flat panel on the near side, its columns stepping a pixel every two, as the signs do
    bw, bh = BW, BH
    cx, cy = P(np.array([-n * 6.0, R * 0.80, 5.0]))
    x0b = int(round(cx - bw / 2)); y0b = int(round(cy - bh / 2 - bw / 4))
    for i in range(-1, bw + 1):
        o = i // 2 if i >= 0 else 0
        for j in range(-1, bh + 1):
            x, y = x0b + i, y0b + o + j
            edge = i in (-1, bw) or j in (-1, bh)
            if (i in (-1, bw)) and (j in (-1, bh)): continue
            put(x, y, LAV[4] if edge and j != -1 else LAV[1] if edge else INK)
        put(x0b + i, y0b + o + bh + 1, STEEL[4])
    return outline(img), (x0b, y0b)

def outline(img):
    """A pixel round it, in the color it touches, most of the way to ink."""
    m = img[..., 3] > 0; out = img.copy()
    for y in range(H):
        for x in range(W):
            if m[y, x]: continue
            near = [img[y + dy, x + dx, :3].astype(float) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if 0 <= x + dx < W and 0 <= y + dy < H and m[y + dy, x + dx]]
            if near:
                c = np.mean(near, axis=0); out[y, x] = (*[int(c[k] + (INK[k] - c[k]) * 0.78) for k in range(3)], 255)
    return out

def turned(deg):
    """The ship with its nose turned `deg` from down right (0) toward you and on to up left (180): what is seen along
    each pixel's line of sight, the nearest surface winning."""
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    into = lambda v: np.array([v[0] * c + v[1] * s, -v[0] * s + v[1] * c, v[2]])     # the view in the ship's own axes
    right, up, eye, sun = into(RIGHT), into(UP), into(EYE), into(SUN)
    img, deep = np.zeros((H, W, 4), np.uint8), np.full((H, W), -1e9)
    P = lambda v: (CX + float(np.dot(v, right)), CY - float(np.dot(v, up)))
    rad = lambda X: R * math.sqrt(max(0, 1 - (X / (AN if X > 0 else AT)) ** 2)) * (1 if X > 0 else 1 - 0.10 * (abs(X) / AT))
    def put(x, y, z, col):
        if z > deep[y, x]: deep[y, x] = z; img[y, x] = (*col, 255)
    def poly(pts3, col, lift=0.0):
        pts3 = [np.array(p, float) for p in pts3]
        n = np.cross(pts3[1] - pts3[0], pts3[2] - pts3[0]); n = n / (np.linalg.norm(n) or 1)
        ne = float(np.dot(n, eye))
        if abs(ne) < 1e-3: return
        if ne < 0: n, ne = -n, -ne
        shade = float(np.dot(n, sun)); pts = [P(p) for p in pts3]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for y in range(max(0, int(min(ys)) - 1), min(H, int(max(ys)) + 2)):
            for x in range(max(0, int(min(xs)) - 1), min(W, int(max(xs)) + 2)):
                a, b, ins = x + 0.5, y + 0.5, False
                for i in range(len(pts)):
                    (xa, ya), (xb, yb) = pts[i], pts[i - 1]
                    if (ya > b) != (yb > b) and a < (xb - xa) * (b - ya) / (yb - ya) + xa: ins = not ins
                if not ins: continue
                p0 = right * (a - CX) + up * (CY - b)
                z = float(np.dot(n, pts3[0] - p0)) / ne + lift
                put(x, y, z, col(shade) if callable(col) else col)
    lav = lambda v: LAV[0 if v > 0.62 else 1 if v > 0.3 else 2 if v > 0 else 3 if v > -0.35 else 4]
    cream = lambda v: CREAM[1 if v > 0.62 else 2 if v > 0.2 else 3 if v > -0.2 else 4]
    # the hull
    for y in range(H):
        for x in range(W):
            p0 = right * (x + 0.5 - CX) + up * (CY - y - 0.5); best = None
            for half in (1, -1):
                A = AN if half == 1 else AT
                Q = np.array([1 / A ** 2, 1 / R ** 2, 1 / R ** 2])
                a, b, cc = (eye * eye * Q).sum(), 2 * (p0 * eye * Q).sum(), (p0 * p0 * Q).sum() - 1
                d = b * b - 4 * a * cc
                if d < 0: continue
                k = (-b + math.sqrt(d)) / (2 * a); q = p0 + eye * k
                if q[0] * half >= -0.01 and (best is None or k > best[0]):
                    nn = q * Q; best = (k, q, nn / np.linalg.norm(nn), A)
            if not best: continue
            k, q, nn, A = best
            v, u = 0.66 - 0.60 * float(np.dot(nn, sun)), q[0] / A
            tab = CREAM if u > 0.86 or 0.70 < u < 0.76 or (q[0] < 0 and -0.62 < u < -0.52) or u < -0.94 else CORAL
            i = min(5, max(0, int(v * 6)))
            th = math.degrees(math.atan2(q[2], abs(q[1])))
            if any(abs(th - e) * math.pi / 180 * rad(q[0]) < 0.6 for e in (-62, 62)) and abs(u) < 0.93: i = min(5, i + 1)
            put(x, y, k, tab[i])
    # its four fins, the cabin with its windows, and the board on each side, its lamps out while it turns
    tl = lambda k: -AT * k
    fin = lambda f: [f(tl(0.61), rad(tl(0.61)) * 0.9), f(tl(0.80), R * 1.22), f(tl(1.03), R * 1.22), f(tl(0.99), 3)]
    for f in (lambda X, r: (X, r, 0), lambda X, r: (X, -r, 0), lambda X, r: (X, 0, r), lambda X, r: (X, 0, -r)): poly(fin(f), lav)
    zc0, zc1, yc, x0, x1 = -R - 13, -R + 4, 7, -18, 20
    for sy in (1, -1):
        y = yc * sy
        poly([(x0, y, zc0), (x1, y, zc0), (x1, y, zc1), (x0, y, zc1)], cream)
        poly([(x0, y, zc0), (x1, y, zc0), (x1, y, zc0 + 3), (x0, y, zc0 + 3)], CREAM[4], 0.2)
        for k in range(4):
            a = x0 + 4 + k * 9
            poly([(a, y, zc0 + 6), (a + 6, y, zc0 + 6), (a + 6, y, zc0 + 12), (a, y, zc0 + 12)], LIT, 0.4)
        yb, a0, a1, b0, b1 = R * 0.94 * sy, -50, 38, -10, 19
        if sy * eye[1] < 0.05: continue                          # the far side's is out of sight behind the hull
        poly([(a0 - 2, yb, b0 - 2), (a1 + 2, yb, b0 - 2), (a1 + 2, yb, b1 + 2), (a0 - 2, yb, b1 + 2)], lambda v: LAV[1 if v > 0 else 3], 7.0)
        poly([(a0, yb, b0), (a1, yb, b0), (a1, yb, b1), (a0, yb, b1)], INK, 7.4)
    for X, g in ((x1, GLASS[1]), (x0, STEEL[2])):
        poly([(X, -yc, zc0), (X, yc, zc0), (X, yc, zc1), (X, -yc, zc1)], cream)
        poly([(X, -4, zc0 + 6), (X, 4, zc0 + 6), (X, 4, zc0 + 12), (X, -4, zc0 + 12)], g, 0.4)
    return outline(img)

def main(install):
    OUT.mkdir(parents=True, exist_ok=True)
    e, board_e = render(1); w, board_w = render(-1)
    full = [e] + [turned(180 * k / 8) for k in range(1, 8)] + [w]
    ys, xs = np.nonzero(np.max([f[..., 3] for f in full], axis=0))
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1      # one cell for every frame
    cw, ch = x1 - x0, y1 - y0
    strip = Image.new('RGBA', (cw * len(full), ch))
    for k, f in enumerate(full): strip.paste(Image.fromarray(f[y0:y1, x0:x1]), (k * cw, 0))
    meta = {'w': cw, 'h': ch, 'cx': CX - x0, 'cy': CY - y0, 'frames': len(full), 'boards': {'0': [board_e[0] - x0, board_e[1] - y0], '8': [board_w[0] - x0, board_w[1] - y0]}, 'bw': BW, 'bh': BH}
    cols = len(set(p for p in strip.get_flattened_data() if p[3]))
    strip.save(OUT / 'airship.png', optimize=True)
    (OUT / 'airship.json').write_text(json.dumps(meta, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    print(meta, cols, 'colors', (OUT / 'airship.png').stat().st_size, 'bytes')
    sheet = Image.new('RGB', (cw * 3 * 3 + 40, ch * 3 * 3 + 40), (145, 139, 165))
    for k in range(len(full)):
        im = strip.crop((k * cw, 0, k * cw + cw, ch)).resize((cw * 3, ch * 3), 0); sheet.paste(im, (10 + (k % 3) * (cw * 3 + 10), 10 + (k // 3) * (ch * 3 + 10)), im)
    sheet.save(OUT / 'sheet.png')
    if install:
        dst = ROOT / 'src' / 'air'; dst.mkdir(exist_ok=True)
        for n in ('airship.png', 'airship.json'): (dst / n).write_bytes((OUT / n).read_bytes())
        print('installed into', dst)

if __name__ == '__main__': main('--install' in sys.argv)
