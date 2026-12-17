"""Base picture + face variants drawn by FLUX from it -> transparent frames that differ only in the face.

usage: python face_frames.py BASE.png BACK.png OUT_DIR name=VARIANT.png ...
BASE and the variants are 768x768 on a flat blue background; BACK is a transparent back view (split_sheet.py).
Each variant keeps the base's pixels except where it really differs (the face), with a soft edge, so the body does
not flicker when frames are swapped. Writes OUT_DIR/front.png, back.png and NAME.png, all the same size.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def cutout(rgb):
    bg = np.median(np.r_[rgb[:6].reshape(-1, 3), rgb[-6:].reshape(-1, 3)], 0)
    blue = ((rgb[..., 2] - np.maximum(rgb[..., 0], rgb[..., 1]) > 60) & (np.abs(rgb - bg).max(2) < 90)) | (np.abs(rgb - bg).max(2) < 40)
    lab, _ = ndi.label(blue)
    edge = set(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]) - {0}
    fg = ~np.isin(lab, list(edge))
    lab, n = ndi.label(fg)
    size = ndi.sum(fg, lab, range(1, n + 1))
    fg = np.isin(lab, 1 + np.where(size > size.max() * .02)[0])
    fg = ndi.binary_erosion(fg, iterations=1)
    out = rgb.copy()
    rim = fg & ~ndi.binary_erosion(fg, iterations=3)
    spill = rim & (out[..., 2] > np.maximum(out[..., 0], out[..., 1]) + 12)
    out[..., 2] = np.where(spill, np.maximum(out[..., 0], out[..., 1]) + 4, out[..., 2])
    return out, fg


def main():
    base_path, back_path, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    base = np.array(Image.open(base_path).convert('RGB')).astype(float)
    rgb, fg = cutout(base)
    ys, xs = np.where(fg)
    box = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
    save = lambda c, m, name: Image.fromarray(np.dstack([c.clip(0, 255).astype('uint8'), (m * 255).astype('uint8')])).crop(box).save(os.path.join(out, name))
    save(rgb, fg, 'front.png')
    for arg in sys.argv[4:]:
        name, path = arg.split('=')
        var = np.array(Image.open(path).convert('RGB').resize(base.shape[1::-1])).astype(float)
        # match the redrawn picture's tone to the base, measured where the two agree (fur, not eyes or mouth)
        same = fg & (np.abs(var - base).max(2) < 40)
        for c in range(3):
            a, b = var[..., c][same], base[..., c][same]
            var[..., c] = (var[..., c] - a.mean()) * (b.std() / max(a.std(), 1)) + b.mean()
        # and locally: a smooth per-area correction removes patches of lighter fur
        lo = lambda x: ndi.gaussian_filter(x * same[..., None], (12, 12, 0)) / np.maximum(ndi.gaussian_filter(same.astype(float), 12), 1e-3)[..., None]
        var = var + (lo(base) - lo(var))
        diff = (np.abs(var - base).max(2) > 70) & fg
        diff = ndi.binary_opening(diff, iterations=1)
        lab, n = ndi.label(ndi.binary_dilation(diff, iterations=6))
        size = ndi.sum(diff, lab, range(1, n + 1))
        keep = np.isin(lab, 1 + np.where(size > 40)[0]) & fg
        soft = ndi.gaussian_filter(ndi.binary_dilation(keep, iterations=3).astype(float), 2) * fg
        mixed = rgb * (1 - soft[..., None]) + var * soft[..., None]
        save(mixed, fg, name + '.png')
        print(name, 'face pixels', int(keep.sum()))
    back = Image.open(back_path).convert('RGBA')
    # same height and canvas as the front, feet on the same line
    fh = box[3] - box[1]
    bb = back.getbbox()
    back = back.crop(bb)
    scale = (ys.max() - ys.min() + 1) / back.height
    back = back.resize((round(back.width * scale), round(back.height * scale)), Image.LANCZOS)
    canvas = Image.new('RGBA', (box[2] - box[0], fh))
    canvas.paste(back, ((canvas.width - back.width) // 2, fh - 4 - back.height), back)
    canvas.save(os.path.join(out, 'back.png'))


if __name__ == '__main__':
    main()
