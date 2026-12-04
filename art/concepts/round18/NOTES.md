# Round 18 — the 모스 growth family (baby → child → 8 adult branches)

Plan from `docs/research/virtual-pet-references.md` §5-2 (three stages, adult form decided by how the pet
is treated, 8 forms at launch) and the growth-family rules in `docs/research/character-references.md` §4
(same eyes and one marker in every form, fur family kept, branches differ by accent and silhouette,
size grows with each stage).

| Form | Stage / branch condition (draft) | Silhouette / accent |
|---|---|---|
| 아기 baby | stage 1 | 38 px, tiny moss cap with one sprout |
| 어린이 child | stage 2 | 48 px, moss cap, holds a flower |
| 꽃정원 bloom | lots of petting / affection | cap in full bloom |
| 버섯잠꾸러기 mushroom | naps, slow days | red spotted mushroom cap, sleepy |
| 숲지기 forest | long absences (independent) | small tree growing from the head |
| 잎사귀 모험가 adventurer | play and walks | leaf cape, stick sword |
| 책벌레 bookworm | reading | moss beret, round glasses, book |
| 꼬마 요리사 chef | cooking | chef hat with moss, apron, ladle |
| 반딧불 밤산책 firefly | night walks | night-blue moss cap with fireflies, lantern |
| 열매 먹보 berry | many snacks | berry bush on the cap, holds berries |

## Pipeline
1. `tools/pixel/gen/roster.py`: one family prompt + one line per form, 4 seeds each (FLUX.2-klein-4B, local).
   Chosen seeds are in `generated/`.
2. `tools/pixel/gen/clean.py IN OUT 64 24 FILL` with FILL 38 / 48 / 58 → `base/`.
3. `tools/pixel/round18.py`: one warm outline colour, background leftovers removed; firefly: ground shadow
   removed, fireflies lit inside the cap, lantern glows, five fireflies around → `final/`.

Sheets: `family_light.png`, `family_dark.png` (4×), `family_1x.png` (actual size).

## Open
- The adult forms still use the generator's faces; expressions and idle animation are next.
- 숲지기 shows moss only around the tree; check that the cap marker still reads.
- Branch conditions are drafts for the care-loop design.
