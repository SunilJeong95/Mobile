"""Round 13: hand-authored sky whale v2 (cloud fin, even eyes) + expressions + swim cycle.

Silhouettes are hand-drawn rows; outline and the base light/shadow are placed by rule on
top of them; eyes, mouth, spout, belly grooves are hand-stamped pixel grids.

usage: python round13.py OUT_DIR
"""
import sys
from hd import Canvas, sheet
from hires_r7 import distance_field
from rig import gif as _gif  # noqa: F401
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

K = '#1a1420'
C = {'B': '#4fa3ff', 'b': '#2f78db', 'D': '#245fbf', 'L': '#a9d8ff',
     'W': '#f6faff', 'w': '#c4d8f2', 'c': '#dfe9fb', 'H': '#ffffff', 'I': '#3a6fc4',
     'P': '#ff8fb1', 'M': '#a8324e', 'T': '#ff8fa3', 'S': '#a9e0ff', 's': '#5fb4f0',
     'r': '#ff6b6b', 'o': '#ffb84d', 'y': '#ffe066', 'g': '#7ed36a', 'u': '#6aa8ff', 'v': '#a77bff',
     'Z': '#6e5fa8'}

BODY = [
    '................................',  # 0
    '................................',
    '............................##..',
    '....................##.....####.',
    '...................####...#####.',
    '...................#####.######.',  # 5
    '....................##########..',
    '.....................########...',
    '.......########.......######....',
    '.....############......####.....',
    '....##############....####......',  # 10
    '...################..####.......',
    '..#######################.......',
    '..######################........',
    '.#######################........',
    '.#######################........',  # 15
    '.######################.........',
    '.######################.........',
    '.#####################..........',
    '.#####################..........',
    '..###################...........',  # 20
    '..##################............',
    '...################.............',
    '....##############..............',
    '.....###########................',
]
CLOUD_FIN = [
    '...................###..........',  # 17
    '..................#####.#.......',
    '..................#########.....',
    '.................##########.....',
    '..................########......',
    '...................######.......',
]
EYES = {
    'open':     ['.KK.', 'KHKK', 'KKKK', 'KIIK', '.KK.'],
    'happy':    ['....', '.KK.', 'K..K', '....', '....'],
    'closed':   ['....', '....', 'K..K', '.KK.', '....'],
    'wide':     ['.KK.', 'KHHK', 'KHKK', 'KKKK', '.KK.'],
    'sad':      ['....', 'KK..', 'KHKK', 'KIIK', '.KK.'],
}
MOUTHS = {
    'smile': ['K..K', '.KK.'],
    'open':  ['KKKK', 'KMMK', '.KK.'],
    'o':     ['.KK.', 'K..K', '.KK.'],
    'frown': ['.KK.', 'K..K'],
    'dot':   ['....', '.KK.'],
}
SPOUTS = {
    'normal': ['s.S.s', '.sSs.', '..S..', '..S..', '..s..'],
    'happy':  ['.rrr.', 'ro.or', 'oy.yo', 'g...g', 'u...u'],     # little rainbow arch
    'sad':    ['.uuu.', 'uuuuu', '.u.u.', 'u...u', '.u.u.'],     # rain cloud dripping
    'surprised': ['S.S.S', '.SSS.', 'S.S.S', '..S..', '..S..'],
    'sleepy': ['.....', '...ZZ', '....Z', '..ZZ.', '.....'],
}


def mask_of(rows, oy=0, ox=0):
    return {(ox + x, oy + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == '#'}


def fill_part(cv, m, light_edge=True, base='B', sh='b', deep='D', lit='L'):
    d = distance_field(m)
    xs = [p[0] for p in m]; ys = [p[1] for p in m]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = max(1, (max(xs) - min(xs)) / 2), max(1, (max(ys) - min(ys)) / 2)
    for (x, y) in m:
        side = (x - cx) / rx * 0.5 + (y - cy) / ry * 0.9
        c = base
        if side > 0.2 and d[(x, y)] <= 2.5:
            c = sh
        if side > 0.6 and d[(x, y)] <= 1.2:
            c = deep
        if light_edge and side < -0.5 and d[(x, y)] <= 2.2:
            c = lit
        cv.set(x, y, C[c])


def ink(cv, m, exclude=()):
    for (x, y) in m:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in m and q not in exclude:
                cv.set(q[0], q[1], K)


def stamp(cv, grid, x0, y0, mirror=False):
    for j, r in enumerate(grid):
        if mirror:
            r = r[::-1]
        for i, ch in enumerate(r):
            if ch == '.':
                continue
            cv.set(x0 + i, y0 + j, K if ch == 'K' else C[ch])


def whale(expr='normal', tail=0, fin=0, dy=0):
    """tail: -1 down / 0 / 1 up (swim cycle); fin: 0 or 1 (flap); dy: body bob."""
    cv = Canvas(32)
    body = mask_of(BODY, oy=dy)
    # tail pose: shift the tail region (x >= 19, y <= 12) up or down
    if tail:
        moved = set()
        for (x, y) in body:
            if x >= 19 and y <= 6 + dy:          # only the flukes move
                moved.add((x, y - tail))
            else:
                moved.add((x, y))
        body = moved
    fin_m = mask_of(CLOUD_FIN, oy=17 + dy - fin)
    belly = {(x, y) for (x, y) in body if (x - 9.5) ** 2 / 64 + (y - (25 + dy)) ** 2 / 16 <= 1.0 and y >= 21 + dy}
    fill_part(cv, body)
    for (x, y) in belly:
        cv.set(x, y, C['W'])
    for x in (6, 9, 12, 15):                          # belly grooves
        for y in (23 + dy,):
            if (x, y) in belly:
                cv.set(x, y, C['w'])
    for (x, y) in belly:                              # jaw line: belly top edge
        if (x, y - 1) in body and (x, y - 1) not in belly:
            cv.set(x, y - 1, K)
    ink(cv, body)
    # cloud fin: white puff with its own outline, in front of the body
    fill_part(cv, fin_m, base='W', sh='w', deep='w', lit='H')
    ink(cv, fin_m)
    for (x, y) in fin_m:                              # puff seams
        if (x, y) in {(21, 20 + dy - fin), (24, 20 + dy - fin), (22, 19 + dy - fin)}:
            cv.set(x, y, C['c'])
    # face
    e = {'normal': 'open', 'happy': 'happy', 'sad': 'sad', 'surprised': 'wide', 'sleepy': 'closed'}[expr]
    stamp(cv, EYES[e], 6, 12 + dy)
    stamp(cv, EYES[e], 12, 12 + dy, mirror=(e == 'sad'))
    if e == 'sad':                                    # mirror keeps the shine on the left for both
        cv.set(13, 14 + dy, C['H']); cv.set(14, 14 + dy, K)
    m = {'normal': 'smile', 'happy': 'open', 'sad': 'frown', 'surprised': 'o', 'sleepy': 'dot'}[expr]
    stamp(cv, MOUTHS[m], 9, 16 + dy)
    if expr in ('normal', 'happy', 'sleepy'):
        for x in (3, 4, 16, 17):
            cv.set(x, 16 + dy, C['P'])
    if expr == 'sad':
        cv.set(5, 17 + dy, C['u']); cv.set(5, 18 + dy, C['u'])   # tear
    stamp(cv, SPOUTS[expr], 8, 2 + dy)
    if expr == 'normal':
        cv.set(10, 7 + dy, C['S'])
    return cv


def gif(frames, ms, path, scale=8, bg='#f4efe6'):
    from pix import hex2rgb
    ims = []
    for f in frames:
        b = Image.new('RGBA', (32 * scale, 32 * scale), hex2rgb(bg) + (255,))
        b.alpha_composite(f.image().resize((32 * scale, 32 * scale), Image.NEAREST))
        ims.append(b.convert('P', palette=Image.ADAPTIVE))
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=ms, loop=0, disposal=2)


if __name__ == '__main__':
    exprs = ['normal', 'happy', 'sad', 'surprised', 'sleepy']
    faces = [whale(e) for e in exprs]
    sheet([f.image() for f in faces], scale=8, bgs=('#f4efe6', '#2a2633'), tile=32).save(f'{OUT}/whale_expr.png')
    swim = [whale(tail=1, fin=0, dy=0), whale(tail=0, fin=1, dy=1), whale(tail=-1, fin=0, dy=1), whale(tail=0, fin=1, dy=0)]
    sheet([f.image() for f in swim], scale=8, bgs=('#f4efe6',), tile=32).save(f'{OUT}/whale_swim.png')
    gif(swim, [160, 160, 160, 160], f'{OUT}/whale_swim.gif')
    faces[0].image().save(f'{OUT}/whale32.png')
    print('ok')
