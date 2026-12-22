# Round 29 – wearable items on an AI-drawn pet, and a pet cut into moving parts

Owner's idea (2026-12-18): collect coloured blocks → get a wearable item for the pet (like Roblox accessories); blocks
can also be bought; a pet can be re-rolled for money. The question here was how to put an item on an AI-drawn pet so
it looks natural and does not cost a new picture per frame.

## What was tried

| Try | Result | Files |
|---|---|---|
| Separately drawn hat laid over the pet, placed by anchors | Owner: "붙인 티가 나는데" – different light and outline from the pet | `hat_overlay_test.png`, `dog_hat_demo.mp4` |
| AI draws the whole pet wearing the hat, the hat is cut out and moved onto the frames (`tools/voxel/wear_frames.py`) | Fronts natural; backs failed for cat and hamster (no eyes to line up by) | `hat_inpaint_test.png`, `dog_hat_inpaint_demo.mp4`, `hat_species_compare.png` (left) |
| Hat picture turned into the pet's cubes (block-ify) and fitted on the head | Fits all three from 2 hat pictures, but flat, straight bottom edge | `hat_blockify_test.png`, `hat_species_compare.png` (right) |
| **Owner's idea: redraw only the head** (`tools/voxel/head_patch.py`) | The model edits the very crop it got, so the hat comes back in place. Fixes along the way: re-cut the hat onto the pet's cube grid (the hat's cubes were smaller and blurred – "깨져"), trace the hat from the red down through the cuff (a cream cuff over beige fur is not a "difference"), undo the model's zoom (it drew the side head 1.2× bigger, so the hat floated behind the head) | `hat_headpatch*.png` |
| **Pet cut into parts** (`tools/voxel/rig_parts.py`, `game/rig/`) | Side view from a front+side sheet conditioned on the front picture; head / body / tail / 2 legs, far legs = darker copies behind the body; walk, jump, turn; the hat is a second head picture so it follows everything. Owner: "이정도면.. 괜찮은데?" | `dog_rig_demo.mp4`, `dog_rig_frames.png`, `dog_rig_parts.png` |

## Decision

- Back views are dropped; views are front and side (left = flipped side).
- Pets move as cut-out parts; walking, jumping and head bobbing come from code, not pictures.
- Items: redraw the head only, match its size to the original head, snap it to the pet's cubes, swap the head piece.
  Cost: 2 pictures per item per look (front, side), made automatically.
- Plan updated: [game-plan.md §13, §7](../../../docs/design/game-plan.md).

**Correction (round 30):** the front head in `dog_rig_demo.mp4` is cut at the forehead by mistake, so blink and happy do not show.

## Not done yet

- Legs swing as one stiff piece (two joints per leg would help); front ↔ side switch has no in-between turn.
- Cat and hamster side views; items other than hats; baby → adult heads.
- `game/pet2d/` still has the round 28 block-collect flow and the `wear_frames.py` hat frames (`*_beanie/`); the new
  rig is not wired to the block pouch yet.

## Run

```
godot --path game rig/rig_pet.tscn -- --demo       # 22 s: blink, walk, jump, turn, hat on, walk, jump
python tools/voxel/rig_parts.py side  OUT SIDE.png [SIDE_WITH_HAT.png]
python tools/voxel/rig_parts.py front OUT front=F.png blink=B.png ... hat:front=HF.png ...
python tools/voxel/head_patch.py game/pet2d/dog OUT dog      # needs the image model (FLUX 3 Image Klein)
```

`src/` keeps the AI pictures these came from (front+side sheet, head redraws). Copies and the working folders are in
`~/.cache/pixel-models/trellis2/pair/rig/`.
