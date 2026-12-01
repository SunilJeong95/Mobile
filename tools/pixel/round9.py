"""Round 9: gesture and pose (after studying pro pixel art): 3/4 turn, head tilt, raised leg,
leaning bell with trailing tentacles, hand-placed irregular highlights. Static vs posed.

usage: python round9.py OUT_DIR
"""
import sys
from hd import (Canvas, ellipse, ellipse_rot, rotate_mask, rot_pt, union, shade, outline, ground_shadow,
                eye, mouth, blush, paint, sheet, WHITE)
from round8 import sheep as sheep_static, jelly as jelly_static, WOOL, FACE, LEG, BELL, GLOW, clip_below

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def sheep_posed():
    cv = Canvas(64)
    wool = union(ellipse(34, 29, 13, 10), ellipse(23, 33, 9, 8.5), ellipse(46, 32, 9, 8.5),
                 ellipse(26, 42, 10.5, 8.5), ellipse(43, 41, 10.5, 8.5), ellipse(35, 44, 13, 8),
                 ellipse(53, 36, 4.5, 4.5), ellipse(15, 38, 5, 5))
    far_ear = ellipse_rot(39, 34, 4, 2.2, -25)
    near_ear = ellipse_rot(16.5, 40, 5.2, 2.6, 28)
    face = ellipse_rot(27, 40, 10, 8.6, -12)
    legs_back = union(ellipse(38, 52.5, 2.2, 3), ellipse(44, 52, 2.2, 3))
    leg_front = ellipse(25, 52.5, 2.2, 3)
    leg_raised = ellipse_rot(31, 49.5, 2.2, 2.8, -35)
    ground_shadow(cv, 34, 56, 18)
    shade(cv, legs_back, LEG, 64, glint=False, bounce=False)
    shade(cv, far_ear, FACE, 64, glint=False, bounce=False)
    shade(cv, wool, WOOL, 64)
    shade(cv, union(leg_front, leg_raised), LEG, 64, glint=False, bounce=False)
    shade(cv, near_ear, FACE, 64, glint=False, bounce=False)
    shade(cv, face, FACE, 64, glint=False, light_off=(0.25, 0.45))
    allm = union(wool, far_ear, near_ear, face, legs_back, leg_front, leg_raised)
    outline(cv, allm, WOOL, inner=[(face, wool, FACE['t0']), (near_ear, wool, FACE['t0']),
                                   (near_ear, face, FACE['t0']), (leg_raised, wool, LEG['t0'])])
    # hand-placed wool curls (irregular, not symmetric)
    curl = {'a': WOOL['t1'], 'b': WOOL['t4']}
    for (x, y) in ((28, 22), (40, 21), (47, 27), (18, 33), (50, 38), (22, 47), (41, 48), (33, 50)):
        paint(cv, ['.bb.', 'b..a', '.aa.'], x, y, curl, mask=wool - face)
    # eyes looking up-left, far eye slightly narrower (3/4)
    eye(cv, 19, 36, 64); eye(cv, 29, 35, 64)
    for p in ((34, 36), (34, 37)):          # trim far eye to 5 wide
        cv.px.pop(p, None)
    mouth(cv, 26, 45, 64, 'open')
    blush(cv, 18, 45, 64); blush(cv, 35, 44, 64)
    return cv


def jelly_posed(tilt=-14):
    cv = Canvas(64)
    base = union(clip_below(ellipse(32, 30, 19, 16), 35), *[ellipse(x, 35, 4.2, 3.2) for x in (16, 24, 32, 40, 48)])
    bell = rotate_mask(base, 32, 30, tilt)
    ground_shadow(cv, 32, 60, 11)
    # tentacles trail to the right (moving left), wavy
    roots = [rot_pt(x, 37, 32, 30, tilt) for x in (19, 26, 33, 40, 46)]
    for k, (rx_, ry_) in enumerate(roots):
        ln = 17 - (k % 2) * 3
        for j in range(ln):
            y = ry_ + j
            x = rx_ + int(j * 0.35) + (1 if ((j + k * 2) // 3) % 2 else 0)
            cv.set(x, y, BELL['t1']); cv.set(x + 1, y, BELL['t2'])
        cv.set(rx_ + int(ln * 0.35) + 1, ry_ + ln, BELL['t3'])
    shade(cv, bell, BELL, 64, light_off=(0.38, 0.36))
    outline(cv, bell, BELL)
    # hand-placed glossy highlights on the bell (irregular shapes)
    hi = {'h': BELL['t4'], 'w': WHITE}
    paint(cv, ['..hhh', '.hww.', 'hw...', 'h....'], 17, 18, hi, mask=bell)
    paint(cv, ['hh', 'h.'], 24, 16, hi, mask=bell)
    # lantern swings right on its thread
    tx, ty = rot_pt(32, 37, 32, 30, tilt)
    for j in range(7):
        cv.set(tx + j // 3, ty + j, BELL['t0'])
    lx, ly = tx + 3, ty + 10
    from hd import ellipse as el
    for (x, y) in el(lx, ly, 4.6, 4.6):
        cv.set(x, y, '#ffd66b60')
    for (r, c) in ((3.4, GLOW[2]), (2.6, GLOW[1]), (1.4, GLOW[0])):
        for (x, y) in el(lx, ly, r, r):
            cv.set(x, y, c)
    # face follows the tilt
    e1 = rot_pt(22, 22, 32, 30, tilt); e2 = rot_pt(38, 22, 32, 30, tilt)
    eye(cv, e1[0], e1[1], 64, iris='#2f6a7a', iris2='#5fa3b5')
    eye(cv, e2[0], e2[1], 64, iris='#2f6a7a', iris2='#5fa3b5')
    m = rot_pt(32, 30, 32, 30, tilt)
    mouth(cv, m[0] - 1, m[1] + 1, 64, 'open')
    b1 = rot_pt(19, 31, 32, 30, tilt); b2 = rot_pt(45, 31, 32, 30, tilt)
    blush(cv, b1[0], b1[1], 64); blush(cv, b2[0], b2[1], 64)
    return cv


if __name__ == '__main__':
    ims = [sheep_static(64).image(), sheep_posed().image(), jelly_static(64).image(), jelly_posed().image()]
    sheet(ims, scale=5).save(f'{OUT}/static_vs_posed.png')
    print('ok')
