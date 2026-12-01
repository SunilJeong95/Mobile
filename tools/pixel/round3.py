"""Round 3: hand-authored silhouettes (clean curve steps) + breathing animation.

Silhouettes are given as per-row spans so every curve step is chosen by hand
(steps like 2-1-1-1-0-1 instead of the ragged steps ellipses produce).

usage: python round3.py OUT_DIR
"""
import sys
from PIL import Image
from pix import (Sprite, ramp, body_shade, face, qa, silhouette, sheet, EXPRESSIONS)

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def from_widths(widths, cx2=31, c='#000000'):
    """widths: {y: w} centred on x = cx2/2 (cx2 = x0 + x1)."""
    s = Sprite()
    for y, w in widths.items():
        x0 = (cx2 - w + 1) // 2
        for x in range(x0, x0 + w):
            s.set(x, y, c)
    return s


def from_rows(rows, oy, c='#000000'):
    s = Sprite()
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == '#':
                s.set(i, oy + j, c)
    return s


def fill(mask, colour):
    for k in mask.px:
        mask.px[k] = colour
    return mask


# ---------- C. 말랑 : gumdrop jelly ----------
MALLANG_W = {9: 6, 10: 10, 11: 12, 12: 14, 13: 16, 14: 16, 15: 18, 16: 18, 17: 20, 18: 20,
             19: 20, 20: 22, 21: 22, 22: 22, 23: 22, 24: 22, 25: 22, 26: 20, 27: 18, 28: 14}


def mallang(expr):
    r = ramp('#c9b4ea')
    s = fill(from_widths(MALLANG_W), r['base'])
    body_shade(s, r, 15.5, 19.5, 11, 10)
    s.rows(16, 7, ['.#', '#.'], {'#': r['base']})        # curl on top
    s.set(17, 7, r['sh'])
    s.outline(r['line'], lit_c=r['deep'])
    face(s, expr, 11, 19, 19, 15, 23, r['sh'])
    st = ramp('#ffe27a')
    s.rows(19, 25, ['.s.', 'shs', '.s.'], {'s': st['base'], 'h': st['hi']})
    return s


# ---------- A. 몽 : sleepy fluff with sprout ----------
MONG_W = {11: 8, 12: 12, 13: 16, 14: 18, 15: 20, 16: 20, 17: 22, 18: 22, 19: 22, 20: 22,
          21: 22, 22: 22, 23: 22, 24: 22, 25: 22, 26: 20, 27: 18, 28: 14}


def mong(expr):
    r = ramp('#f1dcb4')
    s = fill(from_widths(MONG_W), r['base'])
    # fluffy tufts: notch the top edge
    for x in (11, 20):
        s.px.pop((x, 12), None)
    s.set(14, 10, r['base']); s.set(17, 10, r['base'])
    body_shade(s, r, 15.5, 19.5, 12.5, 10.5)
    for x in (10, 11, 20, 21):
        s.set(x, 29, r['deep'])
    g = ramp('#8cc970')
    s.set(15, 10, g['sh']); s.set(15, 9, g['sh']); s.set(16, 8, g['sh'])
    s.rows(11, 5, ['.gg......', 'gggg..gg.', '.gghs.ggg', '...sss.s.'],
           {'g': g['base'], 's': g['sh'], 'h': g['hi']})
    s.outline(r['line'], lit_c=r['deep'])
    face(s, 'sleepy' if expr == 'normal' else expr, 11, 18, 19, 14, 23, r['sh'])
    return s


# ---------- E. 뭉게 : crybaby cloud ----------
MUNGGE = [
    '..............######............',
    '............##########..........',
    '...........############.........',
    '.....####..############..####...',
    '...########################.....',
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


def mungge(expr):
    r = ramp('#dfe8f7')
    rows = [row[:31].ljust(32, '.') for row in MUNGGE]
    rows[3] = '.....####..############..####...'
    rows[4] = '...##########################...'
    s = fill(from_rows(rows, 13), r['base'])
    s.clean()
    body_shade(s, r, 15.5, 20, 14, 8)
    s.outline(r['line'], lit_c=r['deep'])
    face(s, expr, 10, 18, 19, 14, 23, r['sh'])
    d = ramp('#7fb4ec')
    if expr == 'sad':                       # it rains when it cries
        for x, y in ((9, 29), (15, 30), (21, 29), (12, 31), (18, 31)):
            s.set(x, y, d['base'])
        for x, y in ((9, 30), (21, 30)):
            s.set(x, y, d['sh'])
    elif expr == 'surprised':
        s.rows(26, 9, ['.d.', 'ddd', 'dhd', '.d.'], {'d': d['base'], 'h': d['hi']})
    return s


def breathe(s, pivot=21):
    """frame 2 of idle: everything above the pivot sinks 1px (squash)."""
    t = Sprite(s.w, s.h)
    for (x, y), c in s.px.items():
        if y < pivot:
            t.set(x, y + 1, c)
        else:
            t.set(x, y, c)
    for (x, y), c in s.px.items():          # keep the pivot row (fills the gap)
        if y == pivot - 1 and (x, y + 1) not in t.px:
            t.set(x, y + 1, c)
    return t


CHARS = [('C_mallang', mallang), ('A_mong', mong), ('E_mungge', mungge)]

if __name__ == '__main__':
    bases = []
    for name, fn in CHARS:
        frames = [fn(e) for e in EXPRESSIONS]
        frames[0].image().save(f'{OUT}/{name}.png')
        sheet([f.image() for f in frames], scale=6, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/{name}_expr.png')
        idle = [frames[0], breathe(frames[0])]
        sheet([f.image() for f in idle], scale=6, bgs=('#f4efe6',)).save(f'{OUT}/{name}_idle.png')
        ims = [f.image().resize((128, 128), Image.NEAREST) for f in idle]
        bg = [Image.new('RGBA', (128, 128), (244, 239, 230, 255)) for _ in ims]
        for b, i in zip(bg, ims):
            b.alpha_composite(i)
        bg[0].save(f'{OUT}/{name}_idle.gif', save_all=True, append_images=bg[1:], duration=450, loop=0)
        bases.append(frames[0])
        print(name, qa(frames[0]))
    sheet([b.image() for b in bases], scale=6, busy=True).save(f'{OUT}/round3_sheet.png')
    sheet([silhouette(b).image() for b in bases], scale=4, bgs=('#f4efe6',)).save(f'{OUT}/round3_silhouettes.png')
    sheet([b.image() for b in bases], scale=3, pad=6, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/round3_small.png')
