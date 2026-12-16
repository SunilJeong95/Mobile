# Round 21 — 모스 baby as a real voxel model

`views.png`: front, three-quarter, side, back, hop. `mos_baby.mp4`: idle, blink, hop, full turn.

- Godot 4.7 project in `game/`. The model is built in code from cubes (`voxel/mos_baby.gd`,
  `voxel/voxel_grid.gd`); no 3D file and no generated image is used.
- Parts on pivots: head, sprout, body, two arms, two legs. Three faces: open, closed, happy.
- About 21,400 triangles for the visible pet. Not yet measured on a phone.
- Run: `godot --path game` (drag = turn, tap = hop).
  Stills: `godot --path game --resolution 720x1280 -- --shots=DIR`.

Open: hop arms are stiff; only the baby form exists; no room, care or save yet.
