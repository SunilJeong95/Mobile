# Round 28 – blocks vs pictures, a moving 2D pet, block items (kept, on hold)

## What was tried

| Try | Result | Files |
|---|---|---|
| Finer cubes 96 / 128 high, smooth light, lighter seams | Edges step less, but surfaces get noisy, eyes blur, shapes stay boxy (the AI drew boxy heads). Small gain, 3–6x bigger files | `cubes_64_96_128_front.png`, `_back.png`; `game/voxel/models/*_96`, `*_128`; `creatures.tscn -- --same-height --round=3 --edge=0` |
| Cubes from straight front/back pictures (`tools/voxel/image_model.py`) | Colours exactly as drawn, shape puffed round from the outline; snout and tail cannot stick out | `image_vs_3d.png`, `*_img`, `*_mix`, `*_3d` models |
| One cube per cube drawn in the picture (`image_model.py … drawn`) | Front looks like the picture; depth is still guessed | `drawn_blocks.png`, `*_drawn` models |
| The picture itself as a 2D pet (`game/pet2d/`) | Owner: the picture is the cutest and most natural. Breathing, blink, hop, tilt, turn to the back, sleep; faces are AI redraws pasted only over the face (`tools/voxel/face_frames.py`) | `dog_2d_demo.mp4`, `smiles.png` |
| Collect coloured blocks → a hat stacks onto the pet | Owner: "너무 별로, 할맛이 뚝 떨어져". Code-stacked hat looks worse than the AI art, "0 / 159" feels like a chore, no reason why blocks appear | `game/pet2d/items/beanie.txt`, `block_item.gd`, `pouch.gd` |
| AI draws the pet wearing items | Same style as the pet, reads as a reward | `items_ai_vs_code.png` |

Known bug: `make_model.py`'s shadow lift turned the straight-view hamster green (`hamster_3d`); not fixed because that path was dropped.

## Decision

Kept on hold. The owner asked me to write a game plan instead: [docs/design/game-plan.md](../../../docs/design/game-plan.md).
It goes with AI pictures as 2D art, expressions as pictures, and leaves block items for later.

## Run

```
godot --path game pet2d/pet2d.tscn                 # click = tap, drag sideways = turn
godot --path game pet2d/pet2d.tscn -- --demo        # fixed 17 s sequence, then quits
```

AI outputs (pictures, 3D points, meshes) stay in `~/.cache/pixel-models/trellis2/{zoo,pair,pair/ortho,pair/anim}`; the owner wants them kept.
