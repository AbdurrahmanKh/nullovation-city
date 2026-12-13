"""Slims the building and lot animations in src/buildings, keeping a result only if the tool's own decoder reproduces
every frame of the original exactly and it comes out smaller than the file already there. Run it after drawing a
building, before build.py. The originals stay in art/unslimmed, which git leaves out.

Three ways are tried, and the smallest exact result wins:
- gifsicle -O3, when gifsicle is on the PATH;
- a delta in Python: the first frame whole, then each frame with the pixels that did not change made see-through, so
  the decoder keeps the previous frame there, each cropped to its changed box. It needs no gifsicle, and is skipped
  for an animation where a pixel turns see-through;
- rectangles (0.3.29), written by its own GIF writer: each frame only the rectangle that changed, and a frame whose
  next has pixels turning see-through (smoke, steam, a part moving over open sky) clears its rectangle, stretched over
  them, once shown (disposal 2), the next drawing what it keeps there.
Needs node on the PATH for the decoder check.

  python art/slim_gifs.py                     every GIF in src/buildings
  python art/slim_gifs.py lot-playground.gif  only the files named"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, numpy as np
from PIL import Image, ImageSequence
NC = pathlib.Path(__file__).resolve().parents[1]        # the source folder, wherever it is unpacked
OUT, KEEP = str(NC / 'src' / 'buildings'), str(NC / 'art' / 'unslimmed')
TMP = pathlib.Path(tempfile.gettempdir())
DECODER = (NC / 'src' / 'js' / '35-gif.js').as_posix()
os.makedirs(KEEP, exist_ok=True)
vis = lambda a: np.where(a[..., 3:4] > 0, a, 0)


def frames_of(path):
    return np.stack([np.array(f.convert('RGBA')) for f in ImageSequence.Iterator(Image.open(path))])


def decodes_to(path, want):
    dec = str(TMP / '_slim_d.bin')
    js = f"""const fs = require('fs'); const {{ decodeGif }} = require({json.dumps(DECODER)});
const g = decodeGif(new Uint8Array(fs.readFileSync({json.dumps(str(path))})));
fs.writeFileSync({json.dumps(dec)}, Buffer.concat(g.frames.map(f => Buffer.from(f.rgba.buffer)))); console.log(g.frames.length);"""
    n = int(subprocess.run(['node', '-e', js], capture_output=True, text=True).stdout.strip() or 0)
    if n != len(want):
        return False
    got = np.frombuffer(open(dec, 'rb').read(), np.uint8).reshape(n, *want.shape[1:])
    return not np.any(vis(got) != vis(want))


def by_gifsicle(orig, dst):
    if not shutil.which('gifsicle'):
        return False
    subprocess.run(['gifsicle', '-O3', '--no-comments', '--no-names', orig, '-o', dst], check=True)
    return True


def by_delta(orig, dst, want):
    if np.any((want[1:, ..., 3] == 0) & (want[:-1, ..., 3] > 0)):
        return False                                     # a pixel turns see-through: a delta cannot clear it
    durs = [f.info.get('duration', 200) for f in ImageSequence.Iterator(Image.open(orig))]
    cols = sorted({tuple(p[:3]) for f in want for p in f[f[..., 3] > 0]})
    if len(cols) > 255:
        return False
    idx = {c: i + 1 for i, c in enumerate(cols)}        # 0 is see-through
    pal = [0, 0, 0] + [v for c in cols for v in c]; pal += [0] * (768 - len(pal))
    ims = []
    for k, f in enumerate(want):
        m = f[..., 3] > 0
        if k:
            m &= ~np.all(f == want[k - 1], axis=-1)     # unchanged: see-through, so the previous frame shows
        a = np.zeros(f.shape[:2], np.uint8)
        a[m] = [idx[tuple(c)] for c in f[m, :3]]
        p = Image.fromarray(a, 'P'); p.putpalette(pal); ims.append(p)
    ims[0].save(dst, save_all=True, append_images=ims[1:], duration=durs, loop=0, transparency=0, disposal=1, optimize=False)
    return True


def lzw(data, min_size=8):
    """GIF's LZW for a frame's indices, packed into sub-blocks."""
    clear, eoi = 1 << min_size, (1 << min_size) + 1
    out, acc, nbits = bytearray(), 0, 0
    def emit(code, size):
        nonlocal acc, nbits
        acc |= code << nbits; nbits += size
        while nbits >= 8:
            out.append(acc & 255); acc >>= 8; nbits -= 8
    table, nxt, size = {}, eoi + 1, min_size + 1
    emit(clear, size)
    prefix = None
    for b in data:
        if prefix is None:
            prefix = b; continue
        key = (prefix, b)
        if key in table:
            prefix = table[key]; continue
        emit(prefix, size)
        if nxt < 4096:
            table[key] = nxt; nxt += 1
            if nxt > (1 << size) and size < 12: size += 1
        else:                                            # the table is full: start afresh
            emit(clear, size); table, nxt, size = {}, eoi + 1, min_size + 1
        prefix = b
    if prefix is not None: emit(prefix, size)
    emit(eoi, size)
    if nbits: out.append(acc & 255)
    blocks = bytearray([min_size])
    for i in range(0, len(out), 255):
        chunk = out[i:i + 255]; blocks.append(len(chunk)); blocks += chunk
    return bytes(blocks + b'\x00')


def by_rects(orig, dst, want):
    """Each frame only where it changes, as a rectangle; a frame whose next has pixels turning see-through restores its
    rectangle, stretched over them, to see-through once shown (disposal 2), and the next draws what it keeps there.
    For animations where smoke or a moving part over open sky turns pixels see-through, which the delta cannot."""
    durs = [f.info.get('duration', 200) for f in ImageSequence.Iterator(Image.open(orig))]
    cols = sorted({tuple(p[:3]) for f in want for p in f[f[..., 3] > 0]})
    if len(cols) > 255:
        return False
    lut = {c: i + 1 for i, c in enumerate(cols)}         # 0 is see-through
    n, H, W = len(want), want.shape[1], want.shape[2]
    ix = np.zeros((n, H, W), np.uint8)
    for k, f in enumerate(want):
        m = f[..., 3] > 0
        ix[k][m] = [lut[tuple(c)] for c in f[m, :3]]
    def bbox(mask):
        ys, xs = np.nonzero(mask)
        return None if not len(ys) else (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    def union(a, b):
        return b if a is None else a if b is None else (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
    bits = max(2, (len(cols)).bit_length())              # the smallest table that holds them and see-through: shorter codes
    head = bytearray(b'GIF89a') + W.to_bytes(2, 'little') + H.to_bytes(2, 'little') + bytes([0xF0 | (bits - 1), 0, 0])
    pal = [(0, 0, 0)] + cols + [(0, 0, 0)] * ((1 << bits) - 1 - len(cols))
    head += bytes(v for c in pal for v in c)
    head += b'\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00'
    canvas = np.zeros((H, W), np.uint8)                 # the indices on show before each frame is drawn
    for k in range(n):
        cur, nxt = ix[k], ix[(k + 1) % n]
        if k == 0:
            r = (0, 0, W, H)
        else:
            r = bbox(cur != canvas) or (0, 0, 1, 1)
        clears = bbox((nxt == 0) & (cur != 0))           # the next frame needs these see-through
        if clears is not None:
            r = union(r, clears)
        x0, y0, x1, y1 = r
        piece = cur[y0:y1, x0:x1].copy()
        if k:
            piece[piece == canvas[y0:y1, x0:x1]] = 0     # what is on show already stays, see-through
        canvas[y0:y1, x0:x1] = np.where(piece > 0, piece, canvas[y0:y1, x0:x1])
        disposal = 2 if clears is not None else 1
        delay = max(0, round(durs[k] / 10))
        head += bytes([0x21, 0xF9, 4, (disposal << 2) | 1]) + delay.to_bytes(2, 'little') + b'\x00\x00'
        head += b'\x2C' + x0.to_bytes(2, 'little') + y0.to_bytes(2, 'little') + (x1 - x0).to_bytes(2, 'little') + (y1 - y0).to_bytes(2, 'little') + b'\x00'
        head += lzw(piece.tobytes(), bits)
        if disposal == 2:
            canvas[y0:y1, x0:x1] = 0
    head += b'\x3B'
    open(dst, 'wb').write(head)
    return True


names = sys.argv[1:] or sorted(f for f in os.listdir(OUT) if f.endswith('.gif'))
for nm in names:
    src = os.path.join(OUT, nm)
    if not os.path.exists(os.path.join(KEEP, nm)): shutil.copy(src, os.path.join(KEEP, nm))
    orig = os.path.join(KEEP, nm)
    want = frames_of(orig)
    best, best_size, how = None, os.path.getsize(src), None
    for label, make in (('gifsicle', lambda d: by_gifsicle(orig, d)), ('delta', lambda d: by_delta(orig, d, want)), ('rectangles', lambda d: by_rects(orig, d, want))):
        tmp = str(TMP / f'_slim_{label}.gif')
        if make(tmp) and os.path.getsize(tmp) < best_size and decodes_to(tmp, want):
            best, best_size, how = tmp, os.path.getsize(tmp), label
    if best:
        shutil.copy(best, src); print(f'{nm}: {os.path.getsize(orig) // 1024} KB -> {best_size // 1024} KB by {how}, exact')
    else:
        print(f'{nm}: left as it was ({os.path.getsize(src) // 1024} KB)')
