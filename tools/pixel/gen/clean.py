"""Snap a generated 'fake pixel' image to a real sprite: remove the background, find the art's pixel
grid at the target size, sample one colour per cell, cut the palette, fit into a SIZE x SIZE canvas.
The result is a starting point for hand cleanup, not a finished sprite.

usage: python clean.py IN.png OUT.png [size=64] [colours=24] [fill=58: longer side of the sprite in px]
"""
import os
import sys
import numpy as np
from PIL import Image



def remove_background(a, tol=40):
    """flood-fill from the border through light, low-saturation pixels (white or a painted checkerboard)."""
    h, w = a.shape[:2]
    f = a.astype(int)
    light = (f.min(axis=2) > 150) & (f.max(axis=2) - f.min(axis=2) < tol)
    bg = np.zeros((h, w), bool)
    stack = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    while stack:
        y, x = stack.pop()
        if 0 <= y < h and 0 <= x < w and not bg[y, x] and light[y, x]:
            bg[y, x] = True
            stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    return ~bg


def snap(path, size=64, colours=24, fill=58):
    src = Image.open(path)
    a = np.asarray(src.convert('RGB'))
    alpha_in = np.asarray(src.convert('RGBA'))[..., 3]
    # an RGBA input (from cutout.py) already carries the mask; otherwise flood-fill the light background
    fg = alpha_in > 127 if alpha_in.min() < 128 else remove_background(a)
    ys, xs = np.where(fg)
    a, fg = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    # the generator's 'pixels' are uneven, so its own grid is not trusted: the sprite is sampled so
    # that its longer side fills `fill` pixels of the canvas
    cell = max(a.shape[:2]) / fill
    cols, rows = int(a.shape[1] / cell), int(a.shape[0] / cell)
    out = np.zeros((rows, cols, 3), np.uint8)
    alpha = np.zeros((rows, cols), bool)
    r = max(1, int(cell * 0.25))
    for j in range(rows):
        for i in range(cols):
            cy, cx = int((j + 0.5) * cell), int((i + 0.5) * cell)
            win = fg[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1]
            alpha[j, i] = win.mean() > 0.5
            px = a[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1][win]
            if len(px):
                out[j, i] = np.median(px, axis=0)
    im = Image.fromarray(out)
    q = im.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    q = np.asarray(q).copy()
    # one dark outline colour: every opaque pixel touching transparency becomes the darkest colour
    lum = q.astype(int) @ np.array([3, 6, 1])
    dark = q[np.unravel_index(np.argmin(np.where(alpha, lum, 10 ** 6)), lum.shape)]
    pad = np.pad(alpha, 1)
    edge = alpha & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    q[edge] = dark
    rgba = np.dstack([q, alpha.astype(np.uint8) * 255])
    sprite = Image.fromarray(rgba, 'RGBA')
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(sprite, ((size - cols) // 2, size - rows - 2))
    return canvas, cell


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 64
    colours = int(sys.argv[4]) if len(sys.argv) > 4 else 24
    fill = int(sys.argv[5]) if len(sys.argv) > 5 else 58
    im, cell = snap(src, size, colours, fill)
    im.save(dst)
    print(f'{os.path.basename(src)} cell={cell:.2f}')
