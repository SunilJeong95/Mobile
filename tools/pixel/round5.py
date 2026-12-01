"""Round 5: in-between acting (eyes deform with the body), secondary motion (topper lag),
effect pop, and the rig applied to three candidates (mallang, mungge, mong).

usage: python round5.py OUT_DIR
"""
import sys
from PIL import Image
from pix import ramp, sheet
from rig_r5 import Body, render, gif, curl_topper, FX, TEAR, TEAR_SH, ANGER  # frozen rig for round 5

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


# ---------------- extra effect: rain under the cloud ----------------
def fx_rain(s, rows, top, bottom, phase=0):
    a, b = rows[bottom]
    for i, x in enumerate(range(a + 2, b - 1, 4)):
        y = bottom + 2 + ((i + phase) % 3)
        s.set(x, y, TEAR); s.set(x, y + 1, TEAR_SH)


FX['rain'] = fx_rain


# ---------------- bodies ----------------
MALLANG = Body(widths=[6, 10, 12, 14, 16, 16, 18, 18, 20, 20, 20, 22, 22, 22, 22, 22, 22, 20, 18, 14],
               base_bottom=28, topper=curl_topper)

MUNGGE_MASK = [
    '..............######............',
    '............##########..........',
    '...........############.........',
    '.....####..############..####...',
    '...##########################...',
    '..##########################....',
    '..###########################...',
    '.############################...',
    '.#############################..',
    '.#############################..',
    '.#############################..',
    '.#############################..',
    '..###########################...',
    '...#########################....',
    '.....#####################......',
]
MUNGGE = Body(mask=MUNGGE_MASK, base_bottom=27, eye_gap=5, shade_pad=(0.5, 1.5))

MONG_MASK = []
for w in [8, 12, 16, 18, 20, 20, 22, 22, 22, 22, 22, 22, 22, 22, 22, 20, 18, 14]:
    MONG_MASK.append('.' * ((32 - w) // 2) + '#' * w + '.' * ((32 - w) // 2))
MONG_MASK[1] = MONG_MASK[1][:11] + '.' + MONG_MASK[1][12:20] + '.' + MONG_MASK[1][21:]   # fluffy notches
MONG_MASK.append('..........##........##..........')                                  # feet
SPROUT = ramp('#8cc970')


def sprout_topper(s, rows, top, r, tip):
    """sprout: stem + two leaves; the leaves lag behind body motion."""
    a, b = rows[top]
    mid = (a + b) // 2
    dx, dy = tip
    g, sh, hi = SPROUT['base'], SPROUT['sh'], SPROUT['hi']
    stem_h = 3 if dy < 0 else (1 if dy > 0 else 2)
    for j in range(1, stem_h + 1):
        s.set(mid + (dx if j == stem_h else 0), top - j, sh)
    ty = top - stem_h - 2
    cx = mid + dx
    if dy > 0:      # pressed down: leaves splay out flat
        left = ['ggg.', '.ggs']
        right = ['.ggg', 'sgg.']
        ty += 1
    else:
        left = ['.gg.', 'gggs', '.ggs']
        right = ['.gg.', 'sggg', 'sgg.']
    for j, row in enumerate(left):
        for i, ch in enumerate(row):
            if ch != '.':
                s.set(cx - 4 + i, ty + j, g if ch == 'g' else sh)
    for j, row in enumerate(right):
        for i, ch in enumerate(row):
            if ch != '.':
                s.set(cx + 1 + i, ty + j, g if ch == 'g' else sh)
    s.set(cx - 3, ty, hi)


MONG = Body(mask=MONG_MASK, base_bottom=29, topper=sprout_topper, face_frac=0.5, shade_pad=(1.6, 1.4))


def P(**k):
    return k


def acting(default_eyes='open', cry_fx=('tears', 3), sad_extra=()):
    D = default_eyes
    return {
        'idle': [(P(eyes=D), 250), (P(eyes=D, sx=1.05, sy=0.95, tip=(0, 1)), 250), (P(eyes=D), 250),
                 (P(eyes=D, sx=1.05, sy=0.95, tip=(0, 1)), 250), (P(eyes='blink'), 100),
                 (P(eyes=D, look=(1, 0), tip=(-1, 0)), 400), (P(eyes=D, look=(-1, 0), tip=(1, 0)), 400)],
        'happy': [(P(eyes='happy', mouth='grin'), 160),
                  (P(eyes='happy', mouth='grin', sx=1.12, sy=0.86, tip=(0, 1)), 100),        # anticipation
                  (P(eyes='happy', mouth='open', sx=0.9, sy=1.12, hop=3, tip=(0, 1)), 80),   # launch, tip lags
                  (P(eyes='happy', mouth='open', blush=2, hop=6, tip=(0, -1),
                     fx=[('sparkle', 0)], pop=1), 160),                                       # peak, fx pops
                  (P(eyes='happy', mouth='open', blush=2, sx=0.92, sy=1.1, hop=2, tip=(0, -1),
                     fx=[('sparkle', 0)]), 80),                                               # fall
                  (P(eyes='happy', mouth='grin', sx=1.14, sy=0.84, tip=(0, -1)), 100),        # land
                  (P(eyes='happy', mouth='grin', sx=0.97, sy=1.04, tip=(0, 1)), 80),          # overshoot
                  (P(eyes='happy', mouth='grin', fx=[('sparkle', 1)]), 200)],
        'surprised': [(P(eyes='shock', mouth='o', blush=0, sx=0.88, sy=1.14, hop=1, tip=(0, -1),
                         fx=[('bang',)], pop=1), 60),
                      (P(eyes='shock', mouth='o', blush=0, sx=0.9, sy=1.1, tip=(0, -1), fx=[('bang',)]), 300),
                      (P(eyes='open', mouth='dot', sx=1.06, sy=0.94, tip=(0, 1)), 120),
                      (P(eyes='open', mouth='dot'), 400)],
        'love': [(P(eyes='heart', mouth='smile', blush=2, tip=(1, 0), lean=-1, fx=[('hearts', 0)], pop=1), 120),
                 (P(eyes='heart', mouth='smile', blush=2, tip=(1, 0), lean=-1, fx=[('hearts', 0)]), 300),
                 (P(eyes='heart', mouth='smile', blush=2, tip=(-1, 0), lean=1, fx=[('hearts', 1)]), 400)],
        'sad': [(P(eyes='sad', mouth='frown', blush=0, sx=1.06, sy=0.9, face_dy=1, tip=(-1, 0),
                   fx=list(sad_extra)), 450),
                (P(eyes='sad', mouth='frown', blush=0, sx=1.08, sy=0.88, face_dy=1, tip=(-1, 0),
                   fx=list(sad_extra)), 450)],
        'crying': [(P(eyes='squeeze', mouth='shout', blush=2, sx=1.04, sy=0.94, tip=(0, 1), fx=[cry_fx]), 140),
                   (P(eyes='squeeze', mouth='open', blush=2, sx=1.08, sy=0.9, tip=(0, 1),
                      fx=[(cry_fx[0], cry_fx[1] + 1)]), 140)],
        'angry': [(P(eyes='annoyed', mouth='frown', blush=0, sx=1.1, sy=0.94, tint=ANGER,
                     tip=(0, -1), fx=[('vein',)], pop=1), 100),
                  (P(eyes='annoyed', mouth='frown', blush=0, sx=1.12, sy=0.92, tint=ANGER, tip=(0, -1)), 100),
                  (P(eyes='annoyed', mouth='frown', blush=0, sx=1.1, sy=0.94, tint=ANGER,
                     tip=(0, -1), fx=[('vein',)]), 300)],
        'sleepy': [(P(eyes='content', mouth='dot', lean=-1, tip=(1, 0), fx=[('zzz', 0)]), 600),
                   (P(eyes='content', mouth='o', lean=1, sx=1.04, sy=0.96, tip=(-1, 0), fx=[('zzz', 1)]), 600)],
        'proud': [(P(eyes='content', mouth='smile', sx=0.94, sy=1.08, face_dy=-1, tip=(0, -1),
                     fx=[('sparkle', 0)], pop=1), 120),
                  (P(eyes='content', mouth='smile', sx=0.94, sy=1.08, face_dy=-1, tip=(0, -1),
                     fx=[('sparkle', 0)]), 500),
                  (P(eyes='content', mouth='smile', sx=0.94, sy=1.08, face_dy=-1, tip=(0, -1),
                     fx=[('sparkle', 1)]), 500)],
        'singing': [(P(eyes='content', mouth='open', lean=-1, tip=(1, 0), fx=[('note', 0)], pop=1), 100),
                    (P(eyes='content', mouth='open', lean=-1, tip=(1, 0), fx=[('note', 0)]), 300),
                    (P(eyes='content', mouth='o', lean=1, tip=(-1, 0), fx=[('note', 2)]), 400)],
    }


CHARS = [
    ('mallang', MALLANG, ramp('#c9b4ea'), acting()),
    ('mungge', MUNGGE, ramp('#dfe8f7'), acting(cry_fx=('rain', 0), sad_extra=[('rain', 1)])),
    ('mong', MONG, ramp('#f1dcb4'), acting(default_eyes='half')),
]

if __name__ == '__main__':
    for name, body, r, act in CHARS:
        keys = []
        for emo, seq in act.items():
            frames = [render(body, r, p) for p, _ in seq]
            keys.append(frames[0] if emo not in ('happy', 'love', 'proud', 'singing') else frames[1 if emo != 'happy' else 3])
            gif(frames, [ms for _, ms in seq], f'{OUT}/{name}_{emo}.gif')
            if emo in ('happy', 'surprised', 'idle'):
                sheet([f.image() for f in frames], scale=4, bgs=('#f4efe6',)).save(f'{OUT}/{name}_{emo}_strip.png')
        sheet([k.image() for k in keys], scale=4, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/{name}_keys.png')
    print('ok')
