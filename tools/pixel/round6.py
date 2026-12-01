"""Round 6: partial-body acting (poke dent, melt), blink in-betweens,
mood star (signature), and mallang growth stages with three adult branches.

usage: python round6.py OUT_DIR
"""
import sys
from pix import ramp, sheet, silhouette
from rig import Body, render, gif, curl_topper, twin_curl_topper, GLOOM

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
R = ramp('#c9b4ea')

# ---- signature: the star inside the jelly changes colour with mood ----
MOOD = {'calm': ramp('#ffe27a'), 'happy': ramp('#ffd04d'), 'sad': ramp('#8fc3f0'),
        'angry': ramp('#ff6b6b'), 'love': ramp('#ff8fb1'), 'gloom': ramp('#a7a3b8')}


def star(size=3):
    def draw(s, rows, top, bottom, pose):
        m = MOOD[pose.get('mood', 'calm')]
        y = bottom - 3 if size >= 3 else bottom - 2        # low on the belly, clear of the blush
        a, b = rows[y]
        x = (a + b) // 2 + 3
        if size >= 3:
            for p in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)):
                s.set(x + p[0], y + p[1], m['base'])
            s.set(x + 1, y + 1, m['hi'])
        else:
            s.set(x + 1, y + 1, m['base'])
    return draw


# ---- growth stages (per-row widths, top row first) ----
STAGES = {
    'baby':   Body(widths=[4, 8, 10, 12, 12, 14, 14, 14, 14, 14, 12, 8], base_bottom=28,
                   topper=curl_topper, eye_gap=3.5, face_frac=0.5),
    'child':  Body(widths=[6, 8, 12, 14, 14, 16, 16, 18, 18, 18, 18, 18, 16, 14, 10], base_bottom=28,
                   topper=curl_topper, eye_gap=4, face_frac=0.48),
    'adult':  Body(widths=[6, 10, 12, 14, 16, 16, 18, 18, 20, 20, 20, 22, 22, 22, 22, 22, 22, 20, 18, 14],
                   base_bottom=28, topper=curl_topper),
    'adult_calm': Body(widths=[8, 14, 18, 20, 22, 24, 24, 26, 26, 26, 26, 26, 24, 20], base_bottom=28,
                       topper=curl_topper, eye_gap=5, face_frac=0.52, shade_pad=(1.0, 1.5)),
    'adult_lively': Body(widths=[4, 8, 10, 12, 12, 14, 14, 16, 16, 18, 18, 18, 20, 20, 20, 20, 20, 20, 20,
                                 18, 16, 12], base_bottom=28, topper=twin_curl_topper, eye_gap=4.5,
                         face_frac=0.42),
}
STAGE_POSE = {'baby': {}, 'child': {}, 'adult': {}, 'adult_calm': {'eyes': 'content', 'tip': (-1, 0)},
              'adult_lively': {'eyes': 'open', 'mouth': 'smile', 'tip': (0, -1)}}
STAR = {'baby': star(1), 'child': star(3), 'adult': star(3), 'adult_calm': star(3), 'adult_lively': star(3)}


def P(**k):
    return k


ADULT = STAGES['adult']
ACT = {
    'blink': [(P(), 1200), (P(eyes='half'), 50), (P(eyes='blink'), 70), (P(eyes='half'), 50), (P(), 900),
              (P(eyes='half'), 50), (P(eyes='blink'), 70), (P(eyes='half'), 50)],
    'poke': [(P(), 300),
             (P(eyes='squeeze', mouth='wobble', dent=(1, 0.55, 3), lean=-1, tip=(1, 0),
                fx=[('poke', 1)], pop=1), 80),                                                     # impact
             (P(eyes='squeeze', mouth='wobble', dent=(1, 0.55, 2), lean=-2, sx=0.96, tip=(1, 0),
                fx=[('poke', 1)]), 90),                                                            # pushed
             (P(eyes='open', mouth='o', lean=1, sx=1.04, tip=(-1, 0)), 90),                        # rebound
             (P(eyes='happy', mouth='grin', blush=2, sx=0.97, sy=1.04, tip=(0, -1), mood='happy'), 120),
             (P(eyes='happy', mouth='grin', blush=2, sx=1.03, sy=0.97, tip=(0, 1), mood='happy'), 120),
             (P(eyes='happy', mouth='grin', blush=2, mood='happy'), 400)],                         # giggle
    'gloomy': [(P(), 300),
               (P(eyes='half', mouth='frown', blush=0, sy=0.94, tint=GLOOM, mood='gloom', tip=(-1, 0)), 300),
               (P(eyes='half', mouth='frown', blush=0, sy=0.88, melt=1, face_dy=1, tint=GLOOM, mood='gloom',
                  tip=(-1, 0)), 300),
               (P(eyes='half', mouth='frown', blush=0, sy=0.82, sx=1.04, melt=2, face_dy=1, tint=GLOOM,
                  mood='gloom', tip=(0, 1), fx=[('gloom',)], pop=1), 120),
               (P(eyes='half', mouth='frown', blush=0, sy=0.82, sx=1.04, melt=2, face_dy=1, tint=GLOOM,
                  mood='gloom', tip=(0, 1), fx=[('gloom',)]), 900)],
    'sad': [(P(eyes='sad', mouth='frown', blush=0, sx=1.04, sy=0.9, melt=1, face_dy=1, tip=(-1, 0), mood='sad'),
             450),
            (P(eyes='teary', mouth='wobble', blush=0, sx=1.06, sy=0.88, melt=1, face_dy=1, tip=(-1, 0),
               mood='sad'), 450)],
    'angry': [(P(eyes='annoyed', mouth='frown', blush=0, sx=1.1, sy=0.94, mood='angry', tip=(0, -1),
                 fx=[('vein',)], pop=1), 100),
              (P(eyes='annoyed', mouth='frown', blush=0, sx=1.12, sy=0.92, mood='angry', tip=(0, -1)), 100),
              (P(eyes='annoyed', mouth='frown', blush=0, sx=1.1, sy=0.94, mood='angry', tip=(0, -1),
                 fx=[('vein',)]), 300)],
    'love': [(P(eyes='heart', mouth='smile', blush=2, mood='love', tip=(1, 0), lean=-1, fx=[('hearts', 0)],
                pop=1), 120),
             (P(eyes='heart', mouth='smile', blush=2, mood='love', tip=(1, 0), lean=-1, fx=[('hearts', 0)]), 300),
             (P(eyes='heart', mouth='smile', blush=2, mood='love', tip=(-1, 0), lean=1, fx=[('hearts', 1)]), 400)],
}

if __name__ == '__main__':
    # acting strips + gifs (adult)
    for name, seq in ACT.items():
        frames = [render(ADULT, R, p, extras=STAR['adult']) for p, _ in seq]
        gif(frames, [ms for _, ms in seq], f'{OUT}/act_{name}.gif')
        sheet([f.image() for f in frames], scale=4, bgs=('#f4efe6',)).save(f'{OUT}/act_{name}_strip.png')
    # mood star
    moods = [render(ADULT, R, P(**{'mood': m, 'eyes': e, 'mouth': mo, 'blush': b}), extras=STAR['adult'])
             for m, e, mo, b in (('calm', 'open', 'dot', 1), ('happy', 'happy', 'grin', 1),
                                 ('sad', 'sad', 'frown', 0), ('angry', 'annoyed', 'frown', 0),
                                 ('love', 'heart', 'smile', 2), ('gloom', 'half', 'frown', 0))]
    sheet([m.image() for m in moods], scale=4, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/mood_star.png')
    # growth line
    growth = [render(STAGES[k], R, P(**STAGE_POSE[k]), extras=STAR[k]) for k in STAGES]
    sheet([g.image() for g in growth], scale=4, busy=True).save(f'{OUT}/growth.png')
    sheet([silhouette(g).image() for g in growth], scale=3, bgs=('#f4efe6',)).save(f'{OUT}/growth_silhouettes.png')
    for k, g in zip(STAGES, growth):
        idle = [g, render(STAGES[k], R, P(sx=1.05, sy=0.95, tip=(0, 1), **{kk: v for kk, v in STAGE_POSE[k].items()
                                                                             if kk != 'tip'}), extras=STAR[k])]
        gif(idle, [300, 300], f'{OUT}/growth_{k}_idle.gif')
    print('ok')
