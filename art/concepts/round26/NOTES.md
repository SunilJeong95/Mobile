# Round 26 — bodies from an image-to-3D model, looks from the seed

`compare.png`: code only, mixed front, mixed back. Also `front.png`, `back.png`. Three species so far: dog, frog, deer.

1. FLUX 3 Image Klein drew a voxel-style animal; TRELLIS v1 (MIT) turned it into 3D; it was cut into cubes 57 high.
2. `tools/voxel/make_base.py` drops the painted colours, because the back came out black or tinted, and gives every cube
   a role: fur, second colour, belly, ear, collar, horn. Head halves are mirrored. Result: `game/voxel/bases/*.json`, 5-13 KB.
3. `HybridCreature` colours the roles from the seed and adds pattern, drawn face, headwear and held item.

Checks: 60 seeds per species gave 60 different models, seeds repeat, at most 25,308 triangles, 83-152 ms each (M5 Pro).

Run: `godot --path game --resolution 1800x1400 creatures.tscn -- --out=FILE.png --grid=4x3 --species=dog,frog,deer --hybrid [--back]`

License: FLUX Kommunity License covers the drawings (commercial output allowed under US$5M yearly revenue; disclose AI use
where the law requires it).

Open: body proportions no longer vary within a species; the other nine species need labelling; no animation yet.
