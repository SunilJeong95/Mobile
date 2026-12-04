"""Round 17: 모스 from an open-model base + hand cleanup.

Pipeline: gen/generate.py (FLUX.2-klein-4B, Apache-2.0, local) -> gen/clean.py (real 64x64 grid, one outline)
-> this file: palette consolidation + hand edits (flower, nose/mouth, stray pixels), using the master-study
rules (one tinted outline, few tones per material, clean small face).

input:  art/concepts/round17/base_snapped.png (clean.py output of seed 5, kept in the repo)
usage:  python round17.py OUT_DIR
"""
import math
import os
import sys
from PIL import Image
from pix import hex2rgb

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = os.path.join(os.path.dirname(__file__), '..', '..', 'art', 'concepts', 'round17', 'base_snapped.png')
N = 64

PAL = {
    'K': '#2b1b14',                                            # outline (warm, not black)
    'd': '#5e3e2a', 'f': '#a56a48', 'o': '#bb835b', 'F': '#d39c6e', 'h': '#dcae80',   # fur deep..light
    'm': '#45702a', 'M': '#5f9230', 'n': '#8fbd3d',            # moss shadow / base / light
    'V': '#fbe7be', 'W': '#fff6e2',                            # cream / glint
    'T': '#ef848a', 'L': '#c46a6a',                            # blush / ear inner
    'P': '#f58fb0', 'p': '#d9628c', 'q': '#ffc4d8', 'Y': '#ffd65a', 'y': '#e8a63a',  # flower
}
# generated colour -> palette key (nearest by hand: every near-black becomes the outline)
MAP = {'#000000': 'K', '#000001': 'K', '#010000': 'K', '#000201': 'K', '#050000': 'K', '#040301': 'K',
       '#1a120c': 'K', '#634630': 'd', '#4b6f21': 'm', '#5e8d25': 'M', '#8eb93a': 'n', '#b5c061': 'n',
       '#a76c4b': 'f', '#9b8251': 'f', '#ad5c59': 'L', '#bc835c': 'o', '#cd996c': 'F', '#d7a172': 'F',
       '#d8a779': 'h', '#d9ab7d': 'h', '#ef848a': 'T', '#fbe7be': 'V', '#fcefd5': 'W'}


def load():
    im = Image.open(BASE).convert('RGBA')
    g = {}
    for y in range(N):
        for x in range(N):
            r, gg, b, a = im.getpixel((x, y))
            if a:
                g[(x, y)] = MAP['#%02x%02x%02x' % (r, gg, b)]
    return g


def outline(g):
    """every pixel touching transparency is the outline colour (keeps one clean line after edits)."""
    for (x, y) in list(g):
        if any((x + dx, y + dy) not in g for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            g[(x, y)] = 'K'


def flower(g, cx, cy):
    petals = set()
    for k in range(5):
        a = math.radians(-90 + 72 * k)
        px, py = cx + 3.4 * math.cos(a), cy + 3.4 * math.sin(a)
        for x in range(int(cx) - 7, int(cx) + 8):
            for y in range(int(cy) - 7, int(cy) + 8):
                if (x - px) ** 2 + (y - py) ** 2 <= 2.2 ** 2:
                    petals.add((x, y))
    centre = {(x, y) for x in range(int(cx) - 2, int(cx) + 3) for y in range(int(cy) - 2, int(cy) + 3)
              if (x - cx) ** 2 + (y - cy) ** 2 <= 1.7 ** 2}
    ring = {(x + dx, y + dy) for (x, y) in petals for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - petals
    for p in ring:
        g[p] = 'K'
    for (x, y) in petals:
        s = (x - cx) + (y - cy)
        g[(x, y)] = 'p' if s >= 3 else ('q' if s <= -5 else 'P')
    for (x, y) in centre:
        g[(x, y)] = 'y' if (x - cx) + (y - cy) > 0.5 else 'Y'
    for k in range(5):                                   # notches between petals
        a = math.radians(-90 + 36 + 72 * k)
        g[(round(cx + 4.3 * math.cos(a)), round(cy + 4.3 * math.sin(a)))] = 'K'


def edits(g):
    # 1) flower: clear the mushy generated one, redraw a clean 5-petal flower in the raised paw
    for x in range(9, 21):
        for y in range(33, 50):
            g.pop((x, y), None)
    # 2) nose + mouth: small dark nose with a glint, 'w' mouth, clean cream muzzle
    for x in range(28, 35):
        for y in range(34, 38):
            g[(x, y)] = 'V'
    for p in [(29, 34), (30, 34), (31, 34), (30, 35)]:
        g[p] = 'K'
    g[(29, 34)] = 'd'
    for p in [(30, 36), (29, 37), (31, 37)]:
        g[p] = 'K'
    # glint colour only belongs in the eyes: the pale paw wedge read as paper
    for p, c in list(g.items()):
        if c == 'W' and not (27 <= p[1] <= 32):
            g[p] = 'h'
    # 3) stray moss speckles on the legs and face become fur
    for p, c in list(g.items()):
        x, y = p
        if c in ('m', 'M', 'n') and y >= 30 and not (15 <= x <= 20 and 44 <= y <= 48):
            g[p] = 'f'
    outline(g)
    # stem from the flower into the paw, with a leaf; outlined only where it meets transparency
    stem = {(17, 44): 'M', (18, 45): 'M', (19, 46): 'M', (20, 46): 'M',
            (14, 46): 'n', (15, 46): 'n', (15, 47): 'M', (16, 47): 'M', (16, 45): 'M'}
    for p, c in stem.items():
        g[p] = c
    for (x, y) in stem:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in g:
                g[q] = 'K'
    flower(g, 15.5, 39.0)


def image(g):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for (x, y), c in g.items():
        im.putpixel((x, y), hex2rgb(PAL[c]) + (255,))
    return im


if __name__ == '__main__':
    g = load()
    edits(g)
    im = image(g)
    im.save(f'{OUT}/mos64_r17.png')
    base = Image.open(BASE).convert('RGBA')
    tiles = [base, im]
    for bg in ('#2a2633', '#8fb7d9'):
        t = Image.new('RGBA', (N, N), hex2rgb(bg) + (255,)); t.alpha_composite(im); tiles.append(t)
    sh = Image.new('RGBA', (len(tiles) * (N + 6), N + 6), hex2rgb('#f4efe6') + (255,))
    for i, t in enumerate(tiles):
        sh.alpha_composite(t, (i * (N + 6) + 3, 3))
    sh.resize((sh.width * 6, sh.height * 6), Image.NEAREST).save(f'{OUT}/mos64_r17_sheet.png')
    print('colours', len(set(g.values())))
