# Round 27 – creatures made entirely by AI, stacked as cubes

Decision (owner): do not mix code-drawn faces, colours and hats into AI bodies. Shape, face and colour all come
from the AI; code only stacks the cubes and lets the game light them.

## How a creature is made

1. `tools/voxel/draw_sheet.py` – FLUX 3 Image Klein draws **front and back of the same animal in one picture**
   (`sheets/`). Drawing the back on its own from the front picture failed: the model only erased the face.
2. `tools/voxel/split_sheet.py` – cuts the sheet into two transparent pictures.
3. `tools/voxel/trellis_pair.py` – TRELLIS v1 builds 3D from **both** pictures, so the back has real
   colours (tails, spots, stripes) instead of the black or blue guesses from one picture.
4. `tools/voxel/make_model.py` – points → cubes 64 high; turns the model to face front; removes leftover
   backdrop blue and single stray cubes; lifts shadows painted into the colours (the game adds its own light);
   keeps eye highlights pure white. Output: palette + compressed cube grid, 8–28 KB per creature.
5. `game/voxel/model_creature.gd` loads it; `creatures.tscn -- --models=cat,dog` shows them.

About 3 minutes of machine time per creature on the M5 Pro (50 s picture, 50–90 s 3D, 2 s cubes).

## Hand fixes

| Animal | Fix |
|---|---|
| owl | 3D from `multidiffusion` mode (stochastic left the back black); facing set by hand: `make_model.py … 64 2` |
| fox | facing guess wrong; built with turn 3 |
| penguin | stochastic seed 2 (seed 1 painted a face on the back of the head) |
| deer | redrawn as a four-legged fawn (`deer2` in animals.json; first drawing had arms) |

## Checks

- `models.png` (front row, back row), `dogs.png`: 12 species and 5 different dogs, front and back.
- `compare.png`: last round's code creatures against this round.
- Rebuilding cat and owl from the same 3D gives byte-identical files.
- Load + mesh in Godot: 31–84 ms, 17k–52k triangles (poodle highest).

## Known issues / next

- Sheep, fox and corgi were drawn standing on two legs; redraw if four legs are wanted.
- Dalmatian has a faint dark patch on the back of its head from the 3D model.
- Every creature of a species is the same model. Variety comes from drawing more designs (5 dogs here);
  ~3 min each, so hundreds can be prepared ahead. A slight colour shift per player could add more, but that
  is code touching AI colours – ask the owner first.
- No animation yet. The old code generator (`creature.gd`, `hybrid_creature.gd`) is still in the repo, unused
  by this round.
