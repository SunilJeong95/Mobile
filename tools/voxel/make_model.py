"""Image-to-3D points -> a small coloured cube model for the game.

usage: python make_model.py POINTS.npz FRONT.png BACK.png OUT.json [height=64] [quarter turns, to override the guess]

FRONT and BACK are the transparent pictures the 3D was made from. They decide which way the model faces and how
bright it should be. The shape, face and colours stay the model's own; only the shadows painted into the colours are
lifted, because the game adds its own light. Needs numpy, scipy and Pillow.
"""
import base64
import json
import sys
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree


def cubes(path, height):
    """Points -> (solid, rgb) arrays indexed x, y, z with the model's bottom at y = 0."""
    d = np.load(path)
    keep = d['alpha'] > .3
    p, c, a = d['xyz'][keep], d['rgb'][keep], d['alpha'][keep]
    lo, hi = np.percentile(p, .01, 0), np.percentile(p, 99.99, 0)
    s = (hi[1] - lo[1]) / height
    g = np.floor((p - lo) / s).astype(int)
    dim = np.ceil((hi - lo) / s).astype(int) + 1
    ok = ((g >= 0) & (g < dim)).all(1)
    g, c, a = g[ok], c[ok], a[ok]
    key = np.ravel_multi_index(g.T, dim)
    weight = np.bincount(key, a, dim.prod())
    solid = (weight > np.median(weight[weight > 0]) * .2).reshape(dim)
    label, n = ndi.label(solid, np.ones((3, 3, 3)))
    size = ndi.sum(solid, label, range(1, n + 1))
    solid = np.isin(label, 1 + np.where(size > 30)[0])
    order = np.argsort(key, kind='stable')
    cells, start, count = np.unique(key[order], return_index=True, return_counts=True)
    c = c[order]
    rgb = np.zeros((dim.prod(), 3))
    for k, i, m in zip(cells, start, count):
        rgb[k] = np.median(c[i:i + m], 0)
    rgb = rgb.reshape(*dim, 3)
    rgb[~solid] = 0
    return solid, rgb


def turned(v, quarter):
    return np.rot90(v, quarter, (0, 2))


def look(solid, rgb, back=False):
    """Straight picture of the front (+z) or the back, 48 x 48, with its mask."""
    if back:
        solid, rgb = solid[::-1, :, ::-1], rgb[::-1, :, ::-1]
    depth = solid.shape[2] - 1 - np.argmax(solid[:, :, ::-1], 2)
    mask = solid.any(2)
    x, y = np.indices(mask.shape)
    return fit(rgb[x, y, depth].transpose(1, 0, 2)[::-1], mask.T[::-1])


def fit(rgb, mask):
    ys, xs = np.where(mask)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    im = Image.fromarray((rgb * 255).clip(0, 255).astype('uint8')).crop(box).resize((48, 48), Image.BOX)
    m = Image.fromarray((mask * 255).astype('uint8')).crop(box).resize((48, 48), Image.BOX)
    return np.array(im) / 255., np.array(m) > 127, (box[2] - box[0]) / (box[3] - box[1])


def picture(path):
    a = np.array(Image.open(path).convert('RGBA')) / 255.
    return a[..., :3], a[..., 3] > .5


def ink(rgb, mask):
    """Share of the top two thirds that is near-black: eyes and nose, so the front has more of it than the back."""
    v = rgb.max(-1)
    dark = (v < .16) & (v - rgb.min(-1) < .06) & mask
    return dark[:32].sum() / max(mask[:32].sum(), 1)


def facing(solid, rgb, front, back):
    """Quarter turns that make the model match both pictures best. The eyes must end up on the front."""
    best = []
    want = ink(*front[:2]) - ink(*back[:2])
    for q in range(4):
        s, c = turned(solid, q), turned(rgb, q)
        cost = 0
        for view, target in ((look(s, c), front), (look(s, c, True), back)):
            both = view[1] & target[1]
            cost += np.abs(view[0] - target[0])[both].mean() + (view[1] ^ target[1]).mean() + .3 * abs(np.log(view[2] / target[2]))
        cost += 6 * abs(ink(*look(s, c)[:2]) - ink(*look(s, c, True)[:2]) - want)
        best.append(cost)
    print('  facing cost', np.round(best, 3))
    return int(np.argmin(best))


def weighted(x, w, q):
    order = np.argsort(x)
    c = np.cumsum(w[order])
    return x[order][np.searchsorted(c, q * c[-1])]


def tidy(skin, rgb, pictures):
    """Replaces hues the pictures do not have (leftover blue backdrop) and single stray cubes by their surroundings."""
    pix = np.concatenate([p[ndi.binary_erosion(m, iterations=5)][::7] for p, m in pictures])
    hue = lambda c: (c - c.min(-1, keepdims=True)) / np.maximum(c.max(-1, keepdims=True), .12)
    at = np.argwhere(skin)
    col = rgb[skin]
    blue = (hue(col)[:, 2] > .25) & (cKDTree(hue(pix)).query(hue(col), 8)[0][:, -1] > .12)
    tree = cKDTree(at)
    out = col.copy()
    good = cKDTree(at[~blue])
    if blue.any():
        out[blue] = np.median(col[~blue][good.query(at[blue], 9)[1]], 1)
    for i, around in enumerate(tree.query_ball_point(at, 1.8)):
        c = out[around]
        if np.median(c.max(1)) < .2:                          # inside an eye: keep its highlight
            col[i] = out[i]
        elif (np.abs(c - out[i]).max(1) < .12).sum() <= 2 and len(around) > 5:
            col[i] = np.median(c, 0)
        else:
            col[i] = out[i]
    return col


def lift(rgb, pictures, behind=None):
    """Evens out painted shadows: cubes of one hue move toward the brightness that hue has in the pictures."""
    def parts(c):
        v = c.max(-1)
        return v, c / np.maximum(v, 1e-4)[..., None]
    pix = np.concatenate([p[m][::7] for p, m in pictures])
    pv, pt = parts(pix)
    v, tone = parts(rgb)
    ink = (v < .16) & ((1 - tone.min(-1)) * v < .05)            # eyes, nose, dark stripes
    back, mask = pictures[1]
    bv = back[mask].max(-1)
    if behind is not None and ((bv < .16) & (bv - back[mask].min(-1) < .06)).mean() < .015:
        ink &= ~behind                                          # the back picture has no black: this is shadow
    sample = np.concatenate([tone[~ink], pt[pv > .25]])
    centre, _ = kmeans2(sample, 10, minit='++', seed=1)
    # Every cube listens to all nearby hues, not just one, so greys do not break into patches.
    near = lambda t: np.exp(-((t[:, None] - centre[None]) ** 2).sum(-1) / (2 * .07 ** 2)) + 1e-12
    mine, theirs = near(tone), near(pt)
    gain, total = np.zeros(len(v)), np.zeros(len(v))
    for k in range(len(centre)):
        w = mine[:, k] * ~ink
        t = theirs[:, k] * (pv > .2)
        if w.sum() < 1:
            continue
        ref = max(weighted(v, w, .75), .05)
        goal = max(ref, weighted(pv, t, .6)) if t.sum() > 40 else ref
        gain += mine[:, k] * np.log(goal / ref ** .42)
        total += mine[:, k]
    out = np.exp(gain / np.maximum(total, 1e-12)) * np.maximum(v, .03) ** .42
    out = np.where(ink, v * .8, out)
    return (tone * out[:, None]).clip(0, 1)


def sparkle(skin, before, col):
    """Eye highlights are pure white, which the game never shades."""
    at = np.argwhere(skin)
    v = before.max(1)
    ink = v < .16
    plain = (v - before.min(1)) / np.maximum(v, .01) < .3
    out = col.copy()
    for i in np.where(~ink & plain & (v > .3))[0]:
        near = np.abs(at - at[i]).max(1) <= 3
        if ink[near].mean() > .5:
            out[i] = 1
    return out


def main():
    src, front, back, dst = sys.argv[1:5]
    height = int(sys.argv[5]) if len(sys.argv) > 5 else 64
    solid, rgb = cubes(src, height)
    pics = [picture(front), picture(back)]
    q = facing(solid, rgb, *[fit(*p) for p in pics]) if len(sys.argv) < 7 else int(sys.argv[6])
    solid, rgb = turned(solid, q), turned(rgb, q)
    full = ndi.binary_fill_holes(solid)
    skin = full & ~ndi.binary_erosion(full)
    # Cubes closed in by the fill have no colour yet; they take the nearest one.
    idx = ndi.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = rgb[tuple(idx)]
    clean = tidy(skin, rgb, pics)
    behind = np.argwhere(skin)[:, 2] < full.shape[2] * .45
    col = sparkle(skin, clean, lift(clean, pics, behind))
    palette, pick = kmeans2(col, min(96, len(col)), minit='++', seed=1)
    palette = (palette * 255).round().clip(0, 255).astype(int)
    palette, pick = np.vstack([palette, [255] * 3]), np.where((col == 1).all(1), len(palette), pick)
    vol = np.zeros(full.shape, np.uint8)                      # 0 empty, 1 inside, 2.. palette
    vol[full] = 1
    vol[skin] = pick + 2
    data = base64.b64encode(zlib.compress(vol.tobytes(), 9)).decode()
    with open(dst, 'w') as f:
        json.dump({'size': list(vol.shape), 'palette': [('%02x%02x%02x' % tuple(c)) for c in palette], 'cubes': data}, f)
    print(dst, vol.shape, 'cubes', int(full.sum()), 'turn', q, round(len(data) / 1024, 1), 'KB')


if __name__ == '__main__':
    main()
