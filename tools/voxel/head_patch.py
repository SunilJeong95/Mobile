"""Put an item on a pet by redrawing only the top of its head: crop, let the image model add the item, paste back.

usage: python head_patch.py PET_DIR OUT_DIR KIND [SEED]
  PET_DIR  the pet's frames (front, blink, happy, sleep, back; RGBA, same size)
  KIND     dog | cat | hamster (only picks the ear wording)

Front and back each get one redraw. Because the model edits the very crop it was given, the item comes back in the
same place and size, so nothing has to be lined up afterwards. Only the item and a soft margin around it are taken
from the redraw; the face and body stay the frame's own pixels. The front patch is reused for blink/happy/sleep,
which differ from front only in the face. OUT_DIR gets the five frames padded at the top, feet on the same line,
plus crop_*.png / redraw_*.png for checking.
"""
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import image_model as im  # noqa: E402

BLUE = np.array([60, 131, 231], float)
EARS = {'dog': ', the floppy ears hanging out below the cuff on both sides',
        'cat': ', the pointed ears poking out through the knit on both sides',
        'hamster': ', the small round ears poking out on both sides'}
HAT = ('The character now wears a cosy red knit beanie with a white folded cuff and a fluffy white pompom on top, '
       'sitting snugly on its head{}. ')
KEEP = ('Keep everything else exactly the same as the reference image: the same framing, the same size and position, '
        'same colours, same flat pure blue background. The beanie is built from the same small solid cubes, voxel art, '
        'same lighting.')
SIDE = {'front': 'A close-up crop of the head of a cute voxel art character. ',
        'back': 'A close-up crop of the back of the head of a cute voxel art character, seen from behind exactly as in '
                'the reference, no face visible. '}


def load(path):
    return np.array(Image.open(path).convert('RGBA')).astype(float)


def head_box(a, pad):
    """Square crop: the head (top 58% of the figure) plus the room above it for the item."""
    ys, xs = np.where(a > 128)
    top, bot = ys.min(), ys.max()
    y1 = int(top + (bot - top) * .58)
    y0 = max(0, top - pad)
    side = max(y1 - y0, xs.max() - xs.min() + 40)
    cx = (xs.min() + xs.max()) // 2
    return cx - side // 2, y1 - side, side


def crop(img, box):
    x0, y0, s = box
    out = np.zeros((s, s, 4))
    H, W = img.shape[:2]
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x0 + s), min(H, y0 + s)
    out[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = img[sy0:sy1, sx0:sx1]
    return out


def on_blue(c):
    a = c[..., 3:] / 255.
    return c[..., :3] * a + BLUE * (1 - a)


def hat_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red = (r > 70) & (r > g * 1.8) & (r > b * 1.8)
    # the cuff and pompom are cream, and grey where shaded (back views)
    white = (rgb.min(2) > 140) & (rgb.max(2) - rgb.min(2) < 60)
    m = red | white
    lab, n = ndi.label(ndi.binary_closing(m, iterations=2))
    if n == 0:
        return m
    size = ndi.sum(m, lab, range(1, n + 1))
    return ndi.binary_fill_holes(lab == 1 + np.argmax(size))


def align(src_c, red):
    """The model sometimes redraws the head bigger or shifted. Find the scale and shift that put the redraw's head
    back onto the original's and return the redraw warped by it. The two outlines are compared everywhere except
    where the redraw has the item (under it the original head is meant to be hidden): face, cheeks, ears, sides."""
    s = src_c.shape[0]
    q = 4
    small = lambda m: np.array(Image.fromarray((m * 255).astype('uint8')).resize((s // q, s // q), Image.BILINEAR)) > 127
    bg = np.linalg.norm(red - BLUE, axis=2) < 45
    r, g, b = red[..., 0], red[..., 1], red[..., 2]
    item = ((r > 70) & (r > g * 1.8) & (r > b * 1.8)) | ((red.min(2) > 140) & (red.max(2) - red.min(2) < 60))
    item = ndi.binary_dilation(item & ~bg, iterations=s // 100)
    if not item.any():
        return red
    a = small(src_c[..., 3] > 128)

    def warp(m, k, dx=0, dy=0, mode=Image.BILINEAR):
        # scale about the crop's bottom centre (the neck stays put), then shift
        return Image.fromarray(m).transform((s, s), Image.AFFINE, (1 / k, 0, s / 2 - s / 2 / k - dx / k, 0, 1 / k,
                                                                     s - s / k - dy / k), mode)

    def score(w, it):
        keep = ~it
        return (w & a & keep).sum() / max(((w | a) & keep).sum(), 1)

    fg8, it8 = ((~bg) * 255).astype('uint8'), (item * 255).astype('uint8')
    best = (-1, 1.0, 0, 0)
    for k in np.arange(.74, 1.27, .02):
        m = small(np.array(warp(fg8, k)) > 127)
        it = small(np.array(warp(it8, k)) > 127)
        for dy in range(-12, 13):
            for dx in range(-16, 17):
                v = score(np.roll(np.roll(m, dy, 0), dx, 1), np.roll(np.roll(it, dy, 0), dx, 1))
                if v > best[0]:
                    best = (v, k, dx * q, dy * q)
    iou, k, dx, dy = best
    same = score(small(~bg), small(item))
    print('   redraw scale', round(float(k), 2), 'shift', dx, dy, 'match', round(float(iou), 3), 'as drawn', round(float(same), 3))
    if iou < .8 or iou < same + .02:
        return red
    out = warp(red.clip(0, 255).astype('uint8'), k, dx, dy, Image.BICUBIC)
    out = np.array(out).astype(float)
    # warping leaves black where the redraw had nothing: that is background
    out[np.array(warp(np.full((s, s), 255, 'uint8'), k, dx, dy)) < 128] = BLUE
    return out


def patch(src_c, redraw, back=False):
    """Returns (rgb, soft, remove, keep) in crop coordinates.

    The item is traced from the redraw itself: every column that has the hat's red is taken from the top down to the
    bottom of the cream cuff under it (cream that differs from what the original had there, so a white muzzle or a
    grey cheek below the cuff stops the walk). Cuff parts sticking out sideways past the red are added when they
    touch it. A plain difference is not enough: a cream cuff over beige fur barely differs."""
    s = src_c.shape[0]
    red = np.array(Image.fromarray(redraw).resize((s, s), Image.LANCZOS)).astype(float)
    red = align(src_c, red)
    bg = np.linalg.norm(red - BLUE, axis=2) < 45
    fg = ndi.binary_opening(~bg, iterations=1)
    old = src_c[..., 3] > 128
    d = np.abs(red - on_blue(src_c)).sum(2)
    r, g, b = red[..., 0], red[..., 1], red[..., 2]
    is_red = (r > 70) & (r > g * 1.8) & (r > b * 1.8) & fg
    is_red = ndi.binary_opening(is_red, iterations=1)
    lab, n = ndi.label(is_red)
    is_red = lab == 1 + np.argmax(ndi.sum(is_red, lab, range(1, n + 1)))
    new = (d > 40) | ~old
    if back:
        # a shaded cuff over grey fur barely differs; the cuff is warm grey, the fur neutral (no face to protect here)
        new |= (r - b) > 15
    cream = (red.min(2) > 120) & (red.max(2) - red.min(2) < 60) & fg & new
    keep = np.zeros_like(fg)
    gap = max(2, s // 150)
    for x in np.where(is_red.any(0))[0]:
        y = np.where(is_red[:, x])[0].max()
        miss = 0
        while y + 1 < s and miss <= gap:
            y += 1
            miss = 0 if (cream[y, x] or is_red[y, x]) else miss + 1
        keep[:y - miss + 1, x] = fg[:y - miss + 1, x]
    # pompom and cuff overhangs: cream touching what is already traced
    lab, n = ndi.label(cream | keep)
    keep = np.isin(lab, np.unique(lab[keep])) & (lab > 0)
    keep = ndi.binary_fill_holes(ndi.binary_closing(keep, iterations=2)) & fg
    rows = np.where(keep.any(1))[0]
    cuff = int(np.percentile(np.where(keep)[0], 99.5))
    soft = keep.astype(float)
    # old head pixels the redraw covered with background (hidden under the item): remove, above the cuff only
    # only where it would poke out above the item: per column, above the item's lower edge in that column. Below
    # it the original head stays even if the redraw dropped it (the model often redraws the head narrower)
    remove = np.zeros_like(old)
    for x in np.where(keep.any(0))[0]:
        low = np.where(keep[:, x])[0].max()
        remove[:low, x] = old[:low, x] & bg[:low, x]
    print('   item rows', rows.min(), '-', cuff, 'of', s, ' pixels', int(keep.sum()))
    return red, soft, remove, keep


def grid(frame):
    """Pitch and offset of the pet's drawn cubes (x and y), measured on the frame itself."""
    a = frame[..., 3] > 127
    g = frame[..., :3].mean(-1)
    ex = (np.abs(np.diff(g, axis=1)) * (a[:, 1:] & a[:, :-1])).sum(0)
    ey = (np.abs(np.diff(g, axis=0)) * (a[1:] & a[:-1])).sum(1)
    px, ox = im.lines(ex)
    py, oy = im.lines(ey)
    return px, ox, py, oy


def apply(frame, box, red, soft, remove, keep, g):
    """Item cells are snapped to the pet's own cube grid: a cell that is mostly item becomes one whole cube in the
    redraw's colour there (with the same light top / dark bottom edges as the drawn cubes); every other cell keeps
    the frame's pixels. So the item has the pet's cube size and hard, clean edges."""
    x0, y0, s = box
    H, W = frame.shape[:2]
    R = np.zeros((H, W, 3))
    K = np.zeros((H, W))
    X = np.zeros((H, W), bool)
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x0 + s), min(H, y0 + s)
    cy, cx = slice(sy0 - y0, sy1 - y0), slice(sx0 - x0, sx1 - x0)
    R[sy0:sy1, sx0:sx1], K[sy0:sy1, sx0:sx1], X[sy0:sy1, sx0:sx1] = red[cy, cx], keep[cy, cx], remove[cy, cx]
    out = frame.copy()
    px, ox, py, oy = g
    for r in range(int((sy0 - oy) // py) - 1, int((sy1 - oy) // py) + 2):
        ya, yb = int(round(oy + r * py)), int(round(oy + (r + 1) * py))
        if yb <= 0 or ya >= H:
            continue
        ya, yb = max(ya, 0), min(yb, H)
        for c in range(int((sx0 - ox) // px) - 1, int((sx1 - ox) // px) + 2):
            xa, xb = int(round(ox + c * px)), int(round(ox + (c + 1) * px))
            if xb <= 0 or xa >= W:
                continue
            xa, xb = max(xa, 0), min(xb, W)
            k = K[ya:yb, xa:xb]
            # edge cells: half-covered is enough where the pet had nothing (the item's rim), else most of the cell
            need = .5 if frame[ya:yb, xa:xb, 3].mean() > 128 else .3
            if k.mean() > need:
                col = np.median(R[ya:yb, xa:xb][k > .5], axis=0)
                blk = np.ones((yb - ya, xb - xa, 3)) * col
                e = max(1, int(px * .12))
                blk[:e] *= 1.04
                blk[:, :e] *= 1.02
                blk[-e:] *= .92
                blk[:, -e:] *= .95
                out[ya:yb, xa:xb, :3] = blk.clip(0, 255)
                out[ya:yb, xa:xb, 3] = 255
            elif X[ya:yb, xa:xb].mean() > .25 or (k.mean() > .15 and frame[ya:yb, xa:xb, 3].mean() < 200):
                out[ya:yb, xa:xb, 3] = 0
    # thin leftover lines of the old outline around the item (narrower than a third of a cube): drop
    a = out[..., 3] > 20
    thin = a & ~ndi.binary_opening(a, iterations=max(1, int(px / 6)))
    zone = np.zeros_like(a)
    zone[sy0:sy1, sx0:sx1] = ndi.binary_dilation(K > .5, iterations=int(px))[sy0:sy1, sx0:sx1]
    out[thin & zone, 3] = 0
    # leftover slivers of the old head (smaller than two cubes, not attached to the pet): drop
    lab, n = ndi.label(out[..., 3] > 20)
    if n > 1:
        size = ndi.sum(np.ones(lab.shape), lab, range(1, n + 1))
        small = np.isin(lab, 1 + np.where(size < px * py * 2)[0])
        out[small, 3] = 0
    return out


def main():
    pet, out, kind = sys.argv[1:4]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    os.makedirs(out, exist_ok=True)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pixel', 'gen'))
    import torch
    import styles3d as S
    pipe = None
    names = ('front', 'blink', 'happy', 'sleep', 'back')
    frames = {n: load(os.path.join(pet, n + '.png')) for n in names}
    pad = int(frames['front'].shape[0] * .3)
    sp = int(frames['front'].shape[1] * .12)
    frames = {n: np.pad(f, ((pad * 2, 0), (sp, sp), (0, 0))) for n, f in frames.items()}
    patches = {}
    for side in ('front', 'back'):
        box = head_box(frames[side][..., 3], pad)
        c = crop(frames[side], box)
        Image.fromarray(on_blue(c).astype('uint8')).resize((768, 768), Image.LANCZOS).save(f'{out}/crop_{side}.png')
        f = f'{out}/redraw_{side}.png'
        if not os.path.exists(f):
            if pipe is None:
                pipe = S.load(torch.bfloat16)
                pipe.to('mps')
            t = time.time()
            r = pipe(prompt=SIDE[side] + HAT.format(EARS[kind] if side == 'front' else '') + KEEP,
                     image=[Image.open(f'{out}/crop_{side}.png')], height=768, width=768, num_inference_steps=16,
                     generator=torch.Generator('cpu').manual_seed(seed), output='images')
            r[0].save(f)
            print(f, round(time.time() - t), 's', flush=True)
        print(' ', side)
        patches[side] = (box,) + patch(c, np.array(Image.open(f).convert('RGB')), side == 'back') + (grid(frames[side]),)
        print('   cube', [round(float(v), 2) for v in patches[side][-1]])
    for n in names:
        res = apply(frames[n], *patches['back' if n == 'back' else 'front'])
        Image.fromarray(res.clip(0, 255).astype('uint8')).save(f'{out}/{n}.png')
    ims = [Image.open(f'{out}/{n}.png') for n in names]
    top = max(0, min(i.getbbox()[1] for i in ims) - 4)
    for n, i in zip(names, ims):
        i.crop((0, top, i.width, i.height)).save(f'{out}/{n}.png')
    print(out, 'done')


if __name__ == '__main__':
    main()
