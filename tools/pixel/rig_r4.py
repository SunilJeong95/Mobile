# Frozen copy of rig.py as used by round4.py (kept so round-4 renders reproduce).
"""Expression rig for limbless blob characters.

A pose = body (squash/stretch, lean, hop) + eyes (shape, look offset) + mouth + effects.
Bodies are resampled from a hand-authored per-row width profile so curves stay even.
"""
from PIL import Image
from pix import Sprite, body_shade, shift, hex2rgb

EYE = '#2b1f2e'
SHINE = '#fffaf2'
TEAR = '#8fc3f0'
TEAR_SH = '#5d93d6'
BLUSH = '#f4a3a3'
BLUSH_HOT = '#ee7f8a'
HEART = '#f06a8a'
VEIN = '#e5484d'
FX_DARK = '#6e5fa8'
STAR = '#ffe27a'

# ---- eye library (left eye; right eye is mirrored). 3 wide x 4 tall ----
# E eye, W shine, L lid line, S skin shadow (lid), T tear, P heart pink, . untouched
EYES = {
    'open':     ['EEE', 'EEE', 'EEE', '.E.'],
    'blink':    ['...', '...', 'EEE', '...'],
    'happy':    ['...', '.E.', 'E.E', '...'],          # ^
    'content':  ['...', 'E.E', '.E.', '...'],          # u (closed, smiling)
    'squeeze':  ['E..', '.EE', 'E..', '...'],          # > (left) / < (right)
    'half':     ['...', 'LLL', 'EEE', '.E.'],          # sleepy / unimpressed
    'annoyed':  ['L..', '.LL', 'EEE', '.E.'],          # lid slanting down toward the nose
    'worried':  ['..L', 'LL.', 'EEE', '.E.'],          # lid rising toward the nose
    'teary':    ['EEE', 'EEE', 'TTT', '.T.'],          # eyes brimming
    'shock':    ['.W.', 'WEW', 'WWW', '.W.'],          # round white eye, 1px pupil, no shine
    'sad':      ['..L', 'LL.', 'EEE', '.E.'],          # lid sagging outward
    'determined': ['LLL', 'EEE', 'EEE', '.E.'],        # flat lid, two shines
    'joy':      ['...', '.E.', 'E.E', '.L.'],          # ^ with lower lid pushed up
    'wide':     ['EEE', 'EEE', 'EEE', 'EEE'],
    'glance':   ['...', 'LLL', 'EEE', '.E.'],
    'dizzy':    ['E.E', '.E.', 'E.E', '...'],          # x x
    'heart':    ['P.P', 'PPP', '.P.', '...'],
    'look_up':  ['EEE', 'EEE', '.E.', '...'],
}
SHINE_AT = {'open': [(0, 0)], 'sad': [(1, 3)], 'determined': [(0, 1), (2, 2)], 'teary': [(0, 0), (2, 1)], 'wide': [(0, 0), (2, 2)],
            'worried': [(0, 2)], 'annoyed': [(0, 2)], 'half': [(0, 2)], 'look_up': [(0, 0)]}

# ---- mouths, centred on the body axis (even width) ----
MOUTHS = {
    'none':   [],
    'dot':    ['EE'],
    'smile':  ['E..E', '.EE.'],
    'grin':   ['EEEE', '.MM.'],
    'open':   ['.EE.', 'EMME', '.EE.'],
    'shout':  ['EEEE', 'EMME', 'EMME', '.EE.'],
    'frown':  ['.EE.', 'E..E'],
    'wobble': ['E.E.', '.E.E'],
    'o':      ['EE', 'EE'],
    'pout':   ['EE', '.E', 'EE'],
    'cat':    ['E.E.E', '.E.E.'],
    'chomp':  ['EEEE', 'EMME'],
}


def stamp(s, grid, x0, y0, cmap, mirror=False):
    for j, row in enumerate(grid):
        if mirror:
            row = row[::-1]
        for i, ch in enumerate(row):
            if ch in cmap:
                s.set(x0 + i, y0 + j, cmap[ch])


# Body sprite spec is 32x32; the rig renders on a larger canvas so effects
# (!, ?, zZz, notes, hearts) have room. The 32x32 body box sits at (OX, OY).
CW, CH, OX, OY = 44, 44, 6, 10


class Body:
    """hand-authored width profile, top row first."""

    def __init__(self, widths, base_bottom=28, curl=None):
        self.w0 = widths
        self.bottom = base_bottom
        self.curl = curl

    def mask(self, sx=1.0, sy=1.0, lean=0, hop=0):
        n0 = len(self.w0)
        n = max(4, round(n0 * sy))
        bottom = self.bottom + OY - hop
        top = bottom - n + 1
        rows = {}
        for i in range(n):
            src = min(n0 - 1, int((i + 0.5) * n0 / n))
            w = max(2, int(round(self.w0[src] * sx / 2)) * 2)
            t = 1 - i / max(1, n - 1)              # 1 at top, 0 at bottom
            off = int(round(lean * t))
            x0 = (32 - w) // 2 + off + OX
            rows[top + i] = (x0, x0 + w - 1)
        return rows, top, bottom


def render(body, r, pose, extras=None):
    """pose keys: sx, sy, lean, hop, eyes, look(dx,dy), mouth, blush, fx(list), tint, face_dy."""
    sx, sy = pose.get('sx', 1.0), pose.get('sy', 1.0)
    lean, hop = pose.get('lean', 0), pose.get('hop', 0)
    rows, top, bottom = body.mask(sx, sy, lean, hop)
    base = r['base']
    s = Sprite(CW, CH)
    for y, (a, b) in rows.items():
        for x in range(a, b + 1):
            s.set(x, y, base)
    n = bottom - top + 1
    widest = max(b - a + 1 for a, b in rows.values())
    cx = 15.5 + OX + lean * 0.4
    body_shade(s, r, cx, (top + bottom) / 2 + 0.5, widest / 2 + 1.2, n / 2 + 1.0)
    if body.curl:                                 # little curl on top, follows the lean
        a, b = rows[top]
        mid = (a + b) // 2
        s.set(mid, top - 1, base); s.set(mid + 1, top - 2, base); s.set(mid + 1, top - 1, r['sh'])
    s.outline(r['line'], lit_c=r['deep'])

    # ---- face ----
    face_y = bottom - round(n * 0.47) + pose.get('face_dy', 0)
    fa, fb = rows.get(face_y, rows[bottom])
    fcx = (fa + fb) / 2                            # face centre follows lean at that height
    gap = round(4.5 * sx)
    lx = int(round(fcx - gap)) - 1                 # left eye x0 (3 wide)
    rx = int(round(fcx + gap)) - 1
    dx, dy = pose.get('look', (0, 0))
    shape = pose.get('eyes', 'open')
    cmap = {'E': EYE, 'L': r['line'], 'S': r['sh'], 'T': TEAR, 'P': HEART, 'W': SHINE}
    for ex, mirror in ((lx, False), (rx, True)):
        stamp(s, EYES[shape], ex + dx, face_y + dy, cmap, mirror)
        for (i, j) in SHINE_AT.get(shape, []):
            s.set(ex + dx + i, face_y + dy + j, SHINE)   # shine stays top-left on both eyes
    # blush
    bl = pose.get('blush', 1)
    if bl:
        c = BLUSH_HOT if bl >= 2 else BLUSH
        by = face_y + 3
        for x in (lx - 2, lx - 1, rx + 3, rx + 4):
            s.set(x, by, c)
        if bl >= 2:
            for x in (lx - 2, rx + 4):
                s.set(x, by + 1, c)
    # mouth
    m = MOUTHS[pose.get('mouth', 'dot')]
    if m:
        mw = len(m[0])
        mx = int(round(fcx - mw / 2 + 0.5))
        my = face_y + 4 + pose.get('mouth_dy', 0)
        stamp(s, m, mx, my, {'E': EYE, 'M': '#7a3b4a'})
    # tint (fear = pale/cool, anger = warm) applied to body colours only
    tint = pose.get('tint')
    if tint:
        body_cols = {r[k] for k in ('hi', 'base', 'sh', 'deep')}
        for k, c in list(s.px.items()):
            if c in body_cols:
                s.px[k] = shift(c, *tint)
    for fx in pose.get('fx', []):
        FX[fx[0]](s, rows, top, bottom, *fx[1:])
    if extras:
        extras(s, rows, top, bottom, pose)
    return s


# ---------------- effects ----------------
def shoulder(rows, top, bottom):
    """(left x, right x, y) of the body at one third of its height: anchor for side effects."""
    y = top + (bottom - top) // 3
    a, b = rows[y]
    return a, b, y

def fx_sweat(s, rows, top, bottom, side=1):
    a, b = rows[top + 2]
    x = b + 2 if side > 0 else a - 3
    y = top + 1
    for (i, j) in ((1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3)):
        s.set(x + i, y + j, TEAR)
    s.set(x, y + 2, SHINE); s.set(x + 2, y + 2, TEAR_SH); s.set(x + 1, y + 3, TEAR_SH)


def fx_tears(s, rows, top, bottom, length=3):
    face_y = bottom - round((bottom - top + 1) * 0.47)
    a, b = rows[face_y]
    fcx = (a + b) / 2
    for ex in (int(round(fcx - 4.5)) - 1, int(round(fcx + 4.5)) + 1):
        for j in range(length):
            s.set(ex, face_y + 4 + j, TEAR)


def fx_bang(s, rows, top, bottom):
    a, b, sy = shoulder(rows, top, bottom)
    x, y = b + 1, top - 5
    for j in range(4):
        s.set(x, y + j, VEIN)
    s.set(x, y + 5, VEIN)


def fx_question(s, rows, top, bottom):
    a, b, sy = shoulder(rows, top, bottom)
    x, y = b, top - 6
    for p in ((1, 0), (2, 0), (3, 1), (3, 2), (2, 3), (2, 4), (2, 6)):
        s.set(x + p[0], y + p[1], FX_DARK)


def fx_vein(s, rows, top, bottom):
    a, b = rows[top + 2]
    x, y = b - 3, top + 1
    for p in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)):
        s.set(x + p[0], y + p[1], VEIN)


Z3 = ((0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (0, 3), (1, 3), (2, 3))
Z2 = ((0, 0), (1, 0), (1, 1), (0, 2), (1, 2))


def fx_zzz(s, rows, top, bottom, phase=0):
    a, b, sy = shoulder(rows, top, bottom)
    x, y = b + 1, top - 2 - phase
    for p in Z3:
        s.set(x + p[0], y + p[1], FX_DARK)
    for p in Z2:
        s.set(x + 5 + p[0], y - 4 + p[1], FX_DARK)


def fx_gloom(s, rows, top, bottom):
    a, b = rows[top]
    for x in range(a - 1, b + 2, 3):
        for y in (top - 3, top - 2):
            s.set(x, y, '#7d6fa8')


def fx_hearts(s, rows, top, bottom, phase=0):
    a, b = rows[top]
    for (x, y) in ((b + 2, top - 1 - phase), (a - 5, top + 2 - phase)):
        for p in ((0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, 2)):
            s.set(x + p[0], y + p[1], HEART)


def fx_sparkle(s, rows, top, bottom, phase=0):
    a, b = rows[top]
    pts = [(a - 3, top + 1), (b + 3, top + 4)] if phase == 0 else [(a - 2, top - 2), (b + 2, top)]
    for (x, y) in pts:
        for p in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)):
            s.set(x + p[0], y + p[1], STAR)


def fx_stars(s, rows, top, bottom, phase=0):
    a, b = rows[top]
    pts = [(a + 1, top - 3), (b - 2, top - 4)] if phase == 0 else [(a + 4, top - 4), (b - 5, top - 3)]
    for (x, y) in pts:
        for p in ((1, 0), (0, 1), (1, 1), (2, 1), (1, 2)):
            s.set(x + p[0], y + p[1], STAR)


def fx_note(s, rows, top, bottom, phase=0):
    a, b, sy = shoulder(rows, top, bottom)
    x, y = b + 1, top - 2 - phase
    for p in ((2, 0), (2, 1), (2, 2), (0, 3), (1, 3), (2, 3), (0, 4), (1, 4), (3, 0), (4, 1)):
        s.set(x + p[0], y + p[1], FX_DARK)


def fx_drool(s, rows, top, bottom):
    face_y = bottom - round((bottom - top + 1) * 0.47)
    a, b = rows[face_y]
    x = int(round((a + b) / 2)) + 1
    s.set(x, face_y + 7, TEAR); s.set(x, face_y + 8, TEAR)


FX = {'sweat': fx_sweat, 'tears': fx_tears, 'bang': fx_bang, 'question': fx_question,
      'vein': fx_vein, 'zzz': fx_zzz, 'gloom': fx_gloom, 'hearts': fx_hearts,
      'sparkle': fx_sparkle, 'stars': fx_stars, 'note': fx_note, 'drool': fx_drool}


def gif(frames, durations, path, scale=4, bg='#f4efe6'):
    ims = []
    for f in frames:
        W, H = f.w * scale, f.h * scale
        b = Image.new('RGBA', (W, H), hex2rgb(bg) + (255,))
        b.alpha_composite(f.image().resize((W, H), Image.NEAREST))
        ims.append(b.convert('P', palette=Image.ADAPTIVE))
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=durations, loop=0, disposal=2)
