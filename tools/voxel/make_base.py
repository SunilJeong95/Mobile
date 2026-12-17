"""Turn a cube model made by an image-to-3D model into a recolourable body for the creature generator.

The painted colours are thrown away (the back of such models is usually black). Every cube gets a role instead:
F fur, S second colour, B belly, P cheek, I inner ear, D dark, C collar, H horn, W eye white. The light variation the
model painted on the front is kept as a faint shade.

usage: python make_base.py CUBES.json SPECIES OUT.json     (needs numpy and scipy)
"""
import base64, colorsys, json, sys, zlib
import numpy as np
from scipy import ndimage as N

ROLES = '.FSBPIDCHW'
src, species, out = sys.argv[1:]
d = json.load(open(src)); W, H, D = d['size']
rgb = np.zeros((W, H, D, 3)); on = np.zeros((W, H, D), bool)
for x, y, z, *c in d['cells']:
    on[x, y, z] = True; rgb[x, y, z] = c[:3]

# axis: cubes axis-1 | axis are the middle pair. keep: the side that is mirrored. above: mirror only from this height up.
AXIS, KEEP, ABOVE = {'dog': (28, 'right', 0), 'frog': (25, 'left', 0), 'deer': (23, 'left', 25)}[species]
half = max(AXIS, W - AXIS); L = np.zeros((2 * half, H, D), bool); C = np.zeros((2 * half, H, D, 3)); off = half - AXIS
L[off:off + W] = on; C[off:off + W] = rgb
for i in range(half):
    a, b = half - 1 - i, half + i                     # left, right
    s, t = (b, a) if KEEP == 'right' else (a, b)
    L[t, ABOVE:] = L[s, ABOVE:]; C[t, ABOVE:] = C[s, ABOVE:]
W = 2 * half
X, Y, Z = np.meshgrid(np.arange(W) - half + .5, np.arange(H), np.arange(D), indexing='ij'); AX = abs(X)

if species == 'frog':                                  # the water lily is an accessory: headwear is added in code
    L &= ~((Y > 45) & (AX < 10))
solid = N.binary_closing(np.pad(L, 2), np.ones((3, 3, 3)))[2:-2, 2:-2, 2:-2] | L
solid = N.binary_fill_holes(solid)
l, n = N.label(solid); solid = l == 1 + np.argmax(N.sum(solid, l, range(1, n + 1)))
near = N.distance_transform_edt(~L, return_distances=False, return_indices=True); C = C[tuple(near)]
hsv = np.array([colorsys.rgb_to_hsv(*(c / 255)) for c in C.reshape(-1, 3)]).reshape(W, H, D, 3)
h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
zmax = np.where(solid, Z, -1).max(2)[..., None]; front = zmax - Z < 4
R = np.full((W, H, D), 'F')
def put(role, where): R[where] = role

if species == 'dog':
    put('S', (AX > 15.5) & (Y > 15) & (Y < 50))
    put('S', (v < .5) & (AX > 14.5) & (Y > 15) & (Y < 50))
    put('B', (Y > 24) & (Y < 36) & (AX < 10) & (Z > D - 8))
    put('B', front & (AX < 6.5) & (Y > 2) & (Y < 19))
    put('C', (Y > 19) & (Y < 25) & (AX < 10.5) & (s > .75) & ((h < 12) | (h > 348)))
elif species == 'frog':
    put('B', front & (AX < 8) & (Y > 2) & (Y < 24))
    put('B', (Y > 21) & (Y < 31) & (h < 60) & (Z > D * .55))
    put('W', front & (Y > 33) & (Y < 47) & (AX > 8) & ((s < .3) | (v < .3)))
    put('D', front & (Y > 26) & (Y < 29) & (AX < 13) & (Z > D - 9))
    put('S', (Y < 2) & (Z > D * .45))
elif species == 'deer':
    put('B', (Z > D * .55) & (Y > 24) & (Y < 41) & (s < .5) & (v > .5) & (AX < 12))
    put('B', (Z > D - 7) & (Y > 24) & (Y < 33))
    put('B', front & (s < .5) & (v > .5) & (Y > 8) & (Y < 25) & (AX < 8))
    put('I', front & (AX > 11.5) & (Y > 35) & (s < .5) & (v > .5))
    put('H', (Y > 46) & (AX < 13))
    put('D', Y < 2)
    put('B', (Z < 4) & (Y > 14) & (Y < 21) & (AX < 4))     # tail
R[~solid] = '.'
# Drop stray single cubes of a role.
for role in 'BSIWC':
    m = R == role; l, n = N.label(m, np.ones((3, 3, 3)))
    if n: R[np.isin(l, 1 + np.where(N.sum(m, l, range(1, n + 1)) < 5)[0])] = 'F'
# Faint painted light, front half only: 100 means unchanged.
shade = np.full((W, H, D), 100)
for role in 'FSBC':
    m = (R == role) & (Z > D * .6)
    # Much darker cubes are painted eyes and outlines, not light.
    if m.any():
        painted = N.binary_dilation(m & (v < .62 * np.median(v[m])) & front, iterations=1)
        m &= ~painted
        shade[m] = np.clip(100 * (v[m] / np.median(v[m])) ** .5, 86, 108)
code = np.vectorize(ROLES.index)(R).astype(np.uint8)
pack = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode()
json.dump({'size': [W, H, D], 'roles': pack(code), 'shade': pack(np.where(solid, shade, 0))}, open(out, 'w'))
print(species, (W, H, D), 'cubes', int(solid.sum()), {r: int((R == r).sum()) for r in ROLES[1:] if (R == r).any()})
