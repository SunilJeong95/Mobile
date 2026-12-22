"""Cut a pet picture into parts that the game moves separately (a cut-out rig), all on one shared canvas.

usage:
  python rig_parts.py side  OUT_DIR SIDE.png [HAT_SIDE.png]
  python rig_parts.py front OUT_DIR NAME=FRAME.png ... [hat:NAME=FRAME.png ...]

side:  head, body, tail, two near legs, and two far legs (copies of the near ones, darker, a little forward,
       drawn behind the body). Each leg reaches up behind the body so swinging it never opens a hole.
front: body plus one head per face frame (front, blink, happy, sleep...). hat:NAME frames give heads wearing an item.
Hanging ears (brown on lighter fur) come off the head so they can flop, with the fur behind them filled in; a worn item
is also kept as its own layer (hat_over) so the ears swing underneath it. The tail is cut in two (tail, tail_tip).
HAT pictures are whole pets wearing the item (same pet, same feet line); only their head is used.

Where to cut is read from the picture: the head ends at the narrowest row just above the collar, the legs start a
little above the belly (the first row from the bottom where the legs are no longer separate), the tail is whatever
sits behind the hind leg. OUT_DIR gets one PNG per part and rig.json (canvas, feet point, parts in draw order with
their pivots). "node" entries have no picture: joints that carry other parts (trunk, neck).
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head_patch import grid

PAD_TOP = .45      # room above the head for items, as a share of the picture height
PAD_SIDE = .15


def load(path):
    return np.array(Image.open(path).convert('RGBA')).astype(float)


def on_canvas(img, H, W):
    """Bottom-aligned, horizontally centred on a H x W canvas (pictures of the same pet share the feet line)."""
    ys, xs = np.where(img[..., 3] > 128)
    img = img[:ys.max() + 1]
    out = np.zeros((H, W, 4))
    x0 = (W - img.shape[1]) // 2
    y0 = H - img.shape[0]
    out[max(0, y0):, x0:x0 + img.shape[1]] = img[max(0, -y0):]
    return out


def runs(row):
    xs = np.where(row)[0]
    if not len(xs):
        return []
    return [(int(q[0]), int(q[-1])) for q in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)]


def neck_row(img):
    a = img[..., 3] > 128
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    # red, not brown: brown ears have clearly more green than blue. A few stray pixels are not a collar either.
    collar = (r > 110) & (r > 2 * g) & (r > 2 * b) & (b > g * .7) & a
    top = np.where(collar.sum(1) > a.any(0).sum() * .1)[0].min()
    rows = range(max(0, top - int(img.shape[0] * .06)), top + 1)
    width = [np.ptp(np.where(a[y])[0]) if a[y].any() else 1e9 for y in rows]
    return list(rows)[int(np.argmin(width))]


def head_and_body(img, cut):
    a = img[..., 3] > 128
    head = img.copy()
    head[cut:] = 0
    body = img.copy()
    body[:cut] = 0
    # body continues a little up behind the head, so a nodding head never shows a gap
    xs = np.where(a[cut + 2])[0]
    under = runs(a[cut])
    if under:
        x0, x1 = max(under, key=lambda q: q[1] - q[0])
        fill_from = body[cut + 2, x0:x1 + 1]
        for y in range(cut - int(img.shape[0] * .05), cut):
            body[y, x0:x1 + 1] = fill_from
    return head, body, (float(np.mean(xs)) if len(xs) else img.shape[1] / 2, float(cut))


def find_ears(head, sides):
    """Masks of the hanging ears, in whole drawn cubes. sides=1: the one ear seen from the side; 2: left and right."""
    r, g, b, al = (head[..., i] for i in range(4))
    a = al > 128
    lum = head[..., :3].mean(-1)
    brown = a & (((g < r * .68) & (b < r * .42) & (lum < 150)) | (lum < 45))
    px, ox, py, oy = grid(head)
    H, W = a.shape
    cx = np.clip(((np.arange(W) - ox) // px).astype(int) + 1, 0, None)
    cy = np.clip(((np.arange(H) - oy) // py).astype(int) + 1, 0, None)
    n = np.zeros((cy.max() + 1, cx.max() + 1))
    tot = n.copy()
    yy, xx = np.meshgrid(cy, cx, indexing='ij')
    np.add.at(n, (yy, xx), brown)
    np.add.at(tot, (yy, xx), a)
    cell = (n > tot * .5) & (tot > px * py * .2)
    core = ndi.binary_opening(cell, np.ones((2, 2)))
    lab, k = ndi.label(core)
    sizes = ndi.sum(core, lab, range(1, k + 1))
    mid = (np.where(a.any(0))[0].mean() - ox) / px + 1
    out = []
    for s in ((0,) if sides == 1 else (-1, 1)):
        best = max((i for i in range(k) if s == 0 or (ndi.center_of_mass(lab == i + 1)[1] - mid) * s > mid * .1),
                   key=lambda i: sizes[i] * (1 if s == 0 else abs(ndi.center_of_mass(lab == i + 1)[1] - mid)))
        m = lab == best + 1
        out.append(ndi.binary_fill_holes(m)[yy, xx] & a)
    return out, (px, ox, py, oy)


def edge_ear(head, ear, g):
    """For an ear at the edge of the head (front view): (the whole ear with its outline, what to take off the head).
    The dark seam where it meets the face stays on both, so a swinging ear opens no gap."""
    a = head[..., 3] > 128
    disk = lambda r: np.add.outer(
        np.arange(-r, r + 1) ** 2, np.arange(-r, r + 1) ** 2) <= r * r
    cube = int(round(g[0]))
    near = ndi.binary_dilation(ear, disk(int(cube * 1.4)))
    rest = ndi.binary_opening(a & ~ndi.binary_dilation(ear, disk(cube // 2)), disk(int(cube * 1.2)))
    lab, k = ndi.label(rest)
    face = lab == np.argmax(ndi.sum(rest, lab, range(1, k + 1))) + 1
    seam = ndi.binary_dilation(face, disk(int(cube * .5)))
    return a & near & ~face, a & near & ~seam


def ear_off(head, ear, g, item=None):
    """The head without the ear on its side: per cube row, the fur left and right of it blended across the hole."""
    out = head.copy()
    ear = ndi.binary_dilation(ear, iterations=2) & (head[..., 3] > 128)      # with the soft pixels at its edge
    if item is not None:
        ear &= ~item
    px, ox, py, oy = g
    a = head[..., 3] > 128
    ys = np.where(ear.any(1))[0]
    for j in range(int((ys.min() - oy) // py), int((ys.max() - oy) // py) + 1):
        y0, y1 = max(0, int(round(oy + j * py))), int(round(oy + (j + 1) * py))
        band = ear[y0:y1]
        if not band.any():
            continue
        x0, x1 = np.where(band.any(0))[0][[0, -1]]
        ok = a[y0:y1] & ~ear[y0:y1]
        if item is not None:
            ok &= ~item[y0:y1]
        def fur(lo, hi):
            m = np.zeros_like(ok)
            m[:, max(0, int(lo)):int(hi)] = True
            m &= ok
            return np.median(head[y0:y1][m][:, :3], 0) if m.sum() > 20 else None
        left, right = fur(x0 - 1.6 * px, x0 - .3 * px), fur(x1 + .5 * px, x1 + 2.5 * px)
        left = right if left is None else left
        right = left if right is None else right
        if left is None:
            continue
        for x in range(x0, x1 + 1):
            c = int((x - ox) // px)
            u = np.clip((c * px + ox - x0) / max(1, x1 - x0), 0, 1)
            m = band[:, x]
            shade = 1 + .03 * (((c * 7 + j * 13) % 5) - 2) / 2         # the drawn cubes are never one flat colour
            out[y0:y1, x, :3][m] = (left * (1 - u) + right * u) * shade
    return out


def item_layer(plain, worn):
    """What the worn picture has that the plain one does not: the item itself."""
    d = np.abs(plain - worn).max(-1) > 24
    d &= worn[..., 3] > 8
    d = ndi.binary_opening(d, np.ones((7, 7)))                               # no crumbs of moved fur
    lab, k = ndi.label(ndi.binary_dilation(d, iterations=2))
    big = np.argmax(ndi.sum(d, lab, range(1, k + 1))) + 1
    out = worn.copy()
    out[~(ndi.binary_fill_holes(lab == big) & (d | ndi.binary_fill_holes(d)))] = 0
    return out


def ear_part(head, ear, pivot_x):
    img = head.copy()
    img[~ear] = 0
    ys = np.where(ear.any(1))[0]
    return img, (pivot_x, float(ys[0] + (ys[-1] - ys[0]) * .08))


def save(out, name, img):
    Image.fromarray(img.clip(0, 255).astype('uint8')).save(os.path.join(out, name + '.png'))


def side(out, path, hat=None):
    src = load(path)
    h, w = src.shape[:2]
    H, W = int(h * (1 + PAD_TOP)), int(w * (1 + 2 * PAD_SIDE))
    img = on_canvas(src, H, W)
    a = img[..., 3] > 128
    bottom = np.where(a.any(1))[0].max()
    belly = next(y for y in range(bottom - int(h * .03), 0, -1) if len(runs(a[y])) < 2) + 1
    legs = runs(a[belly + int(h * .02)])
    legs = sorted(legs)[:2]                       # hind, front (pet faces right)
    leg_cut = belly - int(h * .065)
    cut = neck_row(img)
    head, body, neck = head_and_body(img, cut)
    parts = {}
    for name, (x0, x1) in zip(('hind', 'front'), legs):
        leg = np.zeros_like(img)
        leg[leg_cut:, x0:x1 + 1] = img[leg_cut:, x0:x1 + 1]
        for y in range(leg_cut - int(h * .05), leg_cut):
            leg[y, x0:x1 + 1] = img[leg_cut, x0:x1 + 1]
        body[leg_cut:, x0:x1 + 1] = 0
        parts[name] = (leg, ((x0 + x1) / 2, leg_cut + h * .015))
    tail = np.zeros_like(img)
    tx = legs[0][0] - 2
    tail[cut:leg_cut, :tx] = img[cut:leg_cut, :tx]
    body[cut:leg_cut, :tx] = 0
    ty = np.where((tail[..., 3] > 128).any(1))[0]
    shift = int(w * .07)
    for name in ('hind', 'front'):
        leg, (px, py) = parts[name]
        far = np.roll(leg, shift, axis=1)
        far[..., :3] *= .72
        parts['far_' + name] = (far, (px + shift, py))
    # two joints per leg: the lower leg hangs from the knee and reaches up a little behind the upper leg, so a bent
    # knee never opens a gap
    knee = int(belly + (bottom - belly) * .45)
    parents = {}
    for name in ('far_hind', 'far_front', 'hind', 'front'):
        leg, (px, py) = parts[name]
        upper, lower = leg.copy(), leg.copy()
        upper[knee:] = 0
        lower[:knee] = 0
        for y in range(knee - int(h * .025), knee):
            lower[y] = leg[knee]
        parts[name] = (upper, (px, py))
        parts[name + '_low'] = (lower, (px, knee + h * .01))
        parents[name + '_low'] = name
    # tail in two pieces, each reaching a little under the next one inwards
    tc = float(ty.mean()) if len(ty) else leg_cut
    txs = np.where((tail[..., 3] > 128).any(0))[0]
    split = int(txs[0] + (tx - txs[0]) * .5)
    lap = int(w * .025)
    tip, base = tail.copy(), tail.copy()
    tip[:, split:] = 0
    tip[:, split:split + lap] = tail[:, split:split + lap]
    base[:, :split] = 0
    base[:, tx:tx + lap] = tail[:, tx - 1:tx]
    row = np.where(tail[:, split, 3] > 128)[0]
    parts['tail'] = (base, (tx, tc))
    parts['tail_tip'] = (tip, (split + lap / 2, float(row.mean())))
    parents['tail_tip'] = 'tail'
    parts['body'] = (body, (W / 2, float(bottom)))
    trunk = ((legs[0][0] + legs[1][1]) / 2, (cut + belly) / 2)
    (ear,), g = find_ears(head, 1)
    ex = float(np.where(ear[np.where(ear.any(1))[0][0] + int(h * .03)])[0].mean())
    parts['head'] = (ear_off(head, ear, g), neck)
    parts['ear'] = ear_part(head, ear, ex)
    order = ['trunk', 'far_hind', 'far_hind_low', 'far_front', 'far_front_low', 'tail', 'tail_tip', 'body',
             'hind', 'hind_low', 'front', 'front_low', 'neck', 'head']
    if hat:
        worn = head_and_body(on_canvas(load(hat), H, W), cut)[0]
        over = item_layer(head, worn)
        item = ndi.binary_dilation(over[..., 3] > 8, iterations=2)
        parts['head_hat'] = (ear_off(worn, ear & ~item & (worn[..., 3] > 128), g, item), neck)
        parts['hat_over'] = (over, neck)
        order += ['head_hat', 'ear', 'hat_over']
    else:
        order += ['ear']
    nodes = {'trunk': trunk, 'neck': neck}
    for name in order:
        if name in ('head', 'head_hat', 'ear', 'hat_over'):
            parents[name] = 'neck'
        elif name != 'trunk' and name not in parents:
            parents[name] = 'trunk'
    write(out, parts, order, H, W, bottom, parents, nodes)


def front(out, frames):
    imgs = {k: load(v) for k, v in frames.items()}
    h, w = imgs['front'].shape[:2]
    H, W = int(h * (1 + PAD_TOP)), int(w * (1 + 2 * PAD_SIDE))
    imgs = {k: on_canvas(v, H, W) for k, v in imgs.items()}
    cut = neck_row(imgs['front'])
    _, body, neck = head_and_body(imgs['front'], cut)
    a = imgs['front'][..., 3] > 128
    bottom = np.where(a.any(1))[0].max()
    heads = {k: head_and_body(v, cut)[0] for k, v in imgs.items()}
    parts = {'body': (body, (W / 2, float(bottom)))}
    masks, g = find_ears(heads['front'], 2)
    cuts = [edge_ear(heads['front'], m, g) for m in masks]
    masks = [c[0] for c in cuts]
    over = item_layer(heads['front'], heads['hat:front']) if 'hat:front' in heads else None
    for k, v in heads.items():
        img = v.copy()
        for _, off in cuts:
            img[off & ~(over[..., 3] > 8) if k.startswith('hat:') else off] = 0
        parts['head_' + k.replace(':', '_')] = (img, neck)
    for side_name, m in zip(('ear_l', 'ear_r'), masks):
        top = np.where(m[np.where(m.any(1))[0][0] + int(h * .03)])[0]
        parts[side_name] = ear_part(heads['front'], m, float(top.max() if side_name == 'ear_l' else top.min()))
        if 'hat:front' in heads:
            parts[side_name + '_hat'] = (parts[side_name][0] * (heads['hat:front'][..., 3:] > 128), parts[side_name][1])
    if over is not None:
        parts['hat_over'] = (over, neck)
    order = ['body', 'neck'] + [p for p in parts if p != 'body']
    write(out, parts, order, H, W, bottom, {p: 'neck' for p in parts if p != 'body'}, {'neck': neck})


def write(out, parts, order, H, W, bottom, parents=None, nodes=None):
    os.makedirs(out, exist_ok=True)
    rig = {'canvas': [W, H], 'feet': [W / 2, float(bottom)], 'parts': []}
    for name in order:
        px, py = nodes[name] if nodes and name in nodes else parts[name][1]
        entry = {'name': name, 'pivot': [round(float(px), 1), round(float(py), 1)]}
        if nodes and name in nodes:
            entry['node'] = True                  # a joint without a picture
        else:
            save(out, name, parts[name][0])
        if parents and name in parents:
            entry['parent'] = parents[name]       # moves with it
        if name.endswith(('_low', '_tip')):
            entry['behind'] = True                # drawn behind its parent
        rig['parts'].append(entry)
    json.dump(rig, open(os.path.join(out, 'rig.json'), 'w'), indent=1)
    print(out, [p['name'] for p in rig['parts']])


if __name__ == '__main__':
    mode, out = sys.argv[1:3]
    if mode == 'side':
        side(out, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        front(out, dict(a.split('=', 1) for a in sys.argv[3:]))
