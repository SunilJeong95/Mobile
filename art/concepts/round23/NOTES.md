# Round 23 — one seed, one creature

`species.png`: 12 species, two of each. `bears.png`: 24 bears.

- `game/voxel/creature.gd` builds a creature from a seed: species, coat (14), pattern (8), eyes (6), headwear (12),
  held item (8), plus random proportions, ear size and a noise field that draws the pattern.
- 300 seeds gave 300 different models; the same seed always repeats. At most 19,528 triangles.
- Run: `godot --path game --resolution 1800x1400 creatures.tscn -- --out=FILE.png [--seed=1] [--species=bear]`

Open: sleepy eyes look grumpy, headwear can cover the pattern, the creatures are one still mesh without animation.
