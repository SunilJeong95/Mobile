# Round 24 — every species gets its own skeleton

In round 23 all 12 species shared one head, body, pose and face, so they read as one doll with different ears.

- `Creature.FORMS` now gives each species its own pose, head shape, eye placement and natural colours: sitting bear and
  dog, upright rabbit, cat and dragon, egg-shaped penguin and owl, ball-shaped hamster, squat frog, woolly sheep,
  four-legged fox and long-legged deer. Muzzles, mouths, tails and limbs differ too.
- 60% of creatures use a natural coat of their species, the rest any coat.
- Test: the species must be recognisable from `silhouettes.png` alone (`--shadow`).
- Fixed: neighbouring seeds gave related looks. 300 seeds still give 300 different models, at most 18,924 triangles.

Open: hats sit awkwardly on the sheep, the flower stem reaches below the frog, no animation yet.
