"""Master-study helper v2: recover the native pixel grid even when the published image was
scaled by a non-integer factor (Pinterest thumbnails) or drawn on graph paper.

- grid: a comb search over fractional cell sizes and offsets on the edge profile
  (score = edge energy on the comb minus edge energy half a cell away)
- colour: median of the cell centre, then near-identical colours are merged (no fixed palette size)

usage: python study2.py IMAGE OUT_PREFIX [x0,y0,x1,y1|-] [merge_threshold=26] [options]
options: paper  - erase light grey graph-paper lines before searching (art drawn on grid paper)
         cell=N - force the cell size (when the search locks onto a multiple or a fraction)
Study copies stay local (refs/); never commit other artists' work.
"""
import sys
import numpy as np
from PIL import Image


def edge_profiles(a):
    g = a.astype(np.float32).mean(axis=2)
    gx = np.abs(np.diff(g, axis=1)).sum(axis=0)          # vertical edges per column boundary
    gy = np.abs(np.diff(g, axis=0)).sum(axis=1)
    return gx, gy


def erase_paper(a):
    """graph-paper lines are light and unsaturated: paint them white so only the art makes edges."""
    a = a.copy()
    mx, mn = a.max(axis=2).astype(int), a.min(axis=2).astype(int)
    a[(mn > 150) & (mx - mn < 30)] = 255
    return a


def best_offset(prof, s):
    n = len(prof); p = prof / (prof.mean() + 1e-6)
    best = (-1e18, 0.0)
    for o in np.arange(0, s, 0.25):
        pos = np.arange(o, n - 1, s)
        idx = np.clip(np.round(pos).astype(int), 0, n - 1)
        mid = np.clip(np.round(pos + s / 2).astype(int), 0, n - 1)
        best = max(best, (p[idx].mean() - p[mid].mean(), o))
    return best[1]


def comb_search(prof, lo=3.0, hi=24.0, keep=0.8):
    """best (cell, offset) per cell size; then the SMALLEST cell whose score is close to the best,
    because every multiple of the true cell also lines up with the edges."""
    n = len(prof)
    p = prof / (prof.mean() + 1e-6)
    per = []
    for s in np.arange(lo, hi, 0.02):
        bs, bo = -1e18, 0.0
        for o in np.arange(0, s, 0.25):
            pos = np.arange(o, n - 1, s)
            idx = np.clip(np.round(pos).astype(int), 0, n - 1)
            mid = np.clip(np.round(pos + s / 2).astype(int), 0, n - 1)
            sc = p[idx].mean() - p[mid].mean()
            if sc > bs:
                bs, bo = sc, o
        per.append((s, bo, bs))
    top = max(x[2] for x in per)
    for s, o, sc in per:
        if sc >= keep * top:
            # refine: best score within +-0.3 of this cell
            near = [x for x in per if abs(x[0] - s) <= 0.3]
            s2, o2, _ = max(near, key=lambda x: x[2])
            return s2, o2
    return per[0][0], per[0][1]


def recover(a, sx, ox, sy, oy, merge=26):
    h, w = a.shape[:2]
    cols = int((w - 1 - ox) // sx)
    rows = int((h - 1 - oy) // sy)
    out = np.zeros((rows, cols, 3), np.float32)
    r = max(1, int(min(sx, sy) * 0.22))
    for j in range(rows):
        cy = int(oy + (j + 0.5) * sy + 0.5)
        for i in range(cols):
            cx = int(ox + (i + 0.5) * sx + 0.5)
            win = a[max(0, cy - r):cy + r + 1, max(0, cx - r):cx + r + 1].reshape(-1, 3)
            out[j, i] = np.median(win, axis=0)
    # merge near-identical colours (greedy, by frequency)
    flat = out.reshape(-1, 3)
    keys, counts = np.unique(np.round(flat / 4) * 4, axis=0, return_counts=True)
    order = np.argsort(-counts)
    centers = []
    for k in keys[order]:
        if not any(np.linalg.norm(k - c) < merge for c in centers):
            centers.append(k)
    centers = np.array(centers)
    d = np.linalg.norm(flat[:, None, :] - centers[None, :, :], axis=2)
    snapped = centers[d.argmin(axis=1)].reshape(out.shape)
    return np.clip(snapped, 0, 255).astype(np.uint8), len(centers)


if __name__ == '__main__':
    src, prefix = sys.argv[1], sys.argv[2]
    im = Image.open(src).convert('RGB')
    if len(sys.argv) > 3 and sys.argv[3] != '-':
        x0, y0, x1, y1 = map(int, sys.argv[3].split(','))
        im = im.crop((x0, y0, x1, y1))
    merge = float(sys.argv[4]) if len(sys.argv) > 4 else 26
    opts = sys.argv[5:]
    a = np.asarray(im)
    if 'paper' in opts:
        a = erase_paper(a)
    gx, gy = edge_profiles(a)
    force = [float(o[5:]) for o in opts if o.startswith('cell=')]
    if force:
        sx = sy = force[0]
        ox, oy = best_offset(gx, sx), best_offset(gy, sy)
    else:
        sx, ox = comb_search(gx)
        sy, oy = comb_search(gy)
    if not force and abs(sx - sy) / min(sx, sy) > 0.08:      # pixels are square: trust the axis with the smaller cell
        s = min(sx, sy)
        prof = gy if sx == s else gx
        sy2, oy2 = comb_search(prof, lo=s - 0.3, hi=s + 0.3, keep=1.0)
        if sx == s:
            sy, oy = sy2, oy2
        else:
            sx, ox = sy2, oy2
    nat, ncol = recover(a, sx, ox, sy, oy, merge)
    Image.fromarray(nat).save(prefix + '_native.png')
    print(f'cell=({sx:.2f},{sy:.2f}) offset=({ox:.2f},{oy:.2f}) native={nat.shape[1]}x{nat.shape[0]} colours={ncol}')
