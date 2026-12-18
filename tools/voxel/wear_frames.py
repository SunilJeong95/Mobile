"""Put an item on a pet's frames using a picture the image model drew of the pet already wearing it.

usage: python wear_frames.py PET_DIR OUT_DIR BASE_FRONT.png WEAR_FRONT.png BASE_BACK.png WEAR_BACK.png

PET_DIR holds the pet's frames (front, blink, happy, sleep from face_frames.py; back). BASE_* are the 768x768
blue-background pictures those frames were cut from; WEAR_* are the model's redraws of them wearing the item.
The redraw is scaled and moved onto the base (front: by the two eyes; back: by the body below the head), and only the
item and a soft margin around it are taken from it, so the shadow it casts and where it meets the ears come along,
while the face and body stay the base's own pixels. Parts of the old head that would stick out of the item are
removed. OUT_DIR gets the same frame names, padded at the top so the item fits; feet stay on the same line.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import face_frames as ff  # noqa: E402

PAD = 220          # room above the head for the item, in base pixels


def rgb(path):
    return np.array(Image.open(path).convert('RGB')).astype(float)


def eyes(img, fg):
    dark = (img.max(2) < 60) & fg
    dark[int(img.shape[0] * .6):] = False
    lab, n = ndi.label(dark)
    size = ndi.sum(dark, lab, range(1, n + 1))
    cs = [ndi.center_of_mass(dark, lab, i) for i in 1 + np.argsort(size)[-3:]]
    pair = max(((a, b) for i, a in enumerate(cs) for b in cs[i + 1:] if abs(a[0] - b[0]) < 40),
               key=lambda ab: abs(ab[0][1] - ab[1][1]))
    return np.array([[p[1], p[0]] for p in pair])


def body_box(fg):
    """Width and bottom of the seated body (the lowest fifth): used to line up back views, which have no eyes."""
    ys, xs = np.where(fg)
    lower = fg.copy()
    lower[:int(ys.max() - (ys.max() - ys.min()) * .2)] = False
    ly, lx = np.where(lower)
    return lx.min(), lx.max(), ly.max()


def warp(img, alpha, k, src, dst, shape):
    """Scale `img` by k about point src and move src onto dst; returns rgb and alpha on a canvas of `shape`."""
    inv = 1.0 / k
    # PIL affine maps output -> input: x_in = inv * (x_out - dst) + src
    coeff = (inv, 0, src[0] - inv * dst[0], 0, inv, src[1] - inv * dst[1])
    size = (shape[1], shape[0])
    out = Image.fromarray(img.clip(0, 255).astype('uint8')).transform(size, Image.AFFINE, coeff, Image.BICUBIC)
    a = Image.fromarray((alpha * 255).astype('uint8')).transform(size, Image.AFFINE, coeff, Image.BILINEAR)
    return np.array(out).astype(float), np.array(a) / 255.


def item_mask(img, fg):
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    red = (r > 110) & (r > g * 1.6) & (r > b * 1.6)
    white = (r > 205) & (g > 200) & (b > 190) & (np.abs(r - b) < 35)
    m = fg & (red | white)
    m[int(img.shape[0] * .5):] = False
    lab, n = ndi.label(ndi.binary_closing(m, iterations=2))
    size = ndi.sum(m, lab, range(1, n + 1))
    return ndi.binary_fill_holes(lab == 1 + np.argmax(size)) & fg


def blend(frames, base, wear, back=False):
    """Returns a function frame_rgba -> frame_rgba with the item, all in padded base-canvas coordinates."""
    b_rgb, b_fg = ff.cutout(base)
    w_rgb, w_fg = ff.cutout(wear)
    H, W = base.shape[:2]
    shape = (H + PAD, W)
    if back:
        bl, br, bb = body_box(b_fg)
        wl, wr, wb = body_box(w_fg)
        k = (br - bl) / (wr - wl)
        src, dst = np.array([(wl + wr) / 2, wb]), np.array([(bl + br) / 2, bb + PAD])
    else:
        eb, ew = eyes(base, b_fg), eyes(wear, w_fg)
        k = np.linalg.norm(eb[1] - eb[0]) / np.linalg.norm(ew[1] - ew[0])
        src, dst = ew.mean(0), eb.mean(0) + [0, PAD]
    w_img, w_a = warp(w_rgb, w_fg.astype(float), k, src, dst, shape)
    hat = item_mask(w_img, w_a > .5)
    cuff = np.where(hat.any(1))[0].max()
    take = ndi.binary_dilation(hat, iterations=24) & (w_a > .5)
    take[cuff + 30:] = False
    soft = ndi.gaussian_filter(take.astype(float), 3) * (w_a > .5)
    soft = np.maximum(soft, hat)
    # the old head may poke out around the item: above the cuff, keep only what the redraw also has
    above = np.zeros(shape, bool)
    above[:cuff] = True
    print('  scale', round(float(k), 3), 'item rows', int(np.where(hat.any(1))[0].min()), '-', int(cuff))

    def apply(frame_rgb, frame_a):
        f_rgb = np.zeros(shape + (3,))
        f_a = np.zeros(shape)
        f_rgb[PAD:], f_a[PAD:] = frame_rgb, frame_a
        f_a = np.where(above & (w_a < .5), 0, f_a)
        out_rgb = f_rgb * (1 - soft[..., None]) + w_img * soft[..., None]
        out_a = f_a * (1 - soft) + w_a * soft
        return out_rgb, out_a
    return apply


def main():
    pet, out, bf, wf, bb, wb = sys.argv[1:7]
    os.makedirs(out, exist_ok=True)
    base_f, base_b = rgb(bf), rgb(bb)
    # where the frames were cut from the base canvas (face_frames.py crops to the outline plus 4 px)
    _, fg = ff.cutout(base_f)
    ys, xs = np.where(fg)
    x0, y0 = xs.min() - 4, ys.min() - 4
    front = blend(None, base_f, rgb(wf))
    back = blend(None, base_b, rgb(wb), back=True)
    for name in ('front', 'blink', 'happy', 'sleep', 'back'):
        im = np.array(Image.open(os.path.join(pet, name + '.png')).convert('RGBA')).astype(float)
        H, W = base_f.shape[:2]
        canvas = np.zeros((H, W, 4))
        if name == 'back':
            # back.png is scaled onto the front's canvas size; put it back where the back base had it
            _, bfg = ff.cutout(base_b)
            bys, bxs = np.where(bfg)
            src = Image.fromarray(im.astype('uint8')).crop(Image.fromarray(im.astype('uint8')).getbbox())
            src = src.resize((bxs.max() - bxs.min() + 1, bys.max() - bys.min() + 1), Image.LANCZOS)
            canvas_im = Image.new('RGBA', (W, H))
            canvas_im.paste(src, (bxs.min(), bys.min()), src)
            canvas = np.array(canvas_im).astype(float)
            f_rgb, f_a = back(canvas[..., :3], canvas[..., 3] / 255.)
        else:
            canvas[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = im
            f_rgb, f_a = front(canvas[..., :3], canvas[..., 3] / 255.)
        res = Image.fromarray(np.dstack([f_rgb.clip(0, 255), f_a * 255]).astype('uint8'))
        res.save(os.path.join(out, name + '.png'))
    # crop all frames the same way: same width as the originals, feet on the same line
    frames = [Image.open(os.path.join(out, n + '.png')) for n in ('front', 'blink', 'happy', 'sleep', 'back')]
    top = min(f.getbbox()[1] for f in frames) - 4
    w0 = Image.open(os.path.join(pet, 'front.png')).width
    for n, f in zip(('front', 'blink', 'happy', 'sleep', 'back'), frames):
        f.crop((x0, top, x0 + w0, y0 + PAD + Image.open(os.path.join(pet, 'front.png')).height)).save(os.path.join(out, n + '.png'))
    print(out, 'frames padded by', y0 + PAD - top, 'px at the top')


if __name__ == '__main__':
    main()
