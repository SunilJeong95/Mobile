# Round 20 — 3D-look style test (4 characters × 3 styles)

`compare_3d.png`: original pixel art, then voxel, vinyl figure and volume-shaded pixel art.

- Tool: `tools/pixel/gen/styles3d.py`, FLUX 3 Image Klein, run locally (bf16 on MPS, 768 px, 16 steps,
  seed 0, about 30 s per image). The generated art of rounds 18-19 is the reference image.
- License: FLUX Kommunity License. Commercial use of outputs is allowed for a user under US$5M gross annual
  revenue (affiliates included); review outputs before release and disclose AI use where the law requires it.

| Style | Result |
|---|---|
| voxel | design kept, true cubes, slight three-quarter view; small props (snowball, cloud) get rough |
| toy | cleanest volume and light; every marker survives; reads as a product figure |
| hibit | almost the same as the original: the reference image dominates, little volume added |

Open: the lantern string of 호롱 starts at the ear, not at the tail tip (already so in the round 19 image).
These are single images, not 3D models: they cannot be rotated.
