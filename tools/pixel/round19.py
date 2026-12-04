"""Round 19: four more growth families, each with one marker that survives every stage.

| family | species | marker |
| 구름 gureum | lavender bunny | small cloud on the head |
| 호롱 horong | orange tabby kitten | paper lantern on the tail tip |
| 눈송이 nunsong | penguin | snowflake hairpin |
| 도토리 dotori | grey dwarf hamster | acorn-cap hat |

Bases: gen/roster.py -> gen/cutout.py (isnet-anime mask) -> gen/clean.py at stage sizes
-> art/concepts/round19/base/<family>_<form>.png. This file finishes them with round 18's rules
(warm outline, background leftovers removed) plus hand fixes where the snap lost the marker or a prop.

usage: python round19.py OUT_DIR
"""
import math
import os
import sys
from PIL import Image
from round18 import N, INK, image, lum

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = os.path.join(os.path.dirname(__file__), '..', '..', 'art', 'concepts', 'round19', 'base')
FAMILIES = {
    'gureum': ['baby', 'child', 'rainbow', 'raincloud'],
    'horong': ['baby', 'child', 'moonmage', 'angler'],
    'nunsong': ['baby', 'child', 'skater', 'icecream'],
    'dotori': ['baby', 'child', 'explorer', 'baker'],
}
LABEL = {'gureum': '구름', 'horong': '호롱', 'nunsong': '눈송이', 'dotori': '도토리',
         'baby': '아기', 'child': '어린이', 'rainbow': '무지개', 'raincloud': '비구름', 'moonmage': '달빛 마법사',
         'angler': '낚시꾼', 'skater': '스케이터', 'icecream': '아이스크림 가게', 'explorer': '탐험가', 'baker': '빵집'}


def finish(g):
    """round 18's finish, fixed: only true near-black becomes the outline (a navy penguin body stays
    navy), and only outline dots on the silhouette edge can be removed (pupils stay solid)."""
    for p, c in g.items():
        if max(c) < 40:
            g[p] = INK
    while True:
        drop = [p for p, c in g.items() if c == INK
                and any((p[0] + dx, p[1] + dy) not in g for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                and not any((p[0] + dx, p[1] + dy) in g and g[(p[0] + dx, p[1] + dy)] != INK
                            for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
        if not drop:
            break
        for p in drop:
            del g[p]
    for (x, y) in list(g):
        if any((x + dx, y + dy) not in g for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            g[(x, y)] = INK


def load(name):
    im = Image.open(os.path.join(BASE, f'{name}.png')).convert('RGBA')
    return {(x, y): im.getpixel((x, y))[:3] for y in range(N) for x in range(N) if im.getpixel((x, y))[3]}


def is_white(c):
    return min(c) > 215 and c[2] - c[1] < 12


CLOUD_M = ['.......KKKK.....',
           '..KKK.KWWWWK....',
           '.KWWWKWWWWWWKKK.',
           '.KWWWWWWWWWWWWWK',
           'KWWWWWWWWWWWWWWK',
           'KWWWWWWWWWWWWWWK',
           'KSSWWWWWWWWWWSSK',
           '.KSSSSSSSSSSSSK.',
           '..KKKKKKKKKKKK..']
CLOUD_S = ['...KK.KKK..',
           '..KWWKWWWK.',
           '.KWWWWWWWWK',
           '.KWWWWWWWWK',
           '.KSSSSSSSSK',
           '..KKKKKKKK.']


def cloud_marker(g, grey=False):
    """replace the smeared generated cloud with a hand-drawn 3-bump cloud (the family marker)."""
    top = min(y for _, y in g)
    cloud = [p for p, c in g.items() if p[1] < top + 16 and is_white(c)]
    if not cloud:
        return
    xs, ys = [p[0] for p in cloud], [p[1] for p in cloud]
    cx, bottom = (min(xs) + max(xs) + 1) // 2, max(ys) + 1
    stamp = CLOUD_M if max(xs) - min(xs) >= 12 else CLOUD_S
    fill, shade = ((214, 217, 228), (166, 172, 190)) if grey else ((255, 255, 255), (200, 218, 245))
    for p in cloud:
        del g[p]
    finish(g)
    x0, y0 = cx - len(stamp[0]) // 2, bottom - len(stamp) + 1
    for j, row in enumerate(stamp):
        for i, ch in enumerate(row):
            if ch != '.':
                g[(x0 + i, y0 + j)] = {'K': INK, 'W': fill, 'S': shade}[ch]
    if grey:                                                    # rain drops falling past the ears
        for (x, y) in [(x0 - 2, y0 + 5), (x0 - 2, y0 + 6), (x0 + len(stamp[0]) + 1, y0 + 6),
                       (x0 + len(stamp[0]) + 1, y0 + 7)]:
            if (x, y) not in g:
                g[(x, y)] = (110, 170, 240)


def rainbow_scarf(g):
    """the snap muddied the thin stripes: repaint the scarf in horizontal rainbow bands."""
    cols = [(232, 72, 72), (246, 170, 60), (246, 214, 74), (98, 192, 92), (80, 140, 230)]
    scarf = [p for p, c in g.items() if 38 <= p[1] <= 56 and c != INK and
             (max(c) - min(c)) / max(max(c), 1) > 0.18 and not (c[2] > c[1] + 15 and c[0] > c[1])]
    rows = sorted({p[1] for p in scarf})
    for p in scarf:
        g[p] = cols[min(4, rows.index(p[1]) * 5 // max(1, len(rows)))]


def gureum(form):
    def fix(g):
        finish(g)
        cloud_marker(g, grey=(form == 'raincloud'))
        if form == 'rainbow':
            rainbow_scarf(g)
    return fix


EDITS = {f'gureum_{f}': gureum(f) for f in FAMILIES['gureum']}


def build(name):
    g = load(name)
    (EDITS.get(name) or finish)(g)
    return image(g)


if __name__ == '__main__':
    from PIL import ImageDraw, ImageFont
    os.makedirs(OUT, exist_ok=True)
    try:
        font = ImageFont.truetype('/System/Library/Fonts/AppleSDGothicNeo.ttc', 22)
    except OSError:
        font = ImageFont.load_default()
    S, cell = 4, 64 * 4 + 20
    ims = {}
    for fam, forms in FAMILIES.items():
        for f in forms:
            ims[f'{fam}_{f}'] = build(f'{fam}_{f}')
            ims[f'{fam}_{f}'].save(f'{OUT}/{fam}_{f}.png')
    for tag, bg, fg in (('light', (244, 239, 230), (120, 110, 100)), ('dark', (36, 38, 51), (200, 200, 210))):
        sh = Image.new('RGBA', (cell * 4 + 120, (cell + 30) * 4 + 10), bg + (255,))
        d = ImageDraw.Draw(sh)
        for j, (fam, forms) in enumerate(FAMILIES.items()):
            y0 = j * (cell + 30) + 10
            d.text((10, y0 + 110), LABEL[fam], fill=fg, font=font)
            for i, f in enumerate(forms):
                x0 = 120 + i * cell
                sh.alpha_composite(ims[f'{fam}_{f}'].resize((64 * S, 64 * S), Image.NEAREST), (x0, y0))
                d.text((x0 + 4, y0 + 64 * S), LABEL[f], fill=fg, font=font)
        sh.save(f'{OUT}/families_{tag}.png')
    print('ok', len(ims))
