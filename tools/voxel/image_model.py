"""Straight front and back pictures -> a cube model whose colours are the pictures' own pixels.

usage:
  python image_model.py FRONT.png BACK.png OUT.json [height=64|drawn]             shape puffed up from the outline
                                                     drawn: one cube per cube drawn in the picture
  python image_model.py FRONT.png BACK.png OUT.json [height] --shape POINTS.npz [turns]   shape from the 3D model

FRONT and BACK are transparent pictures from split_sheet.py of a sheet drawn with straight (not three-quarter)
views. Every cube seen from the front takes the front picture's pixel at that spot, every cube seen from the back
the back picture's (mirrored), so the face and markings are exactly as drawn.

Without --shape the depth comes from the outline alone: each part is puffed into a round cross-section as thick
as it is wide (head, body, ears, legs each by their own width). Needs numpy, scipy and Pillow.
"""
import base64
import json
import os
import sys
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def lines(profile, lo=9.0, hi=18.0):
    """Pitch and offset of the drawn cube edges along one axis: where the edge strength repeats best."""
    best = (0, lo, 0.0)
    n = len(profile)
    for pitch in np.arange(lo, hi, .05):
        for off in np.arange(0, pitch, .5):
            at = np.round(np.arange(off, n, pitch)).astype(int)
            at = at[at < n]
            score = profile[at].mean()
            if score > best[0]:
                best = (score, pitch, off)
    return best[1], best[2]


def cells(path, mirror=False, pitch=None):
    """Picture -> (rgb, mask) with one entry per cube drawn in the picture. Each cube takes the middle of its
    drawn square, so the colours are the picture's own and never blended across a cube edge."""
    im = Image.open(path).convert('RGBA')
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.array(im).astype(float)
    alpha = a[..., 3] > 127
    ys, xs = np.where(alpha)
    a, alpha = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    grey = a[..., :3].mean(-1)
    edge_x = (np.abs(np.diff(grey, axis=1)) * (alpha[:, 1:] & alpha[:, :-1])).sum(0)
    edge_y = (np.abs(np.diff(grey, axis=0)) * (alpha[1:] & alpha[:-1])).sum(1)
    px, ox = lines(edge_x) if pitch is None else (pitch[0], lines(edge_x, pitch[0], pitch[0] + .01)[1])
    py, oy = lines(edge_y) if pitch is None else (pitch[1], lines(edge_y, pitch[1], pitch[1] + .01)[1])
    bx = np.arange(ox + .5 - px, a.shape[1] + px, px)
    by = np.arange(oy + .5 - py, a.shape[0] + py, py)
    W, H = len(bx) - 1, len(by) - 1
    rgb, mask = np.zeros((W, H, 3)), np.zeros((W, H), bool)
    for i in range(W):
        for j in range(H):
            x0, x1 = bx[i] + px * .3, bx[i + 1] - px * .3
            y0, y1 = by[j] + py * .3, by[j + 1] - py * .3
            xi = slice(max(int(np.ceil(x0)), 0), max(int(np.floor(x1)) + 1, 0))
            yi = slice(max(int(np.ceil(y0)), 0), max(int(np.floor(y1)) + 1, 0))
            m = alpha[yi, xi]
            if m.size and m.mean() > .5:
                mask[i, H - 1 - j] = True
                rgb[i, H - 1 - j] = np.median(a[yi, xi, :3][m], 0) / 255
    xs_, ys_ = np.where(mask)
    rgb, mask = rgb[xs_.min():xs_.max() + 1, ys_.min():ys_.max() + 1], mask[xs_.min():xs_.max() + 1, ys_.min():ys_.max() + 1]
    print('  ', os.path.basename(path), 'cube', round(px, 2), 'x', round(py, 2), 'px ->', mask.shape, 'cubes')
    return rgb, mask, (px, py)


def grid(path, height, mirror=False):
    """Picture -> (rgb, mask) with `height` rows, one row per cube, cropped to the character."""
    im = Image.open(path).convert('RGBA')
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.array(im)
    ys, xs = np.where(a[..., 3] > 127)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    w = max(1, round(im.width * height / im.height))
    rgb = np.array(im.convert('RGB').resize((w, height), Image.BOX)) / 255.
    # colours of the most common pixel in each cell keep edges crisp (BOX would blur eye rims)
    near = np.array(im.convert('RGB').resize((w, height), Image.NEAREST)) / 255.
    mask = np.array(im.getchannel('A').resize((w, height), Image.BOX)) > 127
    crisp = np.abs(rgb - near).max(-1) > .25
    rgb[crisp] = near[crisp]
    return rgb[::-1].transpose(1, 0, 2), mask[::-1].T              # index [x, y], y up


def pad(a, w):
    out = np.zeros((w,) + a.shape[1:], a.dtype)
    o = (w - a.shape[0]) // 2
    out[o:o + a.shape[0]] = a
    return out


def puff(mask):
    """Half thickness per column: a round cross-section for every part, sized by that part's own width."""
    dist = ndi.distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    local = ndi.grey_dilation(dist, size=(9, 9))
    return np.where(mask, np.sqrt(np.clip(dist * (2 * local - dist), 0, None)), 0) * .85


def sparkle(rgb, mask):
    """Near-white pixels inside dark eyes become pure white, which the game never shades."""
    v = rgb.max(-1)
    dark = (v < .2) & mask
    near = ndi.uniform_filter(dark.astype(float), 5) > .35
    white = (rgb.min(-1) > .85) & near
    out = rgb.copy()
    out[white] = 1
    return out


def save(vol_rgb, solid, dst):
    full = ndi.binary_fill_holes(solid)
    skin = full & ~ndi.binary_erosion(full)
    col = vol_rgb[skin]
    pure = (col >= 1).all(1)
    palette, pick = kmeans2(col[~pure], min(96, int((~pure).sum())), minit='++', seed=1)
    palette = (palette * 255).round().clip(0, 255).astype(int)
    idx = np.zeros(len(col), int)
    idx[~pure] = pick
    idx[pure] = len(palette)
    palette = np.vstack([palette, [255] * 3])
    vol = np.zeros(full.shape, np.uint8)
    vol[full] = 1
    vol[skin] = idx + 2
    data = base64.b64encode(zlib.compress(vol.tobytes(), 9)).decode()
    with open(dst, 'w') as f:
        json.dump({'size': list(vol.shape), 'palette': ['%02x%02x%02x' % tuple(c) for c in palette], 'cubes': data}, f)
    print(dst, vol.shape, 'cubes', int(full.sum()), round(len(data) / 1024, 1), 'KB')


def paint(solid, front, back, fill=None):
    """Cubes seen from the front take the front pixel, from the back the back pixel; the rest the nearer one."""
    D = solid.shape[2]
    zs = np.arange(D)
    has = solid.any(2)
    first = np.where(has, D - 1 - np.argmax(solid[:, :, ::-1], 2), 0)   # front-most z per column
    last = np.where(has, np.argmax(solid, 2), 0)
    t = np.clip((zs[None, None, :] - last[..., None]) / np.maximum(first - last, 1)[..., None], 0, 1)
    f_rgb, f_mask = front
    b_rgb, b_mask = back
    fc = np.where(f_mask[..., None], f_rgb, np.where(b_mask[..., None], b_rgb, 0))
    bc = np.where(b_mask[..., None], b_rgb, fc)
    w = (t > .5)[..., None]
    rgb = np.where(w, fc[:, :, None, :], bc[:, :, None, :])
    if fill is not None:
        missing = ~(f_mask | b_mask)
        rgb[missing] = fill[missing]
    rgb[~solid] = 0
    return rgb


def main():
    args = [a for a in sys.argv[1:]]
    shape = None
    if '--shape' in args:
        i = args.index('--shape')
        shape = args[i + 1:]
        args = args[:i]
    front_path, back_path, dst = args[:3]
    height = args[3] if len(args) > 3 else '64'
    if height == 'drawn':                       # one cube per cube drawn in the picture
        f_rgb, f_mask, pitch = cells(front_path)
        b_rgb, b_mask, _ = cells(back_path, mirror=True, pitch=pitch)
        rows = min(f_mask.shape[1], b_mask.shape[1])
        f_rgb, f_mask, b_rgb, b_mask = f_rgb[:, :rows], f_mask[:, :rows], b_rgb[:, :rows], b_mask[:, :rows]
    else:
        f_rgb, f_mask = grid(front_path, int(height))
        b_rgb, b_mask = grid(back_path, int(height), mirror=True)
    W = max(f_rgb.shape[0], b_rgb.shape[0])
    f_rgb, f_mask, b_rgb, b_mask = pad(f_rgb, W), pad(f_mask, W), pad(b_rgb, W), pad(b_mask, W)
    f_rgb = sparkle(f_rgb, f_mask)
    if shape is None:
        mask = f_mask | b_mask
        half = puff(mask)
        D = int(np.ceil(half.max())) * 2 + 3
        z = np.arange(D) - (D - 1) / 2
        solid = np.abs(z)[None, None, :] <= half[..., None]
        solid &= mask[..., None]
        save(paint(solid, (f_rgb, f_mask), (b_rgb, b_mask)), solid, dst)
        return
    import make_model as mm
    solid, rgb = mm.cubes(shape[0], f_mask.shape[1])
    q = int(shape[1]) if len(shape) > 1 else 0
    solid, rgb = mm.turned(solid, q), mm.turned(rgb, q)
    # line the model's outline up with the pictures: same height already, centre the widths
    cols = np.where(solid.any((1, 2)))[0]
    solid, rgb = solid[cols.min():cols.max() + 1], rgb[cols.min():cols.max() + 1]
    sw = solid.shape[0]
    pics = [pad(a, max(W, sw)) for a in (f_rgb, f_mask, b_rgb, b_mask)]
    solid, rgb = pad(solid, max(W, sw)), pad(rgb, max(W, sw))
    rows = min(solid.shape[1], pics[0].shape[1])
    solid, rgb = solid[:, :rows], rgb[:, :rows]
    pics = [p[:, :rows] for p in pics]
    save(paint(solid, (pics[0], pics[1]), (pics[2], pics[3]), fill=rgb), solid, dst)


if __name__ == '__main__':
    main()
