"""Master-study helper: recover the native pixel grid of an upscaled, JPEG-compressed
pixel-art image so its exact pixel placement can be read and copied by hand.

usage: python study.py IMAGE OUT_PREFIX [crop x0,y0,x1,y1] [colors]
writes OUT_PREFIX_native.png (1 px per art pixel), OUT_PREFIX_x8.png, OUT_PREFIX.txt (char grid + palette)

Study copies stay local (refs/); never commit other artists' work.
"""
import sys
from collections import Counter
from PIL import Image


def estimate_cell(im):
    """smallest repeating step of colour edges along rows/cols (the art's pixel size)."""
    g = im.convert('L')
    w, h = g.size
    px = g.load()
    def runs(get, n, m):
        cnt = Counter()
        for k in range(0, m, max(1, m // 60)):
            prev, start = None, 0
            for i in range(n):
                v = get(i, k)
                if prev is not None and abs(v - prev) > 24:
                    L = i - start
                    if 2 <= L <= 40:
                        cnt[L] += 1
                    start = i
                prev = v
        return cnt
    c = runs(lambda i, k: px[i, k], w, h) + runs(lambda i, k: px[k, i], h, w)
    # the cell size is the GCD-like base: pick the most common small run that divides others
    best, score = 1, -1
    for s in range(2, 25):
        sc = sum(v for L, v in c.items() if abs(L / s - round(L / s)) < 0.15 and round(L / s) >= 1)
        sc -= 0.15 * sum(v for L, v in c.items() if L < s * 0.8)
        if sc > score:
            best, score = s, sc
    # prefer the largest step that still explains the runs well
    for s in range(best * 2, 25):
        sc = sum(v for L, v in c.items() if abs(L / s - round(L / s)) < 0.15 and round(L / s) >= 1)
        if sc >= score * 0.92:
            best = s
    return best


def phase(im, cell):
    """offset of the grid: where colour edges line up."""
    g = im.convert('L'); w, h = g.size; px = g.load()
    def edge_hist(get, n, m):
        hist = [0] * cell
        for k in range(0, m, max(1, m // 80)):
            for i in range(1, n):
                if abs(get(i, k) - get(i - 1, k)) > 24:
                    hist[i % cell] += 1
        return max(range(cell), key=lambda r: hist[r])
    return edge_hist(lambda i, k: px[i, k], w, h), edge_hist(lambda i, k: px[k, i], h, w)


def recover(im, cell, ox, oy, colors=24):
    w, h = im.size
    cols, rows = (w - ox) // cell, (h - oy) // cell
    rgb = im.convert('RGB')
    out = Image.new('RGB', (cols, rows))
    for j in range(rows):
        for i in range(cols):
            x0, y0 = ox + i * cell, oy + j * cell
            # central samples only (avoid JPEG ringing at cell borders)
            samples = [rgb.getpixel((x0 + a, y0 + b)) for a in range(cell // 4, cell - cell // 4)
                       for b in range(cell // 4, cell - cell // 4)] or [rgb.getpixel((x0 + cell // 2, y0 + cell // 2))]
            out.putpixel((i, j), tuple(sorted(samples)[len(samples) // 2]))
    return out.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')


def to_text(img):
    pal = {}
    chars = '.abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    lines = []
    bg = Counter(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()).most_common(1)[0][0]
    for j in range(img.height):
        row = ''
        for i in range(img.width):
            c = img.getpixel((i, j))
            if c == bg:
                row += '.'
                continue
            if c not in pal:
                pal[c] = chars[len(pal) + 1]
            row += pal[c]
        lines.append(row)
    legend = ['%s #%02x%02x%02x' % (v, *k) for k, v in pal.items()]
    return '\n'.join(lines), legend


if __name__ == '__main__':
    src, prefix = sys.argv[1], sys.argv[2]
    im = Image.open(src)
    if len(sys.argv) > 3 and sys.argv[3] != '-':
        x0, y0, x1, y1 = map(int, sys.argv[3].split(','))
        im = im.crop((x0, y0, x1, y1))
    colors = int(sys.argv[4]) if len(sys.argv) > 4 else 24
    cell = estimate_cell(im)
    ox, oy = phase(im, cell)
    nat = recover(im, cell, ox, oy, colors)
    nat.save(prefix + '_native.png')
    nat.resize((nat.width * 8, nat.height * 8), Image.NEAREST).save(prefix + '_x8.png')
    txt, legend = to_text(nat)
    open(prefix + '.txt', 'w').write(f'cell={cell} offset=({ox},{oy}) size={nat.size}\n' + '\n'.join(legend) + '\n\n' + txt)
    print(f'cell={cell} offset=({ox},{oy}) native={nat.size} colours={len(legend)}')
