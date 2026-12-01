"""Round 12: hand-placed pixels in the manner of classic Digimon sprites.

Silhouette drawn row by row by hand, 3/4 view with a pose, black outline,
interior anatomy lines, flat base + hand-placed shadow and highlight clusters.

usage: python round12.py OUT_DIR
"""
import sys
from hd import Canvas, sheet

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

K = '#1a1420'      # outline / interior line

# whale mung: swimming to the left, near fin waving, tail curled up
# palette chars: K line, B body, b shadow, D deep shadow, L light, W belly, w belly shadow,
#                E eye dark, I iris, H eye shine, P blush, M mouth inside, T tongue, S spout, s spout dark
MUNG = [
    '................................',
    '........S.S.S...................',
    '.........sSs...............KKK..',
    '..........S...........KK..KLBbK.',
    '..........S..........KLBK.KBBbK.',
    '.....................KBBbKKBbbK.',
    '......................KBbbbbbK..',
    '.......KKKKKKK.........KBbbbK...',
    '.....KKLLLBBBBKK.......KBbbK....',
    '....KLLLBBBBBBBBK.....KBbbK.....',
    '...KLLBBBBBBBBBBBK...KBBbbK.....',
    '..KLBBBBBBBBBBBBBBKKKBBbbK......',
    '..KLBBBBBBBBBBBBBBBBBBBbbK......',
    '.KLBBBKKBBBBBKKBBBBBBBbbK.......',
    '.KLBBKHKKBBBKHKBBBBBBbbbK.......',
    '.KBBBKIIKBBBKIKBBBBBBbbK........',
    '.KBPPBKKBBBBBKBPPBBBbbbK........',
    '.KBBBBBBBBBBBBBBBBBbbbK.........',
    '.KKKBBBBBBBBBBBBBBbbbbK.........',
    '..KMKKKKKBBBBBBBBbbbbK..........',
    '..KTMWWWWKKKKKKKKbbbK...........',
    '..KKKWWwWWwWWwWWWKbK............',
    '...KWWWwWWwWWwWWWKK.............',
    '..KKKWWWWWWWWWWWK...............',
    '.KBBKKwWWWWWWwKK................',
    'KBBbbKKKKKKKKK..................',
    'KBbbK...........................',
    '.KKK............................',
]

PAL = {
    'K': K, 'B': '#4fa3ff', 'b': '#2f78db', 'D': '#1f4fa6', 'L': '#a9d8ff',
    'W': '#f3f8ff', 'w': '#c4d8f2', 'E': '#1a1420', 'I': '#3a6fc4', 'H': '#ffffff',
    'P': '#ff8fb1', 'M': '#a8324e', 'T': '#ff8fa3', 'S': '#a9e0ff', 's': '#5fb4f0',
}


def draw(grid, pal, size=32, ox=0, oy=2):
    cv = Canvas(size)
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch in pal:
                cv.set(ox + i, oy + j, pal[ch])
    return cv


if __name__ == '__main__':
    m = draw(MUNG, PAL)
    m.image().save(f'{OUT}/mung32.png')
    sheet([m.image()], scale=12, tile=32).save(f'{OUT}/mung32_big.png')
    print('ok')
