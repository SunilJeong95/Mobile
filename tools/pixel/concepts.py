import sys
from pix import Sprite, sheet  # noqa: round-1 concepts (kept for history)

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
OL = '#3a2b3c'      # outline: dark plum, not black
EYE = '#2b1f2e'
WHITE = '#fffaf2'
CHEEK = '#f2a3a0'


def inside(cx, cy, rx, ry, x, y):
    dx = (x + 0.5 - cx) / rx
    dy = (y + 0.5 - cy) / ry
    return dx * dx + dy * dy <= 1.0


def clean(s):
    """drop 1px protrusions (pixels with <=1 orthogonal neighbour)."""
    for _ in range(2):
        rm = [p for p in s.px if sum((p[0] + dx, p[1] + dy) in s.px
                                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) <= 1]
        for p in rm:
            del s.px[p]


def shade(s, cx, cy, rx, ry, base, sh, hi, deep=None):
    """offset-ellipse shading: lit core shifted to top-left, curved terminator."""
    for (x, y), c in list(s.px.items()):
        if c != base:
            continue
        if not inside(cx - rx * 0.18, cy - ry * 0.2, rx * 0.98, ry * 0.95, x, y):
            s.px[(x, y)] = sh
            if deep and not inside(cx - rx * 0.05, cy - ry * 0.05, rx * 1.02, ry * 1.0, x, y + 1):
                s.px[(x, y)] = deep
        elif inside(cx - rx * 0.42, cy - ry * 0.5, rx * 0.28, ry * 0.2, x, y):
            s.px[(x, y)] = hi


def merge(under, over):
    out = under.copy()
    out.px.update(over.px)
    return out


def open_eyes(s, lx, rx_, y, h=3):
    for ex in (lx, rx_):
        for dx in (0, 1):
            for dy in range(h):
                s.set(ex + dx, y + dy, EYE)
        s.set(ex, y, WHITE)


# ---------- A: 몽 (sleepy fluff with sprout) ----------
def concept_a():
    s = Sprite()
    base, sh, hi, deep = '#f3e2c0', '#dcbf98', '#fff8e8', '#c29f7c'
    s.ellipse(16, 20.5, 10.5, 8.8, base)
    for x in range(32):
        s.px.pop((x, 29), None)
    clean(s)
    shade(s, 16, 20.5, 10.5, 8.8, base, sh, hi, deep)
    for x in (10, 11, 20, 21):
        s.set(x, 29, deep)
    g, gd = '#8cc970', '#4f8a4c'
    for y in (9, 10, 11):
        s.set(16, y, gd)
    s.rows(12, 6, [
        '.gg.....',
        'gggg.gg.',
        '.gggdggg',
        '...dddd.',
    ], {'g': g, 'd': gd})
    s.outline(OL)
    for ex in (11, 19):                 # sleepy half-lidded eyes
        s.set(ex, 20, deep); s.set(ex + 1, 20, deep)
        s.set(ex, 21, EYE); s.set(ex + 1, 21, EYE)
        s.set(ex, 22, EYE); s.set(ex + 1, 22, EYE)
        s.set(ex + 1, 22, WHITE)
    s.set(15, 23, EYE); s.set(16, 23, EYE)
    for x in (8, 9, 22, 23):
        s.set(x, 23, CHEEK)
    return s


# ---------- B: 콩 (timid bean with lop ears + scarf) ----------
def concept_b():
    base, sh, hi, deep = '#d3dfea', '#a7b9cc', '#f1f6fa', '#8c9fb6'
    ears = Sprite()
    ears.ellipse(6.5, 21, 2.6, 6.5, base)
    ears.ellipse(25.5, 21, 2.6, 6.5, base)
    for y in range(13, 17):
        for x in (8, 9, 22, 23):
            ears.set(x, y, base)
    clean(ears)
    for k in ears.px:
        ears.px[k] = sh
    ears.outline(OL)
    body = Sprite()
    body.ellipse(16, 20, 8.8, 8.8, base)
    body.ellipse(16, 25.5, 8, 3.5, base)
    clean(body)
    shade(body, 16, 21, 9, 9, base, sh, hi, deep)
    for k, c in list(body.px.items()):
        if c == hi and k[1] > 14:
            body.px[k] = base
    y1, y2 = '#f2c14e', '#cf952e'
    for x in range(8, 25):
        if (x, 24) in body.px:
            body.set(x, 24, y1)
            body.set(x, 25, y2)
    body.set(20, 26, y1); body.set(21, 26, y1); body.set(20, 27, y2); body.set(21, 27, y2)
    body.outline(OL)
    s = merge(ears, body)
    open_eyes(s, 12, 18, 18)
    s.set(11, 16, EYE); s.set(12, 15, EYE)        # worried brows (inner end up)
    s.set(19, 15, EYE); s.set(20, 16, EYE)
    s.set(15, 22, EYE); s.set(16, 21, EYE); s.set(17, 22, EYE)
    for x in (10, 11, 20, 21):
        s.set(x, 21, CHEEK)
    return s


# ---------- C: 말랑 (clumsy jelly drop with a star inside) ----------
def concept_c():
    s = Sprite()
    base, sh, hi, deep = '#cdb9ec', '#a28dcc', '#f3ecff', '#8873b5'
    s.ellipse(16, 21, 10, 8.3, base)
    for y in range(9, 14):
        half = (y - 8) * 0.95
        for x in range(32):
            if abs(x + 0.5 - 16.5) <= half:
                s.set(x, y, base)
    s.set(16, 8, base); s.set(17, 8, base); s.set(17, 7, base); s.set(18, 6, base)
    for x in range(32):
        s.px.pop((x, 29), None)
    shade(s, 16, 20, 10, 10, base, sh, hi, deep)
    s.outline(OL)
    open_eyes(s, 11, 19, 19)
    s.set(15, 23, EYE); s.set(16, 24, EYE); s.set(17, 23, EYE)
    for x in (9, 10, 22, 23):
        s.set(x, 23, CHEEK)
    st, std = '#ffe27a', '#e3a93f'
    s.rows(19, 24, ['.s.', 'sds', '.s.'], {'s': st, 'd': std})
    return s


def silhouette(s):
    t = s.copy()
    for k in t.px:
        t.px[k] = '#111111'
    return t


if __name__ == '__main__':
    cs = [concept_a(), concept_b(), concept_c()]
    for name, c in zip('abc', cs):
        c.image().save(f'{OUT}/concept_{name}.png')
    frames = [c.image() for c in cs] + [silhouette(c).image() for c in cs]
    sheet(frames, scale=10).save(f'{OUT}/concepts_sheet.png')
    sheet([c.image() for c in cs], scale=3, pad=6).save(f'{OUT}/concepts_small.png')
    print('ok')
