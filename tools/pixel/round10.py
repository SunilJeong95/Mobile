"""Round 10: two styles from the Pinterest study, mapped onto growth.

- baby (32px)  = chunky sticker style: near-black outline all round, 2-3 flat tones,
                 saturated colours, dot eyes with a shine, strong blush, one prop
- adult (64px) = painterly hi-bit: no black outline (outline = the part's own deepest tone),
                 6 soft tones with dithered seams, rim light, glow and particles

usage: python round10.py OUT_DIR
"""
import sys
import math
from hd import (Canvas, ellipse, ellipse_rot, union, rows, shade, outline, ground_shadow, eye, mouth,
                blush, paint, lineup, sheet, WHITE)
from hires_r7 import distance_field
from pix import shift

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
INK = '#231a2e'          # sticker outline


def flat3(base, sat=0.12):
    return {'hi': shift(base, 8, -0.12, 0.10), 'base': shift(base, 0, sat, 0),
            'sh': shift(base, -18, sat + 0.12, -0.18)}


def soft6(base):
    return [shift(base, -30, 0.20, -0.34), shift(base, -20, 0.14, -0.22), shift(base, -10, 0.08, -0.10),
            base, shift(base, 6, -0.08, 0.07), shift(base, 10, -0.18, 0.14)]


# ---------------- baby: sticker style ----------------
def sticker_fill(cv, mask, P, light=(-0.4, -0.5)):
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = max(1, (max(xs) - min(xs)) / 2), max(1, (max(ys) - min(ys)) / 2)
    for (x, y) in mask:
        v = (x - cx) / rx * 0.55 + (y - cy) / ry * 0.85
        cv.set(x, y, P['sh'] if v > 0.45 else P['base'])
    hx, hy = int(cx + light[0] * rx * 0.9), int(cy + light[1] * ry * 0.9)
    for p in ((0, 0), (1, 0), (0, 1)):
        if (hx + p[0], hy + p[1]) in mask:
            cv.set(hx + p[0], hy + p[1], P['hi'])


def ink(cv, mask):
    for (x, y) in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in mask:
                cv.set(q[0], q[1], INK)


def dot_eye(cv, x, y):
    for p in ((0, 0), (1, 0), (0, 1), (1, 1)):
        cv.set(x + p[0], y + p[1], INK)
    cv.set(x, y, WHITE)


def baby_sheep():
    cv = Canvas(32)
    W, F, L = flat3('#eef3ff', 0.05), flat3('#b9a3e0'), flat3('#4b3d63')
    puffs = [(11, 12.5), (16, 10.5), (21, 12.5), (24.5, 17.5), (22.5, 23), (16, 24.5), (9.5, 23), (7.5, 17.5)]
    wool = union(ellipse(16, 18, 8, 6.5), *[ellipse(x, y, 3.6, 3.4) for x, y in puffs])
    face = ellipse(16, 19.5, 5, 4.2)
    legs = union(ellipse(13, 28, 1.3, 1.6), ellipse(19, 28, 1.3, 1.6))
    ground_shadow(cv, 16, 30, 8)
    sticker_fill(cv, legs, L)
    sticker_fill(cv, wool, W)
    sticker_fill(cv, face, F)
    ink(cv, union(wool, face, legs))
    for (x, y) in face:                      # ink seam between face and wool on the face edge
        if any((x + dx, y + dy) in wool and (x + dx, y + dy) not in face for dx, dy in ((1, 0), (-1, 0), (0, -1))):
            cv.set(x, y, F['sh'])
    dot_eye(cv, 13, 18); dot_eye(cv, 18, 18)
    cv.set(15, 22, INK); cv.set(16, 22, INK)
    cv.set(11, 21, '#ff8fa8'); cv.set(21, 21, '#ff8fa8')
    # prop: a tiny raincloud bow on the head
    paint(cv, ['.bb.', 'bbbb', '.d.d'], 19, 4, {'b': '#8fd0ff', 'd': '#4c8fe0'})
    ink(cv, {(19 + i, 4 + j) for j, r in enumerate(['.bb.', 'bbbb']) for i, c in enumerate(r) if c == 'b'})
    return cv


def baby_jelly():
    cv = Canvas(32)
    B = flat3('#7fe0f0', 0.15)
    bell = union({p for p in ellipse(16, 15, 9, 8) if p[1] <= 18}, *[ellipse(x, 18, 2.3, 1.8) for x in (9, 14, 19, 24)])
    ground_shadow(cv, 16, 30, 5)
    for x0 in (11, 16, 21):
        for y in range(20, 25):
            cv.set(x0 + ((y // 2) % 2), y, B['sh'])
    sticker_fill(cv, bell, B)
    ink(cv, bell)
    for y in (20, 21):
        cv.set(16, y, INK)
    paint(cv, ['.y.', 'yoy', '.y.'], 15, 22, {'y': '#ffd34d', 'o': '#fff3b0'})
    dot_eye(cv, 11, 13); dot_eye(cv, 19, 13)
    cv.set(15, 16, INK); cv.set(16, 16, INK)
    cv.set(9, 16, '#ff8fa8'); cv.set(23, 16, '#ff8fa8')
    return cv


# ---------------- adult: painterly hi-bit ----------------
def soft_fill(cv, mask, ramp6, light_off=(0.3, 0.4), rim=True):
    d = distance_field(mask)
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = max(1, (max(xs) - min(xs)) / 2), max(1, (max(ys) - min(ys)) / 2)
    lx, ly = cx - rx * light_off[0], cy - ry * light_off[1]
    bands = (0.30, 0.55, 0.78, 0.98, 1.18)
    for (x, y) in mask:
        v = math.hypot((x + 0.5 - lx) / rx, (y + 0.5 - ly) / ry)
        k = 5
        for i, b in enumerate(bands):
            if v < b:
                k = 5 - i
                break
        else:
            k = 0
        # dithered seam: soften every band edge
        for b in bands:
            if abs(v - b) < 0.03 and (x + y) % 2 == 0:
                k = max(0, min(5, k + (1 if v > b else -1)))
        # rim light on the far (lower-right) edge
        if rim and d[(x, y)] <= 1.2 and (x - cx) / rx + (y - cy) / ry > 0.7:
            k = min(5, k + 2)
        cv.set(x, y, ramp6[k])


def soft_outline(cv, mask, ramp6):
    """no black line: the deepest tone of the part, lighter on the lit side."""
    xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for (x, y) in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in mask:
                lit = q[0] < cx and q[1] < cy
                cv.set(q[0], q[1], ramp6[1] if lit else ramp6[0])


def adult_sheep():
    cv = Canvas(64)
    W = soft6('#e4ecfb'); F = soft6('#a98fd6'); L = soft6('#5a4a78')
    wool = union(ellipse(34, 29, 13, 10), ellipse(23, 33, 9, 8.5), ellipse(46, 32, 9, 8.5),
                 ellipse(26, 42, 10.5, 8.5), ellipse(43, 41, 10.5, 8.5), ellipse(35, 44, 13, 8),
                 ellipse(53, 36, 4.5, 4.5), ellipse(15, 38, 5, 5))
    near_ear = ellipse_rot(16, 40, 5.4, 2.6, 28)
    face = ellipse_rot(27, 40, 10, 8.6, -12)
    legs = union(ellipse(25, 52.5, 2.3, 3), ellipse(38, 52.5, 2.3, 3), ellipse(44, 52, 2.3, 3),
                 ellipse_rot(31, 49.5, 2.3, 2.8, -35))
    ground_shadow(cv, 34, 56, 18)
    soft_fill(cv, legs, L, rim=False); soft_outline(cv, legs, L)
    soft_fill(cv, wool, W); soft_outline(cv, wool, W)
    # wool curls painted with the ramp (painterly texture)
    for (x, y) in ((28, 22), (40, 21), (47, 27), (18, 33), (50, 38), (22, 47), (41, 48), (33, 50), (34, 30)):
        paint(cv, ['.55.', '5..2', '.22.'], x, y, {'5': W[5], '2': W[2]}, mask=wool)
    soft_fill(cv, near_ear, F, rim=False); soft_outline(cv, near_ear, F)
    soft_fill(cv, face, F, light_off=(0.25, 0.45)); soft_outline(cv, face, F)
    eye(cv, 19, 36, 64); eye(cv, 29, 35, 64)
    for p in ((34, 36), (34, 37)):
        cv.px.pop(p, None)
    mouth(cv, 26, 45, 64, 'open')
    blush(cv, 18, 45, 64); blush(cv, 35, 44, 64)
    # floating sparkles (atmosphere)
    for (x, y) in ((10, 22), (55, 20), (58, 46)):
        paint(cv, ['.a.', 'aba', '.a.'], x, y, {'a': '#fff3b0', 'b': '#ffffff'})
    return cv


def adult_jelly():
    from hd import rotate_mask, rot_pt
    cv = Canvas(64)
    B = soft6('#8fe3ef')
    base = union({p for p in ellipse(32, 30, 19, 16) if p[1] <= 35}, *[ellipse(x, 35, 4.2, 3.2) for x in (16, 24, 32, 40, 48)])
    tilt = -14
    bell = rotate_mask(base, 32, 30, tilt)
    ground_shadow(cv, 32, 60, 11)
    roots = [rot_pt(x, 37, 32, 30, tilt) for x in (19, 26, 33, 40, 46)]
    for k, (rx_, ry_) in enumerate(roots):
        ln = 17 - (k % 2) * 3
        for j in range(ln):
            x = rx_ + int(j * 0.35) + (1 if ((j + k * 2) // 3) % 2 else 0)
            t = j / ln
            cv.set(x, ry_ + j, B[2] if t < 0.5 else B[3]); cv.set(x + 1, ry_ + j, B[4] if t < 0.5 else B[5])
    soft_fill(cv, bell, B, light_off=(0.36, 0.36)); soft_outline(cv, bell, B)
    paint(cv, ['..hhh', '.hww.', 'hw...', 'h....'], 17, 18, {'h': B[5], 'w': WHITE}, mask=bell)
    # lantern: glow halo spills over the tentacles
    tx, ty = rot_pt(32, 37, 32, 30, tilt)
    for j in range(7):
        cv.set(tx + j // 3, ty + j, B[0])
    lx, ly = tx + 3, ty + 10
    for r, c in ((7, '#ffe9a040'), (5, '#ffd66b70')):
        for (x, y) in ellipse(lx, ly, r, r):
            cv.set(x, y, c)
    for (r, c) in ((3.4, '#f4a94a'), (2.6, '#ffd66b'), (1.4, '#fff3b0')):
        for (x, y) in ellipse(lx, ly, r, r):
            cv.set(x, y, c)
    e1 = rot_pt(22, 22, 32, 30, tilt); e2 = rot_pt(38, 22, 32, 30, tilt)
    eye(cv, e1[0], e1[1], 64, iris='#2f6a7a', iris2='#5fa3b5'); eye(cv, e2[0], e2[1], 64, iris='#2f6a7a', iris2='#5fa3b5')
    m = rot_pt(32, 30, 32, 30, tilt)
    mouth(cv, m[0] - 1, m[1] + 1, 64, 'open')
    b1 = rot_pt(19, 31, 32, 30, tilt); b2 = rot_pt(45, 31, 32, 30, tilt)
    blush(cv, b1[0], b1[1], 64); blush(cv, b2[0], b2[1], 64)
    for (x, y) in ((8, 14), (54, 10), (56, 40), (10, 44)):   # bubbles
        paint(cv, ['.b.', 'b.w', '.b.'], x, y, {'b': B[3], 'w': WHITE})
    return cv


if __name__ == '__main__':
    pairs = [(baby_sheep().image(), adult_sheep().image()), (baby_jelly().image(), adult_jelly().image())]
    lineup(pairs).save(f'{OUT}/growth_styles.png')
    lineup(pairs, bg='#2a2633').save(f'{OUT}/growth_styles_dark.png')
    sheet([pairs[0][1], pairs[1][1]], scale=5).save(f'{OUT}/adults.png')
    sheet([pairs[0][0], pairs[1][0]], scale=10, tile=32).save(f'{OUT}/babies.png')
    print('ok')
