"""Pixel-art toolkit: grid sprites, shape ops, shading, faces, QA checks, preview sheets.

Sprites are dicts {(x, y): '#rrggbb'}; render with Pillow (NEAREST only).
"""
import colorsys
from PIL import Image, ImageDraw

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIRS8 = DIRS4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))


# ---------------- colour ----------------
def hex2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(r, g, b):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(round(v)))) for v in (r, g, b))


def shift(hexc, dh=0.0, ds=0.0, dv=0.0):
    """hue-shift in HSV (dh in degrees)."""
    r, g, b = (v / 255 for v in hex2rgb(hexc))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + dh / 360) % 1
    s = max(0, min(1, s + ds))
    v = max(0, min(1, v + dv))
    return rgb2hex(*(c * 255 for c in colorsys.hsv_to_rgb(h, s, v)))


def ramp(base, cool=-14, warm=8):
    """base -> dict(hi, base, sh, deep, line) with hue shifting:
    shadows drift toward blue/purple and gain saturation, highlights drift warm."""
    return {
        'hi': shift(base, warm, -0.10, +0.08),
        'base': base,
        'sh': shift(base, cool, +0.08, -0.13),
        'deep': shift(base, cool * 2, +0.14, -0.26),
        'line': shift(base, cool * 3, +0.25, -0.55),
    }


# ---------------- sprite ----------------
class Sprite:
    def __init__(self, w=32, h=32):
        self.w, self.h = w, h
        self.px = {}

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.px[(x, y)] = c

    def get(self, x, y):
        return self.px.get((x, y))

    def copy(self):
        s = Sprite(self.w, self.h)
        s.px = dict(self.px)
        return s

    def recolor(self, frm, to):
        for k, c in self.px.items():
            if c == frm:
                self.px[k] = to

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(self.h):
            for x in range(self.w):
                if inside(cx, cy, rx, ry, x, y):
                    self.set(x, y, c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def rows(self, ox, oy, rows, pal):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.':
                    self.set(ox + i, oy + j, pal[ch])

    def clean(self, passes=2):
        """remove 1px spurs (<=1 orthogonal neighbour)."""
        for _ in range(passes):
            rm = [p for p in self.px if sum((p[0] + dx, p[1] + dy) in self.px for dx, dy in DIRS4) <= 1]
            for p in rm:
                del self.px[p]

    def outline(self, c, lit_c=None, light=(-1, -1)):
        """outer outline. if lit_c given, edges facing the light use lit_c (selout)."""
        add = {}
        for y in range(-1, self.h + 1):
            for x in range(-1, self.w + 1):
                if (x, y) in self.px:
                    continue
                nbs = [(dx, dy) for dx, dy in DIRS4 if (x + dx, y + dy) in self.px]
                if not nbs:
                    continue
                col = c
                if lit_c:
                    # outline pixel lies on the lit side if the shape is opposite the light
                    if all((dx, dy) in ((-light[0], 0), (0, -light[1])) for dx, dy in nbs):
                        col = lit_c
                add[(x, y)] = col
        for (x, y), col in add.items():
            self.set(x, y, col)

    def image(self):
        im = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            im.putpixel((x, y), hex2rgb(c) + (255,))
        return im


def inside(cx, cy, rx, ry, x, y):
    dx = (x + 0.5 - cx) / rx
    dy = (y + 0.5 - cy) / ry
    return dx * dx + dy * dy <= 1.0


def merge(*layers):
    out = Sprite(layers[0].w, layers[0].h)
    for l in layers:
        out.px.update(l.px)
    return out


def body_shade(s, r, cx, cy, rx, ry, keep=()):
    """offset-ellipse shading on pixels == r['base'] (top-left light)."""
    for (x, y), c in list(s.px.items()):
        if c != r['base'] or (x, y) in keep:
            continue
        if not inside(cx - rx * 0.16, cy - ry * 0.2, rx * 0.98, ry * 0.96, x, y):
            s.px[(x, y)] = r['sh']
            if not inside(cx - rx * 0.06, cy - ry * 0.06, rx * 1.0, ry * 0.99, x + 1, y + 1):
                s.px[(x, y)] = r['deep']
        elif inside(cx - rx * 0.4, cy - ry * 0.48, rx * 0.3, ry * 0.22, x, y):
            s.px[(x, y)] = r['hi']


def ground_shadow(w, h, cx, y, rx, c='#000000'):
    g = Sprite(w, h)
    for x in range(int(cx - rx), int(cx + rx) + 1):
        if abs(x + 0.5 - cx) <= rx:
            g.set(x, y, c)
    return g


# ---------------- faces ----------------
EYE = '#2b1f2e'
SHINE = '#fffaf2'
CHEEK = '#f4a3a3'
EXPRESSIONS = ('normal', 'happy', 'sleepy', 'sad', 'surprised')


def face(s, kind, lx, rx, ey, mx, my, skin_sh, cheeks=True, cheek_y=None, cheek_c=CHEEK, eye_c=EYE):
    """eyes are 2px wide at lx and rx; mouth centred at mx (between two px), row my."""
    for ex in (lx, rx):
        if kind == 'normal':
            s.rect(ex, ey, ex + 1, ey + 2, eye_c)
            s.set(ex, ey, SHINE)
        elif kind == 'sad':
            s.rect(ex, ey + 1, ex + 1, ey + 2, eye_c)
            s.set(ex + 1 if ex == lx else ex, ey + 2, SHINE)
        elif kind == 'surprised':
            s.rect(ex, ey - 1, ex + 1, ey + 2, eye_c)
            s.set(ex, ey - 1, SHINE)
        elif kind == 'happy':
            s.set(ex, ey + 1, eye_c); s.set(ex + 1, ey + 1, eye_c)
            s.set(ex - 1 if ex == lx else ex + 2, ey + 2, eye_c)
            s.set(ex + 2 if ex == lx else ex - 1, ey + 2, eye_c)
        elif kind == 'sleepy':
            s.set(ex, ey + 1, skin_sh); s.set(ex + 1, ey + 1, skin_sh)
            s.set(ex, ey + 2, eye_c); s.set(ex + 1, ey + 2, eye_c)
    if kind == 'sad':
        s.set(lx, ey - 1, eye_c); s.set(lx + 1, ey - 2, eye_c)     # '/' over left eye
        s.set(rx, ey - 2, eye_c); s.set(rx + 1, ey - 1, eye_c)     # '\\' over right eye
        s.set(lx, ey + 3, '#8fc3f0')                               # tear
    # mouth
    if kind == 'normal':
        s.set(mx, my, eye_c); s.set(mx + 1, my, eye_c)
    elif kind == 'happy':
        s.rect(mx, my, mx + 1, my + 1, '#7a3b4a'); s.set(mx, my, eye_c); s.set(mx + 1, my, eye_c)
    elif kind == 'sleepy':
        s.set(mx, my, eye_c)
    elif kind == 'sad':
        s.set(mx, my, eye_c); s.set(mx + 1, my, eye_c); s.set(mx - 1, my + 1, eye_c); s.set(mx + 2, my + 1, eye_c)
    elif kind == 'surprised':
        s.set(mx, my, eye_c); s.set(mx + 1, my, eye_c); s.set(mx, my + 1, eye_c); s.set(mx + 1, my + 1, eye_c)
    if cheeks and kind != 'sad':
        cy = cheek_y if cheek_y is not None else my
        for x in (lx - 3, lx - 2, rx + 3, rx + 4):
            s.set(x, cy, cheek_c)


# ---------------- QA ----------------
def qa(s):
    """objective checks: colour count, orphan pixels, bbox, fill ratio."""
    cols = set(s.px.values())
    orphans = [p for p, c in s.px.items()
               if not any(s.px.get((p[0] + dx, p[1] + dy)) == c for dx, dy in DIRS8)]
    xs = [x for x, _ in s.px]; ys = [y for _, y in s.px]
    bw, bh = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    return {
        'colors': len(cols),
        'orphans': len(orphans),
        'bbox': (bw, bh),
        'fill': round(len(s.px) / (bw * bh), 2),
    }


def silhouette(s, c='#111111'):
    t = s.copy()
    for k in t.px:
        t.px[k] = c
    return t


# ---------------- sheets ----------------
BGS = ('#f4efe6', '#2a2633', '#6b8f71')


def busy_bg(w, h):
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    step = max(4, w // 8)
    for y in range(0, h, step):
        for x in range(0, w, step):
            c = (120, 150, 200, 255) if (x // step + y // step) % 2 else (230, 200, 120, 255)
            d.rectangle([x, y, x + step, y + step], fill=c)
    return im


def sheet(frames, scale=8, bgs=BGS, pad=8, busy=False):
    fw, fh = frames[0].size
    rows = list(bgs) + (['busy'] if busy else [])
    W = pad + len(frames) * (fw * scale + pad)
    H = pad + len(rows) * (fh * scale + pad)
    out = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    for r, bg in enumerate(rows):
        for i, f in enumerate(frames):
            x = pad + i * (fw * scale + pad)
            y = pad + r * (fh * scale + pad)
            if bg == 'busy':
                tile = busy_bg(fw * scale, fh * scale)
            else:
                tile = Image.new('RGBA', (fw * scale, fh * scale), hex2rgb(bg) + (255,))
            tile.alpha_composite(f.resize((fw * scale, fh * scale), Image.NEAREST))
            out.alpha_composite(tile, (x, y))
    return out
