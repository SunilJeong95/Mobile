# Round 30 – the cut-out dog moves more naturally, without any new pictures

Owner's question: "좀 더 자연스럽게 하려면 프레임을 늘리는 수 밖에 없겠지?" Not for walking and jumping: the stiffness came
from how the parts moved, not from too few pictures. Owner on the result: "이정도 퀄리티 좋은듯".

`dog_motion_demo.mp4` (last 7 s: a jump and a turn at quarter speed), `dog_motion_frames.png`.

| What | How |
|---|---|
| Legs in two pieces | Cut at the knee. The foot leads: it is planted on the floor or swings forward, and the leg is bent to reach it, so a planted foot does not slide |
| Ears off the head | Found by colour, in whole cubes; the fur behind is filled in from its surroundings. They trail the speed and float up when falling. A worn hat is also a layer of its own, so ears swing underneath it |
| Tail in two pieces | The tip follows the base late |
| Late followers | Springs: the trunk dips before and after a jump, the head trails the trunk |
| Turning | One small hop, side → front → side. The side body narrows as it comes round; the head keeps its size and place when the views swap |

## Tried and dropped: a half-turned picture

A 3/4 view was drawn by the image model (`src/dog_front_q34_sheet.png`, hat tries in `dog_q34_hat_tries.png`) and shown for
0.1 s while turning. Owner: "돌아설때 겁나 어색함", "머리통이 너무 커짐". It sits while the side view stands, and its head is 40%
wider. Dropping it also keeps an item at 2 pictures per look instead of 3.

## Fixed: round 29 cut the front head at the forehead

`rig_parts.py` took the brown ears for the red collar, so in round 29's demo only the forehead moved in the front view
and blink / happy / sleep did not show. The collar test now tells red from brown.

`head_patch.py`: the redrawn head is now matched to the original on everything outside the item, not only the rows below it.

## Known limits

- Front view sits, side view stands: the legs change shape when the views swap. A standing front picture would fix it.
- Front and side hats were drawn separately and differ a little.
- Only the dog has a side view. Ear finding is for hanging brown ears on lighter fur; cat and hamster need their own check.

## Run

```
godot --path game rig/rig_pet.tscn -- --demo
python tools/voxel/rig_parts.py side  OUT SIDE.png [SIDE_WITH_HAT.png]
python tools/voxel/rig_parts.py front OUT front=F.png blink=B.png ... hat:front=HF.png ...
```

Sources: `~/.cache/pixel-models/trellis2/pair/rig/side/` (side.png, side_hat.png), `game/pet2d/dog`, `game/pet2d/dog_beanie`.
