# Frozen copy of hires.py as used by round7.py.
"""Hi-res (64x64) pixel rendering, after studying Gen-5 / PMD sprites:

- smooth analytic silhouettes sampled per row (clean long curve steps)
- volume shading from a distance-field height map, 5 tones, Bayer-dithered transitions
- dark rim at the base, reflected (bounce) light on the shadow edge, specular crescent + glint
- outline: near-black tinted line on the shadow side, softer tone on the lit side
- big glossy eyes (gradient iris, two highlights), expressive mouths with inner colour
- soft blush with hatch marks, ground shadow
"""
import math
from PIL import Image
from pix import shift, hex2rgb, rgb2hex

W = H = 64
BAYER = [[0, 2], [3, 1]]


def mix(a, b, t):
    A, B = hex2rgb(a), hex2rgb(b)
    return rgb2hex(*(x + (y - x) * t for x, y in zip(A, B)))


def tones(base):
    """5-step ramp with hue shift + outline colours."""
    return {
        't0': shift(base, -26, +0.16, -0.30),   # deepest shadow
        't1': shift(base, -14, +0.09, -0.14),
        't2': base,
        't3': shift(base, +6, -0.10, +0.08),
        't4': shift(base, +10, -0.22, +0.16),   # highlight
        'line': shift(base, -36, +0.35, -0.66),
        'line_lit': shift(base, -20, +0.18, -0.36),
        'bounce': shift(base, -4, -0.02, -0.06),
    }


class Canvas:
    def __init__(self):
        self.px = {}

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H and c:
            self.px[(x, y)] = c

    def image(self):
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            if len(c) == 9:   # #rrggbbaa
                im.putpixel((x, y), hex2rgb(c[:7]) + (int(c[7:], 16),))
            else:
                im.putpixel((x, y), hex2rgb(c) + (255,))
        return im


# ---------------- silhouettes ----------------
def gumdrop(cx=32, bottom=56, rx=23, ry=17, tip_y=14, tip_pow=0.72, flat=2):
    """round bottom + tapering top. Returns set of pixels."""
    cy = bottom - ry + flat
    m = set()
    for y in range(tip_y, bottom + 1):
        if y >= cy:
            t = (y + 0.5 - cy) / ry
            hw = rx * math.sqrt(max(0.0, 1 - t * t))
        else:
            t = (y + 0.5 - tip_y) / (cy - tip_y)
            hw = rx * (t ** tip_pow)
            hw *= 1 - 0.06 * (1 - t)               # slight shoulder
        hw = round(hw * 2) / 2
        for x in range(W):
            if abs(x + 0.5 - cx) <= hw:
                m.add((x, y))
    return m


def distance_field(mask):
    """chamfer distance (in px) to the nearest outside pixel."""
    INF = 10 ** 9
    d = {p: INF for p in mask}
    for p in mask:
        if any((p[0] + dx, p[1] + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            d[p] = 1.0
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.41), (-1, 1, 1.41), (1, -1, 1.41), (-1, -1, 1.41)]
    for _ in range(2):
        for p in sorted(mask, key=lambda q: (q[1], q[0])):
            for dx, dy, w in nb[:4] + nb[4:]:
                q = (p[0] - dx, p[1] - dy)
                if q in d and d[q] + w < d[p]:
                    d[p] = d[q] + w
        for p in sorted(mask, key=lambda q: (-q[1], -q[0])):
            for dx, dy, w in nb:
                q = (p[0] + dx, p[1] + dy)
                if q in d and d[q] + w < d[p]:
                    d[p] = d[q] + w
    return d


def shade_body(cv, mask, T, glint=True, jelly=True, light_off=(0.32, 0.42), bands=(0.42, 0.80, 1.08)):
    """form shading: tone bands from a light centre offset to the top-left of the body,
    1px dithered seam between mid tones, core shadow along the shadow-side edge,
    bounce light inside the lower-right edge, specular crescent + glint."""
    d = distance_field(mask)
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.08
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    lcx, lcy = cx - rx * light_off[0], cy - ry * light_off[1]
    for (x, y) in mask:
        v = math.hypot((x + 0.5 - lcx) / rx, (y + 0.5 - lcy) / ry)
        names = ('t3', 't2', 't1', 't0')
        k = 0
        while k < len(bands) and v >= bands[k]:
            k += 1
        name = names[k]
        # core shadow: shadow-side edge pixels darken one step
        shadow_side = (x - cx) / rx + (y - cy) / ry > 0.25
        if d[(x, y)] <= 1.5 and shadow_side and name in ('t2', 't1'):
            name = 't1' if name == 't2' else 't0'
        cv.set(x, y, T[name])
    if jelly:
        for (x, y), dv in d.items():
            if 2.0 <= dv <= 3.0 and (x - cx) / rx + (y - cy) / ry > 0.9:
                cv.set(x, y, T['bounce'])
    if glint:
        # crescent along the upper-left inside the body
        for (x, y) in mask:
            v = math.hypot((x + 0.5 - (lcx - rx * 0.05)) / rx, (y + 0.5 - (lcy - ry * 0.05)) / ry)
            ang = math.atan2(y - lcy, x - lcx)
            if 0.50 <= v <= 0.62 and -2.9 <= ang <= -1.6 and d[(x, y)] > 2:
                cv.set(x, y, T['t4'])
        gx, gy = int(lcx - rx * 0.28), int(lcy - ry * 0.18)
        for p in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0)):
            cv.set(gx + p[0], gy + p[1], '#ffffff')
        cv.set(gx + 3, gy + 2, '#ffffff')
    return d


def outline(cv, mask, T):
    out = set()
    for (x, y) in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in mask:
                out.add(q)
    ys = [p[1] for p in mask]
    cy = (min(ys) + max(ys)) / 2
    for (x, y) in out:
        lit = (x < 32 and y < cy + 2)
        cv.set(x, y, T['line_lit'] if lit else T['line'])
    return out


def ground_shadow(cv, cx, y, rx):
    for x in range(int(cx - rx), int(cx + rx) + 1):
        for yy, k in ((y, 1.0), (y + 1, 0.7)):
            if abs(x + 0.5 - cx) <= rx * k:
                cv.set(x, yy, '#2b1f2e40')


# ---------------- face ----------------
EYE_DARK = '#24182b'
EYE_IRIS = '#5a3f78'
EYE_IRIS2 = '#7f63a8'
WHITE = '#ffffff'


def eye_open(cv, x, y):
    """6 wide x 8 tall glossy eye; x, y = top-left. dark top, lighter iris below, two shines."""
    shape = ['.EEEE.', 'EEEEEE', 'EEEEEE', 'EEEEEE', 'EEIIEE', 'EIIIIE', 'EIJJIE', '.EEEE.']
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            c = {'E': EYE_DARK, 'I': EYE_IRIS, 'J': EYE_IRIS2}.get(ch)
            cv.set(x + i, y + j, c)
    for p in ((1, 1), (2, 1), (1, 2), (2, 2), (3, 1)):
        cv.set(x + p[0], y + p[1], WHITE)
    cv.set(x + 4, y + 5, '#e6ddf7')


def eye_happy(cv, x, y):
    """closed ^ arc, 2px thick, 6 wide."""
    for p in ((0, 5), (1, 4), (2, 3), (3, 3), (4, 4), (5, 5), (1, 5), (2, 4), (3, 4), (4, 5)):
        cv.set(x + p[0], y + p[1], EYE_DARK)


def eye_closed(cv, x, y):
    """content u arc, 2px thick, 6 wide."""
    for p in ((0, 4), (1, 5), (2, 5), (3, 5), (4, 5), (5, 4), (1, 4), (4, 4)):
        cv.set(x + p[0], y + p[1], EYE_DARK)


def mouth(cv, cx, y, kind, T):
    inner, tongue = '#8c3a52', '#e98aa0'
    if kind == 'smile':        # small w-ish smile
        for p in ((-3, 0), (-2, 1), (-1, 1), (0, 0), (1, 1), (2, 1), (3, 0)):
            cv.set(cx + p[0], y + p[1], EYE_DARK)
    elif kind == 'open':       # open happy mouth with tongue
        rows = ['.LLLLL.', 'LIIIIIL', 'LIITTIL', '.LTTTL.', '..LLL..']
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                c = {'L': EYE_DARK, 'I': inner, 'T': tongue}.get(ch)
                cv.set(cx - 3 + i, y + j, c)
    elif kind == 'dot':
        cv.set(cx - 1, y, EYE_DARK); cv.set(cx, y, EYE_DARK)


def blush(cv, cx, y, T):
    pink, pink2 = '#f6a3b4', '#ee8299'
    for j, row in enumerate(['.ppppp.', 'ppppppp', '.ppppp.']):
        for i, ch in enumerate(row):
            if ch == 'p' and BAYER[(y + j) % 2][(cx + i) % 2] != 3:
                cv.set(cx - 3 + i, y + j, pink)
    for k in (-2, 0, 2):           # hatch marks
        cv.set(cx + k, y, pink2); cv.set(cx + k - 1, y + 1, pink2)


def sheet(images, scale=6, bgs=('#f4efe6', '#2a2633', 'busy'), pad=10):
    from pix import busy_bg
    n = len(images)
    Wd = pad + n * (W * scale + pad)
    Hd = pad + len(bgs) * (H * scale + pad)
    out = Image.new('RGBA', (Wd, Hd), (255, 255, 255, 255))
    for r, bg in enumerate(bgs):
        for i, im in enumerate(images):
            tile = busy_bg(W * scale, H * scale) if bg == 'busy' else Image.new(
                'RGBA', (W * scale, H * scale), hex2rgb(bg) + (255,))
            tile.alpha_composite(im.resize((W * scale, H * scale), Image.NEAREST))
            out.alpha_composite(tile, (pad + i * (W * scale + pad), pad + r * (H * scale + pad)))
    return out
