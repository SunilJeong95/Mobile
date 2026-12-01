"""Size-agnostic part composer for 32px (baby) and 64px (adult) characters.

A character = ordered parts, each a pixel mask with its own tone ramp and shading.
Parts are shaded separately (each has its own volume), the union gets one outline.
Detail scales with size: 32px uses 3 tones and 1px shines, 64px uses 5 tones,
core shadow, bounce light and a specular crescent.
"""
import math
from PIL import Image
from pix import shift, hex2rgb, rgb2hex, busy_bg
from hires_r7 import distance_field

EYE_DARK = '#24182b'
EYE_IRIS = '#5a3f78'
EYE_IRIS2 = '#8a6fb5'
WHITE = '#ffffff'
TEAR = '#8fc3f0'
TEAR_SH = '#5d93d6'


def tones(base, sat=1.0):
    return {
        't0': shift(base, -26, +0.16 * sat, -0.30),
        't1': shift(base, -14, +0.09 * sat, -0.14),
        't2': base,
        't3': shift(base, +6, -0.10, +0.08),
        't4': shift(base, +10, -0.22, +0.16),
        'line': shift(base, -36, +0.35 * sat, -0.64),
        'line_lit': shift(base, -22, +0.18 * sat, -0.40),
        'bounce': shift(base, -4, -0.02, -0.06),
    }


class Canvas:
    def __init__(self, size):
        self.size = size
        self.px = {}

    def set(self, x, y, c):
        if 0 <= x < self.size and 0 <= y < self.size and c:
            self.px[(x, y)] = c

    def image(self):
        im = Image.new('RGBA', (self.size, self.size), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            a = int(c[7:], 16) if len(c) == 9 else 255
            im.putpixel((x, y), hex2rgb(c[:7]) + (a,))
        return im


# ---------------- masks ----------------
def ellipse(cx, cy, rx, ry):
    m = set()
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                m.add((x, y))
    return m


def rows(rows_, ox, oy, ch='#'):
    return {(ox + i, oy + j) for j, r in enumerate(rows_) for i, c in enumerate(r) if c == ch}


def union(*ms):
    out = set()
    for m in ms:
        out |= m
    return out


# ---------------- shading ----------------
def shade(cv, mask, T, size=64, glint=True, bounce=True, light_off=(0.32, 0.42), clip=None,
          box=None):
    """form shading of one part. box=(x0,y0,x1,y1) overrides the volume used for the bands."""
    if not mask:
        return
    d = distance_field(mask)
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    x0, y0, x1, y1 = box or (min(xs), min(ys), max(xs), max(ys))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * 0.08
    rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
    lcx, lcy = cx - rx * light_off[0], cy - ry * light_off[1]
    small = size <= 32
    names = ('t3', 't2', 't1') if small else ('t3', 't2', 't1', 't0')
    bands = (0.62, 1.02) if small else (0.42, 0.80, 1.08)
    for (x, y) in mask:
        v = math.hypot((x + 0.5 - lcx) / rx, (y + 0.5 - lcy) / ry)
        k = 0
        while k < len(bands) and v >= bands[k]:
            k += 1
        name = names[k]
        if not small:
            shadow_side = (x - cx) / rx + (y - cy) / ry > 0.25
            if d[(x, y)] <= 1.5 and shadow_side and name in ('t2', 't1'):
                name = 't1' if name == 't2' else 't0'
        cv.set(x, y, T[name])
    if bounce and not small:
        for (x, y), dv in d.items():
            if 2.0 <= dv <= 3.0 and (x - cx) / rx + (y - cy) / ry > 0.9:
                cv.set(x, y, T['bounce'])
    if glint:
        if small:
            gx, gy = int(lcx - rx * 0.25), int(lcy - ry * 0.15)
            if (gx, gy) in mask:
                cv.set(gx, gy, T['t4'])
        else:
            for (x, y) in mask:
                v = math.hypot((x + 0.5 - (lcx - rx * 0.05)) / rx, (y + 0.5 - (lcy - ry * 0.05)) / ry)
                ang = math.atan2(y - lcy, x - lcx)
                if 0.50 <= v <= 0.62 and -2.9 <= ang <= -1.6 and d[(x, y)] > 2:
                    cv.set(x, y, T['t4'])
            gx, gy = int(lcx - rx * 0.28), int(lcy - ry * 0.18)
            for p in ((0, 0), (1, 0), (0, 1), (1, 1)):
                if (gx + p[0], gy + p[1]) in mask:
                    cv.set(gx + p[0], gy + p[1], WHITE)


def outline(cv, mask, T, inner=None):
    """outer outline of the union; lit (top-left) side softer. inner: list of (maskA, maskB, colour)
    draws a 1px separation line where part A meets part B (A's pixels touching B)."""
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    out = set()
    for (x, y) in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in mask:
                out.add(q)
    for (x, y) in out:
        lit = (x < cx and y < cy + 1)
        cv.set(x, y, T['line_lit'] if lit else T['line'])
    for a, b, col in inner or []:
        for (x, y) in a:
            if any((x + dx, y + dy) in b for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                cv.set(x, y, col)


def ground_shadow(cv, cx, y, rx):
    for x in range(int(cx - rx), int(cx + rx) + 1):
        for yy, k in ((y, 1.0), (y + 1, 0.7)):
            if abs(x + 0.5 - cx) <= rx * k:
                cv.set(x, yy, '#2b1f2e40')


# ---------------- faces (two sizes) ----------------
def eye(cv, x, y, size=64, kind='open', iris=EYE_IRIS, iris2=EYE_IRIS2):
    if size <= 32:
        if kind == 'open':
            for p in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)):
                cv.set(x + p[0], y + p[1], EYE_DARK)
            cv.set(x, y, WHITE); cv.set(x + 1, y + 2, iris)
        elif kind == 'happy':
            cv.set(x - 1, y + 2, EYE_DARK); cv.set(x, y + 1, EYE_DARK); cv.set(x + 1, y + 1, EYE_DARK)
            cv.set(x + 2, y + 2, EYE_DARK)
        elif kind == 'closed':
            cv.set(x - 1, y + 1, EYE_DARK); cv.set(x, y + 2, EYE_DARK); cv.set(x + 1, y + 2, EYE_DARK)
            cv.set(x + 2, y + 1, EYE_DARK)
        return
    if kind == 'open':
        shape = ['.EEEE.', 'EEEEEE', 'EEEEEE', 'EEEEEE', 'EEIIEE', 'EIIIIE', 'EIJJIE', '.EEEE.']
        for j, r in enumerate(shape):
            for i, ch in enumerate(r):
                cv.set(x + i, y + j, {'E': EYE_DARK, 'I': iris, 'J': iris2}.get(ch))
        for p in ((1, 1), (2, 1), (1, 2), (2, 2), (3, 1)):
            cv.set(x + p[0], y + p[1], WHITE)
        cv.set(x + 4, y + 5, '#e6ddf7')
    elif kind == 'happy':
        for p in ((0, 5), (1, 4), (2, 3), (3, 3), (4, 4), (5, 5), (1, 5), (2, 4), (3, 4), (4, 5)):
            cv.set(x + p[0], y + p[1], EYE_DARK)
    elif kind == 'closed':
        for p in ((0, 4), (1, 5), (2, 5), (3, 5), (4, 5), (5, 4), (1, 4), (4, 4)):
            cv.set(x + p[0], y + p[1], EYE_DARK)


def mouth(cv, cx, y, size=64, kind='smile'):
    inner, tongue = '#8c3a52', '#e98aa0'
    if size <= 32:
        if kind == 'open':
            cv.set(cx - 1, y, EYE_DARK); cv.set(cx, y, EYE_DARK)
            cv.set(cx - 1, y + 1, inner); cv.set(cx, y + 1, tongue)
        else:
            cv.set(cx - 1, y, EYE_DARK); cv.set(cx, y, EYE_DARK)
        return
    if kind == 'smile':
        for p in ((-3, 0), (-2, 1), (-1, 1), (0, 0), (1, 1), (2, 1), (3, 0)):
            cv.set(cx + p[0], y + p[1], EYE_DARK)
    elif kind == 'open':
        for j, r in enumerate(['.LLLLL.', 'LIIIIIL', 'LIITTIL', '.LTTTL.', '..LLL..']):
            for i, ch in enumerate(r):
                cv.set(cx - 3 + i, y + j, {'L': EYE_DARK, 'I': inner, 'T': tongue}.get(ch))
    elif kind == 'cat':
        for p in ((-2, 0), (-1, 1), (0, 0), (1, 1), (2, 0)):
            cv.set(cx + p[0], y + p[1], EYE_DARK)


def blush(cv, cx, y, size=64):
    pink, pink2 = '#f6a3b4', '#ee8299'
    if size <= 32:
        cv.set(cx, y, pink); cv.set(cx + 1, y, pink)
        return
    for j, r in enumerate(['.ppppp.', 'ppppppp', '.ppppp.']):
        for i, ch in enumerate(r):
            if ch == 'p' and (i + j) % 4 != 3:
                cv.set(cx - 3 + i, y + j, pink)
    for k in (-2, 0, 2):
        cv.set(cx + k, y, pink2); cv.set(cx + k - 1, y + 1, pink2)


# ---------------- sheets ----------------
def sheet(images, scale=5, bgs=('#f4efe6', '#2a2633', 'busy'), pad=10, tile=None):
    tile = tile or max(im.width for im in images)
    T = tile * scale
    out = Image.new('RGBA', (pad + len(images) * (T + pad), pad + len(bgs) * (T + pad)), (255, 255, 255, 255))
    for r, bg in enumerate(bgs):
        for i, im in enumerate(images):
            t = busy_bg(T, T) if bg == 'busy' else Image.new('RGBA', (T, T), hex2rgb(bg) + (255,))
            k = T // im.width        # integer scale so a 32px baby shows at the same pixel size... see grow()
            big = im.resize((im.width * k, im.height * k), Image.NEAREST)
            t.alpha_composite(big, ((T - big.width) // 2, (T - big.height) // 2))
            out.alpha_composite(t, (pad + i * (T + pad), pad + r * (T + pad)))
    return out


def lineup(pairs, baby_scale=6, adult_scale=4, bg='#f4efe6', pad=14):
    """growth view: the 32px baby with chunky pixels next to the 64px adult with finer, smaller
    pixels but a bigger body, i.e. how they would appear on screen."""
    bw, aw = 32 * baby_scale, 64 * adult_scale
    H = max(bw, aw)
    out = Image.new('RGBA', (pad + len(pairs) * (bw + aw + 2 * pad), H + 2 * pad), hex2rgb(bg) + (255,))
    for i, (baby, adult) in enumerate(pairs):
        x = pad + i * (bw + aw + 2 * pad)
        b = baby.resize((bw, bw), Image.NEAREST)
        out.alpha_composite(b, (x, pad + H - bw))
        a = adult.resize((aw, aw), Image.NEAREST)
        out.alpha_composite(a, (x + bw, pad + H - aw))
    return out


def ellipse_rot(cx, cy, rx, ry, deg):
    """rotated ellipse (head tilt, leaning bell)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    r = int(max(rx, ry)) + 2
    m = set()
    for y in range(int(cy) - r, int(cy) + r + 1):
        for x in range(int(cx) - r, int(cx) + r + 1):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                m.add((x, y))
    return m


def paint(cv, rows_, ox, oy, pal, mask=None):
    """hand-placed pixels (irregular highlights, textures). pal maps chars to colours."""
    for j, r in enumerate(rows_):
        for i, ch in enumerate(r):
            if ch in pal and (mask is None or (ox + i, oy + j) in mask):
                cv.set(ox + i, oy + j, pal[ch])


def rotate_mask(mask, cx, cy, deg):
    """rotate a mask about (cx, cy) by inverse nearest sampling (keeps edges clean)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    r = int(max(max(xs) - min(xs), max(ys) - min(ys))) + 4
    out = set()
    for y in range(int(cy) - r, int(cy) + r + 1):
        for x in range(int(cx) - r, int(cx) + r + 1):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            sx, sy = dx * ca + dy * sa + cx, -dx * sa + dy * ca + cy
            if (int(math.floor(sx)), int(math.floor(sy))) in mask:
                out.add((x, y))
    return out


def rot_pt(x, y, cx, cy, deg):
    a = math.radians(deg)
    dx, dy = x - cx, y - cy
    return (round(cx + dx * math.cos(a) - dy * math.sin(a)), round(cy + dx * math.sin(a) + dy * math.cos(a)))
