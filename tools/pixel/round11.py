"""Round 11: fresh designs from scratch (silhouette first, then sticker-style colour at 32px).

Concepts:
  mos   - shy bear cub wearing a moss cap, always holding one flower
  mung  - tiny sky whale; its spout shows mood (rainbow / rain)
  horong- timid ghost carrying a little lantern; flame colour = mood

usage: python round11.py OUT_DIR
"""
import sys
from hd import Canvas, ellipse, ellipse_rot, union, rows, paint, sheet, lineup, WHITE
from round10 import flat3, ink, dot_eye, INK
from hires_r7 import distance_field


def sticker_fill(cv, mask, P, width=2.0):
    """sticker shading: base fill, a shadow crescent hugging the lower-right edge,
    a small highlight near the upper-left edge."""
    if not mask:
        return
    d = distance_field(mask)
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = max(1, (max(xs) - min(xs)) / 2), max(1, (max(ys) - min(ys)) / 2)
    for (x, y) in mask:
        side = (x - cx) / rx * 0.6 + (y - cy) / ry * 0.8
        c = P['base']
        if side > 0.15 and d[(x, y)] <= width + side * 1.5:
            c = P['sh']
        cv.set(x, y, c)
    for (x, y) in mask:
        side = (x - cx) / rx * 0.6 + (y - cy) / ry * 0.8
        if side < -0.55 and 1.5 <= d[(x, y)] <= 2.5:
            cv.set(x, y, P['hi'])

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PINK = '#ff8fa8'


def blob_blush(cv, x, y):
    cv.set(x, y, PINK); cv.set(x + 1, y, PINK)


# ---------------------------------------------------------------- mos
def mos():
    cv = Canvas(32)
    FUR, MUZ, MOSS = flat3('#c98a5a', 0.10), flat3('#f4dcbc', 0.0), flat3('#7cc35a', 0.10)
    head = ellipse(16, 13.5, 7.5, 6.5)
    body = ellipse(16, 23.5, 6.2, 5.2)
    ears = union(ellipse(9.5, 8, 2.5, 2.5), ellipse(22.5, 8, 2.5, 2.5))
    cap = {p for p in ellipse(16, 10.5, 6.2, 4.2) if p[1] <= 10} | {(10, 10), (22, 10)}
    muzzle = ellipse(16, 16.5, 3, 2)
    arms = union(ellipse_rot(11.8, 22.5, 1.8, 2.8, 35), ellipse_rot(20.2, 22.5, 1.8, 2.8, -35))
    feet = union(ellipse(12.5, 28.5, 2.2, 1.5), ellipse(19.5, 28.5, 2.2, 1.5))
    sticker_fill(cv, feet, FUR)
    sticker_fill(cv, body, FUR)
    sticker_fill(cv, ears, FUR)
    for (x, y) in ellipse(9.5, 8, 1.2, 1.2) | ellipse(22.5, 8, 1.2, 1.2):
        cv.set(x, y, MUZ['sh'])
    sticker_fill(cv, head, FUR)
    sticker_fill(cv, cap, MOSS)
    sticker_fill(cv, muzzle, MUZ)
    allm = union(body, head, ears, cap, feet)
    ink(cv, allm)
    for x, y in ((11, 11), (14, 11), (18, 11), (21, 11)):     # moss drips
        cv.set(x, y, MOSS['sh'])
    paint(cv, ['g.g', '.g.', '.s.'], 15, 2, {'g': MOSS['base'], 's': MOSS['sh']})
    ink(cv, {(15, 2), (17, 2), (16, 3)})
    paint(cv, ['.p.', 'pyp', '.p.', '.s.', '.s.'], 15, 19, {'p': '#ff7fa0', 'y': '#ffe066', 's': '#4e9a3c'})
    sticker_fill(cv, arms, FUR)
    ink(cv, arms - allm - {(15 + i, 19 + j) for i in range(3) for j in range(5)})
    dot_eye(cv, 12, 13); dot_eye(cv, 18, 13)
    cv.set(15, 16, INK); cv.set(16, 16, INK)
    blob_blush(cv, 10, 16); blob_blush(cv, 20, 16)
    return cv, union(allm, arms)


# ---------------------------------------------------------------- mung (sky whale)
def mung():
    cv = Canvas(32)
    SKIN, BELLY = flat3('#5aa8ff', 0.12), flat3('#e8f4ff', 0.0)
    head = ellipse(13, 18, 9, 7.5)
    tail_body = ellipse_rot(22, 18.5, 6.5, 4.2, -18)
    fluke = union(ellipse_rot(27.5, 12.5, 3.4, 1.6, -60), ellipse_rot(29, 15.5, 3.4, 1.6, 10))
    fin = ellipse_rot(13, 25, 3, 1.6, 30)
    belly = {p for p in ellipse(13, 21, 8, 4.6) if p[1] >= 20} & head
    sticker_fill(cv, fluke, SKIN)
    sticker_fill(cv, tail_body, SKIN)
    sticker_fill(cv, head, SKIN)
    sticker_fill(cv, belly, BELLY)
    for x in (9, 12, 15):                       # belly grooves
        cv.set(x, 23, BELLY['sh']); cv.set(x + 1, 23, BELLY['sh'])
    allm = union(head, tail_body, fluke)
    ink(cv, allm)
    sticker_fill(cv, fin, SKIN); ink(cv, fin - allm)
    # spout: little water fountain (mood prop)
    paint(cv, ['w.w.w', '.w.w.', '..w..'], 10, 5, {'w': '#9fd8ff'})
    cv.set(12, 8, '#9fd8ff'); cv.set(12, 9, '#9fd8ff')
    dot_eye(cv, 9, 16); dot_eye(cv, 15, 16)
    cv.set(12, 20, INK); cv.set(13, 20, INK)
    blob_blush(cv, 6, 19); blob_blush(cv, 17, 19)
    return cv, union(allm, fin)


# ---------------------------------------------------------------- horong (lantern ghost)
def horong():
    cv = Canvas(32)
    SHEET = flat3('#f2eeff', 0.0)
    body = set(ellipse(14, 13, 7.5, 7.5))
    for y in range(13, 26):                       # skirt flares slightly toward the hem
        w = 7.5 + (y - 13) * 0.18
        for x in range(32):
            if abs(x + 0.5 - 14) <= w:
                body.add((x, y))
    for x in range(4, 25):                        # wavy hem: scallops
        if (x - 5) % 4 in (0, 3):
            body.discard((x, 25))
    tuft = {(14, 4), (15, 3), (15, 4)}
    arm = ellipse_rot(21.5, 17, 2.6, 1.6, -25)
    sticker_fill(cv, body | tuft, SHEET)
    allm = body | tuft
    ink(cv, allm)
    for (x, y), c in (((r, q), '#fff1c9') for (r, q) in ellipse(26, 20, 5, 5) if (r, q) in body):
        if cv.px.get((x, y)) != INK:
            cv.set(x, y, c)
    lantern = ['.hhh.', 'h...h', 'fffff', 'fyyyf', 'fyoyf', 'fyyyf', 'fffff', '.f.f.']
    paint(cv, lantern, 23, 15, {'h': INK, 'f': '#8a5a3c', 'y': '#ffd34d', 'o': '#fff8d8'})
    ink(cv, {(23 + i, 15 + j) for j, r in enumerate(lantern) for i, c in enumerate(r) if c in 'fy o'} - allm)
    sticker_fill(cv, arm, SHEET); ink(cv, arm - allm - {(23 + i, 15 + j) for i in range(5) for j in range(8)})
    dot_eye(cv, 10, 12); dot_eye(cv, 16, 12)
    cv.set(13, 15, INK); cv.set(14, 16, INK); cv.set(15, 15, INK)
    blob_blush(cv, 7, 15); blob_blush(cv, 18, 15)
    return cv, allm | arm


def silhouette_img(mask):
    cv = Canvas(32)
    for p in mask:
        cv.set(p[0], p[1], '#1a1420')
    return cv.image()


if __name__ == '__main__':
    made = [mos(), mung(), horong()]
    ims = [c.image() for c, _ in made]
    sils = [silhouette_img(m) for _, m in made]
    sheet(sils, scale=8, bgs=('#f4efe6',), tile=32).save(f'{OUT}/silhouettes.png')
    sheet(ims, scale=8, tile=32).save(f'{OUT}/sticker32.png')
    sheet(ims, scale=3, bgs=('#f4efe6', '#2a2633'), tile=32).save(f'{OUT}/sticker32_small.png')
    for (c, _), n in zip(made, ('mos', 'mung', 'horong')):
        c.image().save(f'{OUT}/{n}32.png')
    print('ok')
