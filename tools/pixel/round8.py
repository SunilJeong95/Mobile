"""Round 8: four new concepts, each as a 32px baby and a 64px adult (resolution grows with age).

usage: python round8.py OUT_DIR
"""
import sys
from hd import (Canvas, ellipse, rows, union, shade, outline, ground_shadow, eye, mouth, blush,
                tones, sheet, lineup, TEAR, TEAR_SH)
from pix import silhouette as _sil  # noqa: F401  (pix Sprite silhouettes are not used here)

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def clip_below(m, y):
    return {p for p in m if p[1] <= y}


def stroke(cv, pts, c):
    for p in pts:
        cv.set(p[0], p[1], c)


# ======================= A. 구름양 (cloud sheep) =======================
WOOL = tones('#e8eef9', sat=0.6)
FACE = tones('#d8c6e6')
LEG = tones('#7a6f92')


def sheep(size):
    cv = Canvas(size)
    if size == 64:
        wool = union(ellipse(32, 29, 13, 10), ellipse(20, 33, 9, 8.5), ellipse(44, 33, 9, 8.5),
                     ellipse(23, 42, 10.5, 8.5), ellipse(41, 42, 10.5, 8.5), ellipse(32, 44, 13, 8),
                     ellipse(13, 40, 5, 5), ellipse(51, 40, 5, 5))
        legs = union(*[ellipse(x, 52.5, 2.2, 3) for x in (23, 29, 35, 41)])
        ears = union(ellipse(19.5, 40, 4.5, 2.4), ellipse(44.5, 40, 4.5, 2.4))
        face = ellipse(32, 41, 10.5, 9)
        ground_shadow(cv, 32, 56, 19)
        shade(cv, legs, LEG, 64, glint=False, bounce=False)
        shade(cv, wool, WOOL, 64)
        shade(cv, ears, FACE, 64, glint=False, bounce=False)
        shade(cv, face, FACE, 64, glint=False)
        allm = union(wool, legs, ears, face)
        outline(cv, allm, WOOL, inner=[(face, wool, FACE['t0']), (ears, wool, FACE['t0'])])
        # wool curl texture: small darker arcs
        for (x, y) in ((24, 25), (38, 24), (15, 36), (48, 36), (19, 47), (45, 47)):
            stroke(cv, [(x, y), (x + 1, y - 1), (x + 2, y - 1), (x + 3, y)], WOOL['t1'])
        eye(cv, 24, 37, 64); eye(cv, 34, 37, 64)
        mouth(cv, 32, 46, 64, 'cat')
        blush(cv, 23, 46, 64); blush(cv, 42, 46, 64)
    else:
        wool = union(ellipse(16, 15, 7, 5.5), ellipse(10, 19, 5, 4.5), ellipse(22, 19, 5, 4.5),
                     ellipse(16, 22, 8, 5))
        face = ellipse(16, 20.5, 5.5, 4.5)
        legs = union(*[ellipse(x, 26.5, 1.2, 1.6) for x in (13, 19)])
        ground_shadow(cv, 16, 28, 9)
        shade(cv, legs, LEG, 32, glint=False)
        shade(cv, wool, WOOL, 32)
        shade(cv, face, FACE, 32, glint=False)
        outline(cv, union(wool, face, legs), WOOL, inner=[(face, wool, FACE['t1'])])
        eye(cv, 13, 19, 32); eye(cv, 18, 19, 32)
        mouth(cv, 16, 23, 32)
    return cv


# ======================= B. 이끼거북 (moss turtle) =======================
SHELL = tones('#86b46c')
RIM = tones('#b8925e')
SKIN = tones('#efe4bc')
MOSS = tones('#b4dc84')
FLOWER = '#f59ab5'


def turtle(size):
    cv = Canvas(size)
    if size == 64:
        shell = clip_below(ellipse(32, 33, 19, 14), 36)
        rim = ellipse(32, 37, 20, 3)
        feet = union(ellipse(14, 44, 4.5, 3.4), ellipse(50, 44, 4.5, 3.4), ellipse(20, 52, 4, 3), ellipse(44, 52, 4, 3))
        head = ellipse(32, 46, 13, 10)
        ground_shadow(cv, 32, 57, 20)
        shade(cv, feet, SKIN, 64, glint=False, bounce=False)
        shade(cv, shell, SHELL, 64)
        shade(cv, rim, RIM, 64, glint=False, bounce=False)
        shade(cv, head, SKIN, 64, light_off=(0.25, 0.55))
        allm = union(shell, rim, feet, head)
        outline(cv, allm, SHELL, inner=[(rim, shell, RIM['t0']), (head, rim, SKIN['t0'])])
        for pts in ([(24, 25), (25, 24), (26, 23), (27, 23), (28, 24), (29, 25)],
                    [(35, 25), (36, 24), (37, 23), (38, 23), (39, 24), (40, 25)],
                    [(19, 31), (20, 30), (21, 29)], [(43, 29), (44, 30), (45, 31)],
                    [(30, 30), (31, 30), (32, 30), (33, 30), (34, 30)]):
            stroke(cv, pts, SHELL['t1'])
        # moss garden: bright tufts, a flower and a mushroom on the crown
        for (x, y) in ((21, 22), (26, 20), (38, 20), (43, 23)):
            for p_ in ((0, 1), (1, 0), (2, 1), (1, 1), (3, 1)):
                cv.set(x + p_[0], y + p_[1], MOSS['t2'])
            cv.set(x + 1, y, MOSS['t3'])
        for p_, c in (((31, 17), FLOWER), ((33, 17), FLOWER), ((32, 16), FLOWER), ((32, 18), FLOWER),
                      ((32, 17), '#ffe27a'), ((32, 19), MOSS['t1'])):
            cv.set(p_[0], p_[1], c)
        for p_, c in (((37, 17), '#e0645a'), ((38, 17), '#e0645a'), ((39, 17), '#e0645a'), ((38, 16), '#e0645a'),
                      ((38, 17), '#ffffff'), ((38, 18), '#f3e7cf'), ((38, 19), '#f3e7cf')):
            cv.set(p_[0], p_[1], c)
        eye(cv, 24, 42, 64, iris='#3f5a3a', iris2='#6d8f5e'); eye(cv, 34, 42, 64, iris='#3f5a3a', iris2='#6d8f5e')
        mouth(cv, 32, 51, 64, 'smile')
        blush(cv, 22, 51, 64); blush(cv, 43, 51, 64)
    else:
        shell = clip_below(ellipse(16, 19, 9, 7.5), 20)
        rim = ellipse(16, 21, 9.5, 1.6)
        head = ellipse(16, 23.5, 6, 4.5)
        feet = union(ellipse(8, 24, 2, 1.6), ellipse(24, 24, 2, 1.6))
        ground_shadow(cv, 16, 28, 10)
        shade(cv, feet, SKIN, 32, glint=False)
        shade(cv, shell, SHELL, 32)
        shade(cv, rim, RIM, 32, glint=False)
        shade(cv, head, SKIN, 32)
        outline(cv, union(shell, rim, head, feet), SHELL, inner=[(rim, shell, RIM['t1'])])
        stroke(cv, [(16, 11), (16, 10), (15, 9), (14, 9), (17, 9), (18, 8)], MOSS['t1'])    # sprout
        cv.set(14, 9, MOSS['t2']); cv.set(18, 8, MOSS['t2']); cv.set(17, 9, MOSS['t2'])
        eye(cv, 13, 22, 32); eye(cv, 18, 22, 32)
        mouth(cv, 16, 26, 32)
    return cv


# ======================= C. 등불 해파리 (lantern jellyfish) =======================
BELL = tones('#a9e4ee', sat=0.8)
GLOW = ('#fff3b0', '#ffd66b', '#f4a94a')


def jelly(size):
    cv = Canvas(size)
    if size == 64:
        bell = union(clip_below(ellipse(32, 30, 19, 16), 35),
                     *[ellipse(x, 35, 4.2, 3.2) for x in (16, 24, 32, 40, 48)])
        ground_shadow(cv, 32, 59, 12)
        # tentacles (behind the bell): wavy 2px strands
        for k, x0 in enumerate((19, 26, 33, 40, 46)):
            for y in range(37, 54 - (k % 2) * 4):
                dx = (1 if ((y + k * 2) // 3) % 2 else 0)
                cv.set(x0 + dx, y, BELL['t1']); cv.set(x0 + dx + 1, y, BELL['t2'])
            cv.set(x0 + 1, 54 - (k % 2) * 4, BELL['t3'])
        shade(cv, bell, BELL, 64)
        outline(cv, bell, BELL)
        # lantern: a glowing orb hanging under the bell on a thread
        for y in range(38, 44):
            cv.set(32, y, BELL['t0'])
        for (x, y) in ellipse(32, 47, 4.6, 4.6):
            cv.set(x, y, '#ffd66b60')           # halo
        for (r, c) in ((3.4, GLOW[2]), (2.6, GLOW[1]), (1.4, GLOW[0])):
            for (x, y) in ellipse(32, 47, r, r):
                cv.set(x, y, c)
        eye(cv, 21, 22, 64, iris='#2f6a7a', iris2='#5fa3b5'); eye(cv, 37, 22, 64, iris='#2f6a7a', iris2='#5fa3b5')
        mouth(cv, 32, 30, 64, 'smile')
        blush(cv, 19, 30, 64); blush(cv, 45, 30, 64)
    else:
        bell = union(clip_below(ellipse(16, 15, 9, 8), 18), *[ellipse(x, 18, 2.3, 1.8) for x in (9, 14, 19, 24)])
        ground_shadow(cv, 16, 29, 6)
        for x0 in (11, 16, 21):
            for y in range(19, 25):
                cv.set(x0 + ((y // 2) % 2), y, BELL['t1'])
        shade(cv, bell, BELL, 32)
        outline(cv, bell, BELL)
        for y in (20, 21):
            cv.set(16, y, BELL['t1'])
        for (x, y) in ellipse(16, 23.5, 1.6, 1.6):
            cv.set(x, y, GLOW[1])
        cv.set(16, 23, GLOW[0])
        eye(cv, 11, 12, 32); eye(cv, 19, 12, 32)
        mouth(cv, 16, 16, 32) if False else None
    return cv


# ======================= D. 솜꼬리 여우 (fluff-tail fox kit) =======================
FUR = tones('#f2a462')
CREAM = tones('#fbe9d2', sat=0.6)
EARIN = '#7a4a5a'


def fox(size):
    cv = Canvas(size)
    if size == 64:
        tail = union(ellipse(47, 40, 9, 12), ellipse(50, 30, 6.5, 6.5))
        tail_tip = ellipse(51, 28, 5.5, 5)
        body = ellipse(30, 44, 12.5, 11)
        belly = ellipse(30, 47, 7.5, 7)
        paws = union(ellipse(24.5, 54, 3.6, 2.4), ellipse(35.5, 54, 3.6, 2.4))
        earL = rows(['#......', '##.....', '###....', '####...', '#####..', '######.', '#######'], 17, 9)
        earR = rows(['......#', '.....##', '....###', '...####', '..#####', '.######', '#######'], 37, 9)
        head = ellipse(30, 26, 14, 11)
        muzzle = ellipse(30, 31, 9, 5)
        ground_shadow(cv, 32, 57, 18)
        shade(cv, tail, FUR, 64, glint=False)
        shade(cv, tail_tip, CREAM, 64, glint=False, bounce=False)
        shade(cv, body, FUR, 64, glint=False)
        shade(cv, belly, CREAM, 64, glint=False, bounce=False)
        shade(cv, paws, CREAM, 64, glint=False, bounce=False)
        shade(cv, union(earL, earR), FUR, 64, glint=False, bounce=False)
        shade(cv, head, FUR, 64)
        shade(cv, muzzle, CREAM, 64, glint=False, bounce=False)
        allm = union(tail, tail_tip, body, paws, earL, earR, head)
        outline(cv, allm, FUR, inner=[(head, body, FUR['t0']), (tail, body, FUR['t0']),
                                      (paws, body, CREAM['t0'])])
        for (x, y) in ((20, 13), (20, 14), (21, 15), (19, 15), (40, 13), (40, 14), (39, 15), (41, 15)):
            cv.set(x, y, EARIN)
        eye(cv, 21, 23, 64, iris='#5a3a2a', iris2='#8a5e42'); eye(cv, 33, 23, 64, iris='#5a3a2a', iris2='#8a5e42')
        cv.set(29, 30, '#3a2430'); cv.set(30, 30, '#3a2430'); cv.set(29, 31, '#3a2430'); cv.set(30, 31, '#3a2430')
        for p_ in ((27, 33), (28, 34), (29, 33), (30, 33), (31, 34), (32, 33)):
            cv.set(p_[0], p_[1], '#3a2430')
        blush(cv, 18, 29, 64); blush(cv, 42, 29, 64)
    else:
        tail = ellipse(23, 21, 4, 5)
        body = ellipse(15, 23, 6, 4.5)
        head = ellipse(15, 15, 8, 6.5)
        ears = union(rows(['#..', '##.', '###'], 8, 7), rows(['..#', '.##', '###'], 19, 7))
        muzzle = ellipse(15, 18, 4.5, 2.5)
        ground_shadow(cv, 16, 28, 9)
        shade(cv, tail, FUR, 32, glint=False)
        cv.set(25, 17, CREAM['t2']); cv.set(24, 17, CREAM['t2']); cv.set(25, 18, CREAM['t2'])
        shade(cv, body, FUR, 32, glint=False)
        shade(cv, ears, FUR, 32, glint=False)
        shade(cv, head, FUR, 32)
        shade(cv, muzzle, CREAM, 32, glint=False)
        outline(cv, union(tail, body, head, ears), FUR)
        eye(cv, 11, 13, 32); eye(cv, 18, 13, 32)
        cv.set(15, 17, '#3a2430')
    return cv


CHARS = [('sheep', sheep), ('turtle', turtle), ('jelly', jelly), ('fox', fox)]

if __name__ == '__main__':
    pairs = []
    for name, fn in CHARS:
        b, a = fn(32).image(), fn(64).image()
        b.save(f'{OUT}/{name}_baby32.png'); a.save(f'{OUT}/{name}_adult64.png')
        pairs.append((b, a))
    lineup(pairs).save(f'{OUT}/growth_lineup.png')
    sheet([a for _, a in pairs], scale=4).save(f'{OUT}/adults_bg.png')
    print('ok')
