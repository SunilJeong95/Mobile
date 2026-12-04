"""Round 16: round 15 with a rounder head (user: too boxy). Round 15 stays as it was.

Round 15: a 64x64 character drawn with the master-study rules.

Rules taken from the study copies (refs/study, not committed):
- one dark tinted outline colour, also used for inner seams (head/body, arm/body)  [bunny, hood]
- one hue family in 3-4 flat tones, shading as clusters, no dithering            [bunny, cat]
- eyes = dark block + 1-2 px white glint; 2-row blush                               [bears, dragon]
- appeal from silhouette, pose and one prop                                         [cats sheet]

Character: 모스 (moss-cap bear cub), sitting, one arm raised holding a flower.
Parts are hand-authored per-row spans (x0, x1 inclusive), composited back to front.

usage: python round15.py OUT_DIR
"""
import sys
from PIL import Image
from pix import hex2rgb

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
N = 64
DX = -2                      # shift the whole bear left so the flower fits

PAL = {
    'K': '#3a2218',          # outline + seams
    'F': '#c47f45', 'f': '#9a5a30', 'h': '#e0a46a', 'd': '#7a4426',   # fur base / shadow / light / deep
    'C': '#f4dfb8', 'c': '#d9b78a',                                    # cream / cream shadow
    'M': '#6fae3e', 'm': '#467c2c', 'n': '#a9d862',                    # moss base / shadow / light
    'E': '#24140e', 'W': '#ffffff', 'B': '#f28b8b',                    # eye / glint / blush
    'P': '#ff9ec4', 'p': '#e0609a', 'Y': '#ffd65a',                    # petal / petal shadow / centre
}


def spans(d, dx=DX):
    """{y: (x0, x1)} or {y: [(x0, x1), ...]} -> set of pixels"""
    s = set()
    for y, v in d.items():
        for x0, x1 in (v if isinstance(v, list) else [v]):
            for x in range(x0, x1 + 1):
                s.add((x + dx, y))
    return s


def sym(hw, cx=32):
    return {y: (cx - w, cx + w - 1) for y, w in hw.items()}


HEAD = spans(sym({11: 6, 12: 9, 13: 11, 14: 13, 15: 14, 16: 15, 17: 16, 18: 16, 19: 17, 20: 17, 21: 17,
                  22: 18, 23: 18, 24: 18, 25: 18, 26: 18, 27: 17, 28: 17, 29: 17, 30: 16, 31: 15, 32: 14,
                  33: 13, 34: 11, 35: 8}))
EAR_L = spans({7: (17, 20), 8: (16, 21), 9: (15, 22), 10: (14, 22), 11: (14, 22), 12: (14, 21), 13: (15, 20)})
EAR_R = {(63 + 2 * DX - x, y) for (x, y) in EAR_L}
EAR_IN = spans({9: (17, 20), 10: (16, 20), 11: (16, 20), 12: (17, 19)})
EAR_IN |= {(63 + 2 * DX - x, y) for (x, y) in EAR_IN}
BODY = spans(sym({33: 11, 34: 12, 35: 13, 36: 14, 37: 15, 38: 15, 39: 16, 40: 16, 41: 16, 42: 17, 43: 17,
                  44: 17, 45: 17, 46: 17, 47: 16, 48: 16, 49: 15, 50: 14, 51: 13, 52: 11, 53: 8}))
BELLY = spans(sym({41: 5, 42: 7, 43: 8, 44: 8, 45: 9, 46: 9, 47: 9, 48: 9, 49: 8, 50: 8, 51: 6}))
FOOT_L = spans({51: (19, 24), 52: (17, 26), 53: (16, 27), 54: (16, 28), 55: (16, 28), 56: (17, 27), 57: (19, 25)})
FOOT_R = {(63 + 2 * DX - x, y) for (x, y) in FOOT_L}
PAD_L = spans({53: (19, 24), 54: (18, 25), 55: (19, 24)})
PAD_R = {(63 + 2 * DX - x, y) for (x, y) in PAD_L}
ARM_L = spans({37: (16, 19), 38: (15, 20), 39: (14, 21), 40: (14, 21), 41: (14, 22), 42: (15, 24), 43: (16, 26),
               44: (17, 27), 45: (18, 28), 46: (20, 28), 47: (22, 27), 48: (24, 26)})
ARM_R = spans({25: (51, 55), 26: (50, 56), 27: (50, 56), 28: (49, 56), 29: (48, 55), 30: (47, 54), 31: (46, 53),
               32: (46, 52), 33: (45, 51), 34: (45, 50), 35: (45, 50), 36: (44, 49), 37: (44, 48), 38: (44, 48)})
MUZZLE = spans(sym({27: 4, 28: 6, 29: 7, 30: 7, 31: 7, 32: 6, 33: 4}))
MOSS = spans({7: (29, 34), 8: (26, 37), 9: (24, 39), 10: (23, 40), 11: (22, 41), 12: (21, 42), 13: (20, 43), 14: (19, 44),
              15: [(19, 23), (25, 34), (36, 44)], 16: [(20, 22), (26, 32), (38, 43)], 17: [(20, 21), (28, 31), (40, 43)],
              18: [(29, 30), (41, 42)]})
SPROUT_STEM = spans({4: (33, 33), 5: (33, 33), 6: (33, 33), 7: (32, 32)})
LEAF_L = spans({2: (28, 29), 3: (27, 31), 4: (28, 32), 5: (30, 32)})
LEAF_R = spans({0: (38, 40), 1: (36, 41), 2: (34, 40), 3: (34, 38)})
STEM = spans({14: (56, 56), 15: (56, 56), 16: (56, 56), 17: (55, 55), 18: (55, 55), 19: (55, 55), 20: (55, 55),
              21: (55, 55), 22: (54, 54), 23: (54, 54), 24: (54, 54)})
STEM_LEAF = spans({18: (57, 58), 19: (56, 60), 20: (57, 59)})
FX, FY = 56 + DX, 10          # flower centre (already shifted)
PETAL_C = [(0, -4), (4, -1), (2, 4), (-3, 4), (-4, -1)]
PETALS = set()
for ox, oy in PETAL_C:
    for x in range(-2, 3):
        for y in range(-2, 3):
            if x * x + y * y <= 5:
                PETALS.add((FX + ox + x, FY + oy + y))
CENTRE = {(FX + x, FY + y) for x in range(-2, 3) for y in range(-1, 3) if abs(x) + abs(y - 0.5) <= 2.5}

# back -> front, each with a part name (seams are drawn where a back part meets a front part)
LAYERS = [('arm_r', ARM_R), ('stem', STEM | STEM_LEAF), ('body', BODY), ('foot', FOOT_L | FOOT_R),
          ('ear', EAR_L | EAR_R), ('head', HEAD), ('arm_l', ARM_L), ('moss', MOSS),
          ('sprout', SPROUT_STEM | LEAF_L | LEAF_R), ('flower', PETALS | CENTRE)]
SEAMS = {('body', 'head'), ('body', 'arm_l'), ('body', 'foot'), ('arm_r', 'head'), ('arm_r', 'body'),
         ('ear', 'head'), ('foot', 'arm_l'), ('stem', 'arm_r'), ('arm_r', 'flower'), ('stem', 'flower')}


def build():
    part = {}
    for name, px in LAYERS:
        for p in px:
            if 0 <= p[0] < N and 0 <= p[1] < N:
                part[p] = name
    col = {}
    for p, name in part.items():
        col[p] = {'arm_r': 'F', 'arm_l': 'F', 'body': 'F', 'foot': 'F', 'ear': 'F', 'head': 'F',
                  'moss': 'M', 'sprout': 'M', 'stem': 'm', 'flower': 'P'}[name]
    # --- cluster shading (light from top-left) ---
    def edge_dist(p, region, dirs):
        x, y = p
        for k in range(1, 6):
            if any((x + dx * k, y + dy * k) not in region for dx, dy in dirs):
                return k
        return 9
    fur = {p for p, n in part.items() if n in ('arm_r', 'arm_l', 'body', 'foot', 'ear', 'head')}
    for p, n in part.items():
        if p not in fur:
            continue
        x, y = p
        region = {q for q, m in part.items() if m == n}
        r = edge_dist(p, region, [(1, 0), (1, 1)])          # distance to right/lower-right edge
        b = edge_dist(p, region, [(0, 1)])
        if r <= 3 or b <= 2:
            col[p] = 'f'
        if (r <= 1 and b <= 3):
            col[p] = 'd'
    # head light cluster on the upper-left forehead, body light on the upper-left
    for p in HEAD:
        x, y = p
        if ((x - (22 + DX)) / 6.5) ** 2 + ((y - 20) / 3.2) ** 2 <= 1 and part.get(p) == 'head':
            col[p] = 'h'
    for p in ARM_L:
        x, y = p
        if part.get(p) == 'arm_l' and y <= 40 and x <= 17 + DX:
            col[p] = 'h'
    # paw: light knuckle row so the hand reads as a rounded end, not a plank
    for p in [(24, 44), (25, 44), (26, 45), (27, 45)]:
        q = (p[0] + DX, p[1])
        if part.get(q) == 'arm_l':
            col[q] = 'h'
    # head casts shadow on the body top
    for p in BODY:
        if part.get(p) == 'body' and 36 <= p[1] <= 38:
            col[p] = 'f'
    # cream parts
    for p in BELLY:
        if part.get(p) == 'body':
            col[p] = 'C' if p[0] < 36 + DX and p[1] < 50 else 'c'
    for p in MUZZLE:
        col[p] = 'C' if p[1] < 32 and p[0] < 37 + DX else 'c'
    for p in EAR_IN:
        if part.get(p) == 'ear':
            col[p] = 'c'
    for p in PAD_L | PAD_R:
        col[p] = 'c'
    # moss: light top-left, shadow on the drips
    for p in MOSS:
        x, y = p
        if y >= 15 or x >= 41 + DX:
            col[p] = 'm'
        elif ((x - (26 + DX)) / 6) ** 2 + ((y - 10.5) / 2.2) ** 2 <= 1:
            col[p] = 'n'
    for p in LEAF_L | LEAF_R:
        col[p] = 'M'
    for p in [(29, 3), (30, 3), (36, 1), (37, 1), (38, 1)]:
        col[(p[0] + DX, p[1])] = 'n'
    for p in PETALS:
        x, y = p
        if (x - FX) + (y - FY) >= 3:
            col[p] = 'p'
    for p in CENTRE:
        col[p] = 'Y'
    # --- seams (back part pixel next to a front part) ---
    order = {name: i for i, (name, _) in enumerate(LAYERS)}
    seam = set()
    for p, n in part.items():
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + d[0], p[1] + d[1])
            m = part.get(q)
            if m and m != n and (n, m) in SEAMS and order[n] < order[m]:
                seam.add(p)
    for p in seam:
        col[p] = 'K'
    for p in MOSS:                                    # moss sits on fur: dark moss line, not black
        x, y = p
        if (x, y + 1) in part and part[(x, y + 1)] == 'head':
            col[(x, y + 1)] = 'd'
    # --- outline ---
    out = set()
    for (x, y) in part:
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + d[0], y + d[1])
            if q not in part and 0 <= q[0] < N and 0 <= q[1] < N:
                out.add(q)
    for q in out:
        col[q] = 'K'
    return col


EYE = ['.EE.', 'EWWE', 'EWEE', 'EEEE', 'EEEE', '.EE.']


def face(col):
    for ex in (21, 39):
        for j, r in enumerate(EYE):
            for i, ch in enumerate(r):
                if ch != '.':
                    col[(ex + DX + i, 21 + j)] = ch
    for x, y in [(30, 28), (31, 28), (32, 28), (33, 28), (31, 29), (32, 29),      # nose
                 (29, 30), (34, 30), (30, 31), (31, 31), (32, 31), (33, 31)]:    # U smile
        col[(x + DX, y)] = 'K'
    col[(31 + DX, 28)] = 'c'                                                      # nose glint
    for x0 in (17, 43):
        for x in range(x0, x0 + 4):
            for y in (28, 29):
                if not (y == 29 and x in (x0, x0 + 3)):
                    col[(x + DX, y)] = 'B'


def image(col):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for (x, y), ch in col.items():
        if 0 <= x < N and 0 <= y < N:
            im.putpixel((x, y), hex2rgb(PAL[ch]) + (255,))
    return im


def mos():
    col = build()
    face(col)
    return image(col)


if __name__ == '__main__':
    im = mos()
    im.save(f'{OUT}/mos64_r16.png')
    tiles = []
    for bg in ('#f4efe6', '#2a2633', '#8fb7d9'):
        t = Image.new('RGBA', (N + 8, N + 8), hex2rgb(bg) + (255,))
        t.alpha_composite(im, (4, 4))
        tiles.append(t)
    sh = Image.new('RGBA', (len(tiles) * (N + 8), N + 8))
    for i, t in enumerate(tiles):
        sh.paste(t, (i * (N + 8), 0))
    sh.resize((sh.width * 6, sh.height * 6), Image.NEAREST).save(f'{OUT}/mos64_r16_sheet.png')
    used = {im.getpixel((x, y)) for x in range(N) for y in range(N) if im.getpixel((x, y))[3]}
    print('colours', len(used))
