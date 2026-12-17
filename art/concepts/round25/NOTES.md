# Round 25 — finish: faces, shade and grounding

`before_after.png`: round 24 against this round. Also `species.png`, `closeup.png`.

Compared side by side with the FLUX samples of round 20, then fixed the differences:

- Eyes, mouths and cheeks are drawn as small pixel drawings (`EYE_ART`, `MOUTHS`) and stamped on the model.
  Before, they were painted as ovals on a curved face and broke into steps.
- The front of the head is flatter, so a face reads clearly.
- Wide baked shade under chins, between limbs and in wool; stronger sun; soft shadow on the ground.
- Paws and haunches for four-legged species, larger cat ears, forehead bars for tabby patterns, a tuft on bare heads.
- Hats never cover the eyes. Sheep wear only things that sit on top of the wool.

Checks: 300 seeds gave 300 different models, seeds repeat, at most 18,912 triangles, about 230 ms per creature on an
M5 Pro (was about 100 ms). A phone will be slower, so build once and save the mesh.

Open: no animation yet; the flower stem still reaches below the frog; the sheet in the app is not phone tested.
