# Round 19 — four more growth families

Same pipeline and family rules as round 18: one shared family prompt, one marker that survives every
stage, baby 38 px → child 48 px → adults 58 px. Two adult branches per family for now.

| Family | Species | Marker | Adults |
|---|---|---|---|
| 구름 gureum | lavender bunny | small cloud on the head | 무지개 (rainbow over the cloud, rainbow scarf), 비구름 (grey rain cloud, yellow raincoat, umbrella) |
| 호롱 horong | orange tabby kitten | round paper lantern on the tail tip | 달빛 마법사 (moon wizard hat, star wand), 낚시꾼 (straw hat, rod and fish) |
| 눈송이 nunsong | penguin | snowflake hairpin | 스케이터 (red scarf, skates), 아이스크림 가게 (striped apron, cone) |
| 도토리 dotori | grey dwarf hamster | acorn-cap hat | 탐험가 (backpack, map), 빵집 (apron, bread) |

## Existing-IP check (rubric R9) — prompts changed before picking
- bunny: white fur + long drooping ears + clouds read as Sanrio's Cinnamoroll → lavender fur, short upright ears
- kitten: a flame on the tail tip read as Charmander → a paper lantern hanging from the tail tip
- hamster: orange and white fur read as Hamtaro → grey and white dwarf hamster

## Pipeline
1. `gen/roster.py OUT gureum,horong,nunsong,dotori 4` → chosen seeds in `generated/`
2. `gen/cutout.py` (isnet-anime segmentation via rembg, MIT / Apache-2.0) → RGBA; `gen/clean.py` uses the
   mask when the input has alpha → `base/`
3. `round19.py` → `final/`
   - outline: only true near-black becomes the warm outline (round 18's rule also caught the penguins'
     navy bodies), and stray-dot removal only touches the silhouette edge (it had punched holes in pupils)
   - 구름: the snapped cloud read as a chef hat → replaced by hand-drawn 3-bump cloud stamps
     (16×9 / 11×6; grey with rain drops for 비구름); rainbow scarf repainted in horizontal bands

Sheets: `families_light.png`, `families_dark.png`.

## Open
- 비구름: one stray dot above the cloud; 스케이터: scarf ends break into loose pixels
- Expressions and idle animation for all families
- More adult branches per family (8 for 모스; 2 each here)
