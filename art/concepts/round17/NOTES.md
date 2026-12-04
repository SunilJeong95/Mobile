# Round 17 — 모스 from an open-model base + hand cleanup

Hand-placed rounds 15–16 stayed boxy and stiff. This round uses an open image model for the base
form and shading, then cleans it up by hand with the master-study rules.

## Pipeline
1. `tools/pixel/gen/generate.py`: FLUX.2-klein-4B (Apache-2.0), run locally on the Mac (fp16; bf16 gives
   black images on MPS). 8 seeds from `prompt.txt`, ~5 s each. `base_generated.png` is seed 5.
   The pixel-art LoRA `limbicnation/pixel-art-lora` was tested and dropped: its modulation layers turn
   every image black in diffusers, and without them it adds nothing over the base model.
2. `tools/pixel/gen/clean.py`: remove the background, sample a real 64×64 grid, 24 colours, one outline
   → `base_snapped.png`.
3. `tools/pixel/round17.py`: hand cleanup → `mos64_r17.png`
   - 23 generated colours → 18: every near-black is one warm outline `#2b1b14`, fur 5 tones, moss 3
   - flower redrawn: 5 petals with notches, light/shadow sides, yellow centre, stem and leaf into the paw
   - nose and `w` mouth redrawn; muzzle cleaned
   - green speckles on the legs and face, and a pale "paper" wedge on the paw, turned into fur

`before_after.png`: round 16 (hand-placed) left, round 17 right.

## Self-review
| Check | Result |
|---|---|
| Silhouette | sitting cub, cap with sprout, raised paw, flower: distinct |
| Appeal | baby proportions (head ≈ body), big eyes with glints, blush — much stronger than round 16 |
| Clean lines | one outline colour all round; a few seam dots remain on the left leg |
| Backgrounds | holds on light, dark and blue |
| Colours | 18 |

Open: sprout stem is a little broken; flower still slightly blobby at 1×; expressions and animation
frames are next (generate poses with the same prompt and seed, then clean the same way).
