"""Round 4: expression acting for 말랑 with the rig (eyes, mouth, body pose, effects, timing).

usage: python round4.py OUT_DIR
"""
import sys
from PIL import Image
from pix import ramp, sheet
from rig_r4 import Body, render, gif  # frozen rig used for round 4

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

MALLANG = Body([6, 10, 12, 14, 16, 16, 18, 18, 20, 20, 20, 22, 22, 22, 22, 22, 22, 20, 18, 14],
               base_bottom=28, curl=True)
R = ramp('#c9b4ea')


def P(**k):
    return k


# each emotion: list of (pose, ms). First pose is the key pose.
ACTING = {
    'idle': [(P(), 250), (P(sx=1.05, sy=0.95), 250), (P(), 250), (P(sx=1.05, sy=0.95), 250),
             (P(eyes='blink'), 100)],
    'happy': [(P(eyes='happy', mouth='grin', blush=1), 160),
              (P(eyes='happy', mouth='grin', blush=1, sx=1.12, sy=0.86), 100),          # anticipation
              (P(eyes='happy', mouth='open', blush=1, sx=0.9, sy=1.12, hop=3), 80),     # launch (stretch)
              (P(eyes='happy', mouth='open', blush=2, hop=6, fx=[('sparkle', 0)]), 160),  # hang at peak
              (P(eyes='happy', mouth='open', blush=1, sx=0.92, sy=1.08, hop=2), 80),    # fall (stretch)
              (P(eyes='happy', mouth='grin', blush=1, sx=1.14, sy=0.84), 100),          # land (squash)
              (P(eyes='happy', mouth='grin', blush=1, sx=0.97, sy=1.04), 80),           # overshoot
              (P(eyes='happy', mouth='grin', blush=1, fx=[('sparkle', 1)]), 200)],      # settle
    'love': [(P(eyes='heart', mouth='smile', blush=2, fx=[('hearts', 0)]), 300),
             (P(eyes='heart', mouth='smile', blush=2, sx=1.05, sy=0.95, fx=[('hearts', 1)]), 300)],
    'sad': [(P(eyes='sad', mouth='frown', blush=0, sx=1.06, sy=0.9, face_dy=1), 450),
            (P(eyes='sad', mouth='frown', blush=0, sx=1.08, sy=0.88, face_dy=1), 450)],
    'teary': [(P(eyes='teary', mouth='wobble', blush=1, sx=1.04, sy=0.94), 120),
              (P(eyes='teary', mouth='wobble', blush=1, sx=1.04, sy=0.94, lean=1), 120)],
    'crying': [(P(eyes='squeeze', mouth='shout', blush=2, sx=1.04, sy=0.94, fx=[('tears', 3)]), 140),
               (P(eyes='squeeze', mouth='open', blush=2, sx=1.08, sy=0.9, fx=[('tears', 4)]), 140)],
    'surprised': [(P(eyes='shock', mouth='o', blush=0, sx=0.88, sy=1.14, hop=1, fx=[('bang',)]), 60),
                  (P(eyes='shock', mouth='o', blush=0, sx=0.9, sy=1.1, fx=[('bang',)]), 300),
                  (P(eyes='open', mouth='dot', sx=1.06, sy=0.94), 120),
                  (P(eyes='open', mouth='dot'), 400)],
    'scared': [(P(eyes='shock', mouth='wobble', blush=0, sx=0.92, sy=1.0, tint=(8, -0.03, 0.02),
                 fx=[('sweat', 1)]), 90),
               (P(eyes='shock', mouth='wobble', blush=0, sx=0.92, sy=1.0, lean=1, tint=(8, -0.03, 0.02),
                  fx=[('sweat', 1)]), 90)],
    'angry': [(P(eyes='annoyed', mouth='frown', blush=0, sx=1.1, sy=0.94, tint=(28, 0.1, 0.0),
                 fx=[('vein',)]), 100),
              (P(eyes='annoyed', mouth='frown', blush=0, sx=1.12, sy=0.92, tint=(28, 0.1, 0.0)), 100),
              (P(eyes='annoyed', mouth='frown', blush=0, sx=1.1, sy=0.94, tint=(28, 0.1, 0.0),
                 fx=[('vein',)]), 300)],
    'sulky': [(P(eyes='glance', look=(-1, 0), mouth='pout', blush=2, sx=1.1, sy=0.96, lean=-1), 500),
              (P(eyes='glance', look=(-1, 0), mouth='pout', blush=2, sx=1.12, sy=0.95, lean=-1), 500)],
    'sleepy': [(P(eyes='content', mouth='dot', lean=-1, fx=[('zzz', 0)]), 600),
               (P(eyes='content', mouth='o', lean=1, sx=1.04, sy=0.96, fx=[('zzz', 1)]), 600)],
    'hungry': [(P(eyes='look_up', look=(0, -1), mouth='open', fx=[('drool',)]), 400),
               (P(eyes='open', look=(0, -1), mouth='open', sx=1.04, sy=0.96, fx=[('drool',)]), 400)],
    'eating': [(P(eyes='content', mouth='chomp', blush=2), 150),
               (P(eyes='content', mouth='dot', blush=2, sx=1.06, sy=0.94), 150)],
    'curious': [(P(eyes='open', look=(1, 0), mouth='dot', lean=2, fx=[('question',)]), 600),
                (P(eyes='open', look=(1, -1), mouth='o', lean=2, fx=[('question',)]), 400)],
    'determined': [(P(eyes='determined', mouth='dot', lean=1, sx=0.96, sy=1.04), 120),
                   (P(eyes='determined', mouth='dot', lean=1, sx=0.98, sy=1.02), 120),
                   (P(eyes='determined', mouth='dot', lean=1, sx=0.96, sy=1.04), 400)],
    'dizzy': [(P(eyes='dizzy', mouth='wobble', lean=-2, fx=[('stars', 0)]), 100),
              (P(eyes='dizzy', mouth='wobble', lean=0, fx=[('stars', 1)]), 100),
              (P(eyes='dizzy', mouth='wobble', lean=2, fx=[('stars', 0)]), 100),
              (P(eyes='dizzy', mouth='wobble', lean=0, fx=[('stars', 1)]), 100)],
    'gloomy': [(P(eyes='half', mouth='frown', blush=0, sx=1.1, sy=0.86, face_dy=1,
                 tint=(10, -0.08, -0.08), fx=[('gloom',)]), 800)],
    'proud': [(P(eyes='content', mouth='cat', sx=0.94, sy=1.06, fx=[('sparkle', 0)]), 500),
              (P(eyes='content', mouth='cat', sx=0.94, sy=1.06, fx=[('sparkle', 1)]), 500)],
    'singing': [(P(eyes='content', mouth='o', lean=-1, fx=[('note', 0)]), 300),
                (P(eyes='content', mouth='smile', lean=1, fx=[('note', 2)]), 300)],
}

if __name__ == '__main__':
    keys = []
    for name, seq in ACTING.items():
        frames = [render(MALLANG, R, p) for p, _ in seq]
        keys.append(frames[0])
        sheet([f.image() for f in frames], scale=5, bgs=('#f4efe6',)).save(f'{OUT}/act_{name}.png')
        gif(frames, [ms for _, ms in seq], f'{OUT}/act_{name}.gif')
    half = (len(keys) + 1) // 2
    sheet([k.image() for k in keys[:half]], scale=5, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/keys_1.png')
    sheet([k.image() for k in keys[half:]], scale=5, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/keys_2.png')
    sheet([k.image() for k in keys], scale=2, pad=4, bgs=('#f4efe6',)).save(f'{OUT}/keys_small.png')
    print('emotions:', list(ACTING))
