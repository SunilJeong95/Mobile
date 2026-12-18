"""Cut a pet picture into parts that the game moves separately (a cut-out rig), all on one shared canvas.

usage:
  python rig_parts.py side  OUT_DIR SIDE.png [HAT_SIDE.png]
  python rig_parts.py front OUT_DIR NAME=FRAME.png ... [hat:NAME=FRAME.png ...]

side:  head, body, tail, two near legs, and two far legs (copies of the near ones, darker, a little forward,
       drawn behind the body). Each leg reaches up behind the body so swinging it never opens a hole.
front: body plus one head per face frame (front, blink, happy, sleep...). hat:NAME frames give heads wearing an item.
HAT pictures are whole pets wearing the item (same pet, same feet line); only their head is used.

Where to cut is read from the picture: the head ends at the narrowest row just above the collar, the legs start a
little above the belly (the first row from the bottom where the legs are no longer separate), the tail is whatever
sits behind the hind leg. OUT_DIR gets one PNG per part and rig.json (canvas, feet point, parts in draw order with
their pivots).
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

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
    collar = (r > 110) & (r > 2 * g) & (r > 2 * b) & a
    top = np.where(collar.any(1))[0].min()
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
    parts['tail'] = (tail, (tx, float(ty.mean()) if len(ty) else leg_cut))
    parts['body'] = (body, (W / 2, float(bottom)))
    parts['head'] = (head, neck)
    if hat:
        himg = on_canvas(load(hat), H, W)
        parts['head_hat'] = (head_and_body(himg, cut)[0], neck)
    order = ['far_hind', 'far_front', 'tail', 'body', 'hind', 'front', 'head'] + (['head_hat'] if hat else [])
    write(out, parts, order, H, W, bottom)


def front(out, frames):
    imgs = {k: load(v) for k, v in frames.items()}
    h, w = imgs['front'].shape[:2]
    H, W = int(h * (1 + PAD_TOP)), int(w * (1 + 2 * PAD_SIDE))
    imgs = {k: on_canvas(v, H, W) for k, v in imgs.items()}
    cut = neck_row(imgs['front'])
    _, body, neck = head_and_body(imgs['front'], cut)
    a = imgs['front'][..., 3] > 128
    bottom = np.where(a.any(1))[0].max()
    parts = {'body': (body, (W / 2, float(bottom)))}
    for k, v in imgs.items():
        parts['head_' + k.replace(':', '_')] = (head_and_body(v, cut)[0], neck)
    write(out, parts, ['body'] + [p for p in parts if p != 'body'], H, W, bottom)


def write(out, parts, order, H, W, bottom):
    os.makedirs(out, exist_ok=True)
    rig = {'canvas': [W, H], 'feet': [W / 2, float(bottom)], 'parts': []}
    for name in order:
        img, (px, py) = parts[name]
        save(out, name, img)
        rig['parts'].append({'name': name, 'pivot': [round(float(px), 1), round(float(py), 1)]})
    json.dump(rig, open(os.path.join(out, 'rig.json'), 'w'), indent=1)
    print(out, [p['name'] for p in rig['parts']])


if __name__ == '__main__':
    mode, out = sys.argv[1:3]
    if mode == 'side':
        side(out, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        front(out, dict(a.split('=', 1) for a in sys.argv[3:]))
