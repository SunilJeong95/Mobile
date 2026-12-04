"""Round 18: the 모스 growth family — baby, child and 8 adult branches.

Bases: gen/roster.py (FLUX.2-klein-4B, local) -> gen/clean.py at stage sizes (baby 38, child 48, adult 58 px)
-> art/concepts/round18/base/<form>.png (kept in the repo). This file finishes them:
- every form: near-black -> one warm outline colour, dangling outline dots removed, outline closed
- per-form hand edits (firefly: ground shadow removed, glowing fireflies and lantern)

usage: python round18.py OUT_DIR
"""
import os
import sys
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
HERE = os.path.dirname(__file__)
BASE = os.path.join(HERE, '..', '..', 'art', 'concepts', 'round18', 'base')
N = 64
INK = (43, 27, 20)
STAGES = ['baby', 'child']
ADULTS = ['bloom', 'mushroom', 'forest', 'adventurer', 'bookworm', 'chef', 'firefly', 'berry']
LABEL = {'baby': '아기', 'child': '어린이', 'bloom': '꽃정원', 'mushroom': '버섯잠꾸러기', 'forest': '숲지기',
         'adventurer': '잎사귀 모험가', 'bookworm': '책벌레', 'chef': '꼬마 요리사', 'firefly': '반딧불 밤산책',
         'berry': '열매 먹보'}


def load(name):
    im = Image.open(os.path.join(BASE, f'{name}.png')).convert('RGBA')
    return {(x, y): im.getpixel((x, y))[:3] for y in range(N) for x in range(N) if im.getpixel((x, y))[3]}


def lum(c):
    return 0.3 * c[0] + 0.6 * c[1] + 0.1 * c[2]


def finish(g):
    for p, c in g.items():
        if lum(c) < 45:
            g[p] = INK
    # outline dots that touch no coloured pixel are leftovers of the background
    while True:
        drop = [p for p, c in g.items() if c == INK and not any(
            (p[0] + dx, p[1] + dy) in g and g[(p[0] + dx, p[1] + dy)] != INK
            for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
        if not drop:
            break
        for p in drop:
            del g[p]
    for (x, y) in list(g):
        if any((x + dx, y + dy) not in g for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            g[(x, y)] = INK


def firefly(g):
    for p, c in list(g.items()):                          # grey ground shadow under the feet
        if p[1] >= 56 and abs(c[0] - c[2]) < 30 and 90 < lum(c) < 140 and c[2] > c[0]:
            del g[p]
    for (x, y) in list(g):                                 # now-loose rows under the feet
        if y >= 59 and not any((x, y - k) in g and g[(x, y - k)] != INK for k in (1, 2)):
            del g[(x, y)]
    finish(g)
    for p, c in list(g.items()):
        x, y = p
        cap = [g.get((x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        in_cap = sum(1 for q in cap if q and q[2] > q[0] and lum(q) < 110) >= 2
        if y <= 18 and c[0] > 150 and c[2] < 140 and in_cap:   # warm specks inside the cap = fireflies
            g[p] = (255, 236, 110)
        if 50 <= y <= 56 and x >= 44 and lum(c) > 200:   # lantern glass glows
            g[p] = (255, 226, 92) if y > 52 else (255, 246, 170)
    for (x, y) in [(9, 24), (55, 30), (57, 44), (10, 40), (52, 5)]:   # fireflies floating around
        g[(x, y)] = (255, 246, 150)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g.setdefault((x + dx, y + dy), (214, 178, 64))


EDITS = {'firefly': firefly}


def image(g):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for p, c in g.items():
        im.putpixel(p, c + (255,))
    return im


def build(name):
    g = load(name)
    (EDITS.get(name) or finish)(g)
    return image(g)


if __name__ == '__main__':
    from PIL import ImageDraw, ImageFont
    os.makedirs(OUT, exist_ok=True)
    ims = {n: build(n) for n in STAGES + ADULTS}
    for n, im in ims.items():
        im.save(f'{OUT}/{n}.png')
    try:
        font = ImageFont.truetype('/System/Library/Fonts/AppleSDGothicNeo.ttc', 22)
    except OSError:
        font = ImageFont.load_default()
    S, cell = 4, 64 * 4 + 20
    for tag, bg in (('light', (244, 239, 230)), ('dark', (36, 38, 51))):
        sh = Image.new('RGBA', (cell * 5, (cell + 30) * 2 + 10), bg + (255,))
        d = ImageDraw.Draw(sh)
        # row 0: baby, child, adults 6-8; row 1: adults 1-5
        layout = [('baby', 0, 0), ('child', 1, 0), ('chef', 2, 0), ('firefly', 3, 0), ('berry', 4, 0)] + \
                 [(a, i, 1) for i, a in enumerate(ADULTS[:5])]
        for n, cx, cy in layout:
            x0, y0 = cx * cell + 10, cy * (cell + 30) + 10
            sh.alpha_composite(ims[n].resize((64 * S, 64 * S), Image.NEAREST), (x0, y0))
            d.text((x0 + 4, y0 + 64 * S), LABEL[n], fill=(120, 110, 100) if tag == 'light' else (200, 200, 210), font=font)
        sh.save(f'{OUT}/family_{tag}.png')
    strip = Image.new('RGBA', (66 * 10, 66), (244, 239, 230, 255))
    for i, n in enumerate(STAGES + ADULTS):
        strip.alpha_composite(ims[n], (i * 66 + 1, 1))
    strip.save(f'{OUT}/family_1x.png')
    print('ok', len(ims))
