"""Round 2: six candidates x five expressions, with QA numbers.

usage: python round2.py OUT_DIR
"""
import sys
from pix import (Sprite, ramp, merge, body_shade, face, qa, silhouette, sheet,
                 EXPRESSIONS)

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def finish(s, r):
    s.outline(r['line'], lit_c=r['deep'])
    return s


# A. 몽: sleepy fluff with a sprout (signature: the sprout grows with each stage)
def mong(expr):
    r = ramp('#f1dcb4')
    s = Sprite()
    s.ellipse(16, 20.5, 10.5, 8.8, r['base'])
    for x in range(32):
        s.px.pop((x, 29), None)
    s.clean()
    body_shade(s, r, 16, 20.5, 10.5, 8.8)
    for x in (10, 11, 20, 21):
        s.set(x, 29, r['deep'])
    s.set(5, 23, r['sh']); s.set(26, 23, r['sh'])          # arm nubs
    s.set(5, 22, r['base']); s.set(26, 22, r['sh'])
    g = ramp('#8cc970')
    for y in (9, 10, 11):
        s.set(16, y, g['sh'])
    s.rows(12, 6, ['.gg.....', 'gggg.gg.', '.gghsggg', '...ssss.'],
           {'g': g['base'], 's': g['sh'], 'h': g['hi']})
    finish(s, r)
    face(s, 'sleepy' if expr == 'normal' else expr, 11, 19, 19, 15, 23, r['sh'])
    return s


# B. 콩: timid lop-eared bean with a yellow scarf (signature: scarf)
def kong(expr):
    r = ramp('#cddbe8')
    ears = Sprite()
    for cx in (6.5, 25.5):
        ears.ellipse(cx, 21, 2.4, 6.8, r['sh'])
    for y in range(13, 17):
        for x in (8, 9, 22, 23):
            ears.set(x, y, r['sh'])
    ears.clean()
    finish(ears, r)
    b = Sprite()
    b.ellipse(16, 20, 8.2, 8.6, r['base'])
    b.ellipse(16, 25.5, 7.6, 3.4, r['base'])
    b.clean()
    body_shade(b, r, 16, 21, 8.5, 9)
    y = ramp('#f2c14e')
    for x in range(8, 25):
        if (x, 24) in b.px:
            b.set(x, 24, y['base']); b.set(x, 25, y['sh'])
    b.rows(19, 26, ['yy', 'ss'], {'y': y['base'], 's': y['sh']})
    finish(b, r)
    s = merge(ears, b)
    face(s, 'sad' if expr == 'normal' else expr, 12, 18, 18, 15, 22, r['sh'], cheek_y=21)
    if expr == 'normal':
        s.set(15, 22, '#2b1f2e'); s.set(16, 22, '#2b1f2e'); s.set(14, 23, None)
    return s


# C. 말랑: clumsy gumdrop jelly with a star inside (signature: star changes colour with mood)
def mallang(expr):
    r = ramp('#c9b4ea')
    s = Sprite()
    s.ellipse(16, 21.5, 10, 7.8, r['base'])
    s.ellipse(16, 16, 7, 6.5, r['base'])
    for x in range(32):
        s.px.pop((x, 29), None)
    s.clean()
    body_shade(s, r, 16, 19.5, 10, 10)
    s.set(16, 9, r['base']); s.set(17, 8, r['base']); s.set(18, 8, r['sh'])   # little curl
    finish(s, r)
    face(s, expr, 11, 19, 19, 15, 23, r['sh'])
    st = ramp('#ffe27a')
    s.rows(19, 25, ['.s.', 'shs', '.s.'], {'s': st['base'], 'h': st['hi']})
    return s


# D. 삐요: round mint bird that can't sing (signature: three-feather crest)
def piyo(expr):
    r = ramp('#bfe6cf')
    s = Sprite()
    s.ellipse(16, 20, 9.5, 8.8, r['base'])
    s.clean()
    body_shade(s, r, 16, 20, 9.5, 8.8)
    s.rows(24, 18, ['.dd', 'ddd', 'dd.'], {'d': r['sh']})                       # tail
    s.rows(14, 7, ['..b..', 'b.b.b', '.bbb.', '.bbb.'], {'b': r['base']})        # crest
    s.ellipse(22, 22, 2.6, 2.2, r['sh'])                                         # wing
    finish(s, r)
    s.set(22, 21, r['deep']); s.set(23, 22, r['deep'])
    face(s, expr, 11, 18, 18, 14, 22, r['sh'], cheek_y=21)
    bk = ramp('#f29a5c')
    s.rows(14, 21, ['bbbb', '.dd.'] if expr in ('happy', 'surprised') else ['bbbb', '.d..'],
           {'b': bk['base'], 'd': bk['sh']})
    return s


# E. 뭉게: cloud crybaby (signature: a raindrop that appears when moved)
def mungge(expr):
    r = ramp('#dfe8f7')
    s = Sprite()
    for cx, cy, rx, ry in ((9.5, 18.5, 5, 5), (16, 15, 6, 5.5), (22.5, 18.5, 5, 5), (16, 23.5, 11, 5.2)):
        s.ellipse(cx, cy, rx, ry, r['base'])
    for x in range(32):
        s.px.pop((x, 29), None)
    s.clean()
    body_shade(s, r, 16, 20, 11, 9)
    finish(s, r)
    face(s, expr, 11, 19, 19, 15, 23, r['sh'])
    if expr in ('sad', 'surprised'):
        d = ramp('#7fb4ec')
        s.rows(25, 10, ['.d.', 'ddd', 'dhd', '.d.'], {'d': d['base'], 'h': d['hi']})
    return s


# F. 냥: stubborn bean cat with one folded ear (signature: folded left ear)
def nyang(expr):
    r = ramp('#eab58c')
    s = Sprite()
    s.ellipse(16, 21, 9.5, 8.2, r['base'])
    s.clean()
    s.rows(19, 8, ['....b', '...bb', '..bbb', '.bbbb', 'bbbbb'], {'b': r['base']})  # right ear up
    s.rows(8, 9, ['bb...', '.bbb.', '.bbbb', 'bbbbb'], {'b': r['base']})            # left ear, tip folded out
    body_shade(s, r, 16, 21, 9.5, 8.2)
    finish(s, r)
    s.set(21, 12, '#f4a3a3'); s.set(22, 11, '#f4a3a3'); s.set(21, 11, '#f4a3a3')   # inner ear
    s.set(10, 12, '#f4a3a3'); s.set(11, 11, '#f4a3a3')
    for x in (14, 16, 18):                                                       # forehead stripes
        s.set(x, 14, r['sh'])
    s.set(16, 15, r['sh'])
    face(s, expr, 11, 19, 18, 15, 22, r['sh'], cheek_y=21)
    return s


CHARS = [('A_mong', mong), ('B_kong', kong), ('C_mallang', mallang),
         ('D_piyo', piyo), ('E_mungge', mungge), ('F_nyang', nyang)]

if __name__ == '__main__':
    bases = []
    for name, fn in CHARS:
        frames = [fn(e) for e in EXPRESSIONS]
        frames[0].image().save(f'{OUT}/{name}.png')
        sheet([f.image() for f in frames], scale=6, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/{name}_expr.png')
        bases.append(frames[0])
        print(name, qa(frames[0]))
    sheet([b.image() for b in bases] + [silhouette(b).image() for b in bases[:0]],
          scale=6, busy=True).save(f'{OUT}/round2_sheet.png')
    sheet([silhouette(b).image() for b in bases], scale=4, bgs=('#f4efe6',)).save(f'{OUT}/round2_silhouettes.png')
    sheet([b.image() for b in bases], scale=3, pad=6, bgs=('#f4efe6', '#2a2633')).save(f'{OUT}/round2_small.png')
