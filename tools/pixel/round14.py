"""Round 14: lessons from a master study (pro game sprites are tiny and economical).

What the study showed (the study copies themselves stay in refs/, not in the repo):
- characters are 16-28 px, 2-5 colours, one dark outline colour
- eyes can be negative space (holes showing the background) or 1-2 px
- appeal comes from silhouette, pose/gesture and one tiny prop, not from rendering

This file draws our own whale with those rules: ~24x16, 4 colours + blush, six poses.

usage: python round14.py OUT_DIR
"""
import sys
from PIL import Image
from pix import hex2rgb

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

PAL = {'M': '#5a1f33', 'K': '#1b2547', 'B': '#4f9df0', 'L': '#a9d8ff', 'W': '#eaf3ff', 'P': '#ff8fb1', 'S': '#8fd0ff',
       'Z': '#1b2547', 'Y': '#ffd84d', 'T': '#ff6f8a'}

BASE = [
    '..............KKK..KKK..',
    '.............KBBBKKBBBK.',
    '..............KBBBBBBK..',
    '...............KBBBBK...',
    '.....KKKKKK.....KBBBK...',
    '...KKBBBBBBKK...KBBBK...',
    '..KBLLBBBBBBBK.KBBBK....',
    '.KBLBBBBBBBBBBKBBBK.....',
    '.KBBBKBBBBKBBBBBBK......',
    '.KBBBKBBBBKBBBBBK.......',
    '.KBPBBBBBBBBPBBK........',
    '.KWWBBBKKBBBBBK.........',
    '..KWWWWWWWWWBBK.........',
    '...KKWWWWWWWKK..........',
    '.....KKKKKKK............',
]


def edit(rows, changes):
    """changes: {(x, y): ch}"""
    g = [list(r) for r in rows]
    for (x, y), ch in changes.items():
        g[y][x] = ch
    return [''.join(r) for r in g]


SPOUT = {(7, 1): 'S', (6, 2): 'S', (8, 2): 'S', (7, 3): 'S'}
SWIM = edit(BASE, SPOUT)
HAPPY = edit(BASE, {**{(5, 8): 'B', (5, 9): 'B', (10, 8): 'B', (10, 9): 'B',
                       (4, 9): 'K', (5, 8): 'K', (6, 9): 'K', (9, 9): 'K', (10, 8): 'K', (11, 9): 'K',
                       (7, 11): 'K', (8, 11): 'K', (7, 12): 'T', (8, 12): 'T'},
                    (6, 1): 'Y', (8, 0): 'T', (5, 2): 'P', (9, 2): 'Y'})
SCARED = edit(BASE, {(5, 8): 'W', (5, 9): 'K', (4, 8): 'W', (4, 9): 'W',
                     (10, 8): 'W', (10, 9): 'K', (9, 8): 'W', (9, 9): 'W',
                     (7, 11): 'K', (8, 11): 'B', (6, 11): 'B', (9, 11): 'K', (3, 10): 'B', (12, 10): 'B',
                     (19, 1): 'S', (20, 2): 'S'})
EAT = edit(BASE, {(1, 11): 'K', (2, 11): 'K', (3, 11): 'K', (4, 11): 'K',
                  (2, 12): 'M', (3, 12): 'T', (4, 12): 'K', (5, 8): 'K', (10, 8): 'K',
                  (5, 9): 'B', (10, 9): 'B', (4, 9): 'K', (6, 9): 'K', (9, 9): 'K', (11, 9): 'K',
                  (7, 11): 'B', (8, 11): 'B'})
SULK = [r[::-1] for r in edit(BASE, {(5, 8): 'B', (5, 9): 'K', (6, 9): 'K', (10, 8): 'B', (10, 9): 'B',
                                      (7, 11): 'B', (8, 11): 'K', (12, 10): 'B'})]
POSES = {
    'swim': SWIM,
    'happy': HAPPY,
    'sleep': [
        '.................Z.Z....',
        '..................Z.....',
        '.....KKKKKK.............',
        '...KKBBBBBBKK...........',
        '..KBLLBBBBBBBKKKK.......',
        '.KBLBBBBBBBBBBBBBK......',
        '.KBBBBBBBBBBBBBBBBK.....',
        '.KBBKKKBBKKKBBBBBBK.....',
        '.KBPBBBBBBBBPBBBBK.KK...',
        '.KWWBBBBKBBBBBBBKKBBK...',
        '..KWWWWWWWWWBBBBBBBK....',
        '...KKWWWWWWWKKKKKKK.....',
        '.....KKKKKKK............',
    ],
    'scared': SCARED,
    'sulk': SULK,
    'eat': [r + '....' for r in EAT[:9]] + [EAT[9] + '.Y..', EAT[10] + 'YYY.', EAT[11] + '.Y..'] + [r + '....' for r in EAT[12:]],
}


def render(rows, scale=1, pad=(4, 8)):
    w = max(len(r) for r in rows) + pad[0] * 2
    h = len(rows) + pad[1] * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in PAL:
                im.putpixel((x + pad[0], y + pad[1]), hex2rgb(PAL[ch]) + (255,))
    return im.resize((w * scale, h * scale), Image.NEAREST)


if __name__ == '__main__':
    names = list(POSES)
    tiles = [render(POSES[n]) for n in names]
    W = max(t.width for t in tiles) + 2; H = max(t.height for t in tiles) + 2
    for bg, tag in (('#d9c6ae', 'warm'), ('#24304d', 'night')):
        sheet = Image.new('RGBA', (W * 3, H * 2), hex2rgb(bg) + (255,))
        for i, t in enumerate(tiles):
            sheet.alpha_composite(t, ((i % 3) * W + (W - t.width) // 2, (i // 3) * H + (H - t.height) // 2))
        sheet.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(f'{OUT}/whale_poses_{tag}.png')
        sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(f'{OUT}/whale_poses_{tag}_x3.png')
    print('ok', names)
