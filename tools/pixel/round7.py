"""Round 7: 64x64 hi-res rendering of mallang, compared with the 32x32 version.

usage: python round7.py OUT_DIR
"""
import sys
from PIL import Image
from hires_r7 import (Canvas, gumdrop, tones, shade_body, outline, ground_shadow, eye_open, eye_happy,
                   eye_closed, mouth, blush, sheet, W, H)

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
T = tones('#c8b0f4')

CURL = [          # hand-drawn curl on the tip (x offset from centre, rows from tip upward)
    '..##.',
    '.#..#',
    '....#',
    '...#.',
]


STAR = ['...b...', '...b...', 'bbbcbbb', '.bbcbb.', '..b.b..', '.b...b.']


def star_in(cv, x, y):
    """star glowing inside the jelly: soft halo (a) + body (b) + hot core (c)."""
    pal = {'a': T['t4'], 'b': '#ffe27a', 'c': '#fff6c8'}
    for j, row in enumerate(STAR):
        for i, ch in enumerate(row):
            if ch in pal:
                cv.set(x + i, y + j, pal[ch])


def mallang(expr='normal'):
    cv = Canvas()
    body = gumdrop(cx=32, bottom=55, rx=22, ry=19, tip_y=13, tip_pow=0.62)
    # star inside the jelly (signature): drawn after shading
    ground_shadow(cv, 32, 57, 20)
    shade_body(cv, body, T)
    outline(cv, body, T)
    star_in(cv, 41, 47)
    ey = 35
    if expr == 'happy':
        eye_happy(cv, 19, ey); eye_happy(cv, 39, ey); mouth(cv, 32, ey + 8, 'open', T)
    elif expr == 'content':
        eye_closed(cv, 19, ey); eye_closed(cv, 39, ey); mouth(cv, 32, ey + 8, 'smile', T)
    else:
        eye_open(cv, 19, ey); eye_open(cv, 39, ey); mouth(cv, 32, ey + 8, 'smile', T)
    blush(cv, 16, ey + 9, T); blush(cv, 48, ey + 9, T)
    return cv


if __name__ == '__main__':
    ims = [mallang(e).image() for e in ('normal', 'happy', 'content')]
    sheet(ims, scale=6).save(f'{OUT}/mallang64.png')
    # before / after at the same on-screen size (32px body shown at 2x, 64px at 1x, both x6)
    from pix import ramp
    from rig import render
    from round6 import ADULT, STAR as STAR6
    old = render(ADULT, ramp('#c9b4ea'), {}, extras=STAR6['adult']).image()      # 44x44 canvas
    old2 = old.resize((88, 88), Image.NEAREST).crop((12, 22, 76, 86))           # 64x64 window on the body
    new = mallang('normal').image()
    sheet([old2, new], scale=6, bgs=('#f4efe6',)).save(f'{OUT}/before_after.png')
    print('ok')
