---
name: pixel-character
description: Design and iteratively improve pixel-art (도트) game characters by drawing them in code, rendering preview sheets, looking at the images, and fixing what is wrong. Use when asked to make, refine, or extend a pixel character, sprite, expression set, idle animation, or growth/evolution form for this project.
---

# Pixel character loop

Draw sprites as code with `tools/pixel/pix.py` (Pillow), render comparison sheets, **look at every sheet with the Read tool**, critique against the rubric, fix, and repeat. Never report a sprite as done without having looked at its latest render.

## Setup

```bash
python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install -q -r tools/pixel/requirements.txt
cd tools/pixel && <scratchpad>/venv/bin/python roundN.py <scratchpad>/rN   # render to scratchpad first
```

Render to the scratchpad while iterating; copy the final PNGs to `art/concepts/roundN/` only when the round is done.

## Spec (from docs/research/character-references.md §4)

- Canvas 32×32 for every growth stage; a baby uses ~16–20 px, adults fill the canvas.
- 6–12 colours per character. Build them with `ramp(base)`: hue-shifted hi / base / sh / deep / line.
- Outline: `s.outline(r['line'], lit_c=r['deep'])` — dark tinted line, lighter on the lit (top-left) side. Never pure black.
- Light from the top-left: `body_shade(s, r, cx, cy, rx, ry)`. Make rx/ry slightly larger than the silhouette, or half the body turns to shadow.
- Faces: `face(s, expr, lx, rx, ey, mx, my, r['sh'])` for normal, happy, sleepy, sad, surprised. Eyes are 2 px wide, low on the body (baby schema).
- Idle: 2–4 frames moving 1 px (`breathe()` in round3.py); 100–150 ms per frame.

## Current direction (rounds 17–18) — open-model base + hand cleanup

Hand-placed characters (rounds 15–16) stayed boxy; the user approved round 17's result. Use this pipeline:
1. `tools/pixel/gen/roster.py` (or `generate.py`): FLUX.2-klein-4B (Apache-2.0) locally, fp16 on MPS (bf16 renders black). One shared family prompt + one line per form, 4 seeds each, ~5 s per image. Model cache lives in the scratchpad (`HF_HOME`), never in the repo. Do not use `limbicnation/pixel-art-lora` (its modulation layers turn images black).
2. `tools/pixel/gen/clean.py IN OUT 64 24 FILL`: background removal, real grid, one outline. FILL sets the growth size (baby 38, child 48, adult 58).
3. A round script finishes by hand: one warm outline (`#2b1b14`), consolidated palette, redraw parts the generator smeared (flowers, noses, small props), remove stray speckles. Look at every result zoomed before committing.
Commit the chosen generated image and the snapped base next to the finished sprite so each step reproduces.

## Earlier direction (round 14) — economy over rendering

The user judged rounds 7–13 (64 px, 5–6 tone shading, big glossy eyes) as clearly below classic pixel games (old Digimon). A master study of pro sprites (`tools/pixel/study.py` recovers the native grid of an upscaled image) showed why:
- pro characters are **16–28 px with 2–5 colours** and one dark outline colour;
- eyes are 1–2 px or **negative space** (holes showing the background); expressions are carved with a few outline pixels;
- appeal comes from **silhouette, pose/gesture and one tiny prop**, not from shading.
So: draw small sprites **pixel by pixel as character grids** (`round14.py` `BASE` + `edit()` for poses), one palette of ~4 colours + blush, and spend effort on silhouette and pose. Do the study-copy step (recover grid → copy by hand → overlay check) before designing in a new style. Study copies stay in `refs/` (gitignored).
Pitfalls seen: a 2 px diagonal tail reads as a stick (thicken the stock, make a clear V fluke); negative-space eyes on a round head read as a skull; a pink bar mouth reads as lipstick.

## Hi-res mode (64×64, `tools/pixel/hires.py`) — superseded, kept for reference

32×32 reads as a generic slime. Final characters use 64×64 (body ~44 px), matching Gen-5 / PMD sprite density:
`gumdrop()` analytic silhouette → `shade_body()` 5-tone form shading (light centre offset top-left, core shadow on the shadow edge, bounce light lower-right, specular crescent + glint) → `outline()` (dark on the shadow side, softer on the lit side) → 6×8 glossy eyes, mouths with inner colour, hatched blush, `ground_shadow()`.
Before judging a hi-res change, render `before_after` at the same on-screen size.

### Multi-part characters and growth resolution (`tools/pixel/hd.py`, see `round8.py`)

- The user's direction: babies are 32×32 (3 tones, 1 px shine, 2×3 eyes), adults are 64×64 (5 tones, full shading). Resolution growing with age is part of the reward. Show both with `lineup()` (baby ×6, adult ×4: chunky vs fine pixels).
- Build a character from parts (`ellipse`, `rows`, `union`), `shade()` each part separately so each has its own volume, then one `outline()` over the union with `inner=[(partA, partB, colour)]` seams where parts overlap.
- Generic blobs read as "a slime". Concepts need small limbs and one unique part (wool cloud, shell garden, hanging lantern, tail).
- Keep glowing or bright accents away from the face centre: a yellow glow under the eyes reads as a beak.

### Growth = style maturing (round 10, from a Pinterest study of 113 pins)

- Baby 32px = **sticker style**: near-black ink outline all round (`ink()`), 2 flat tones + 1–3 px highlight (`sticker_fill()`), saturated colours, 2×2 dot eyes with a white corner, strong 1 px blush, one prop.
- Adult 64px = **painterly hi-bit**: no black line (`soft_outline()` uses the part's deepest tone, lighter on the lit side), 6 tones with dithered seams and a rim light (`soft_fill()`), sparkles/bubbles/glow spill around the body.
- Our palettes were too pastel; push saturation. Pros give characters a prop or an action (holding flowers, scarf, hat).
- Pinterest: plain curl/APIs are blocked; headless Chrome works: `Google Chrome --headless=new --user-data-dir=<scratch profile> --virtual-time-budget=15000 --dump-dom "https://www.pinterest.com/search/pins/?q=..."`, then grep `i.pinimg.com/<size>x/` URLs and swap the size for `736x`. Keep images in scratchpad/`refs/`, never commit them.

### Reference study (do this before a new design push)

Download references into an isolated scratchpad folder and look at them as images (never commit them):
PokeAPI Gen-5 sprites `raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/versions/generation-v/black-white/<id>.png`,
PMD emotion portraits `raw.githubusercontent.com/PMDCollab/SpriteCollab/master/portrait/<0039>/<Emotion>.png`.
Lessons taken: big mouths (8–14 px) carry emotion; closed eyes are 2 px arcs; interior lines use the body's dark tone, not black; tiny limbs give blobs appeal.

## Building a silhouette

1. **Hand-author the outline as per-row widths** (`from_widths({y: w})`) or `#` rows (`from_rows`). Ellipse unions give ragged curve steps; per-row widths let you pick even steps (2-1-1-1-0-1…) and are the single biggest quality jump found so far.
2. Fill with `ramp['base']`, shade, then add parts (ears, sprout, tail) as their own layer when they must read separately, `merge(under, over)`.
3. Outline last, then face, then accessories that sit on top of the outline.

## Acting with the rig (expressions and animation)

Use `tools/pixel/rig.py` for anything beyond a static face (see `round4.py` for 19 emotions).

```python
from rig import Body, render, gif
body = Body([6, 10, 12, ...widths top→bottom...], base_bottom=28, curl=True)
frame = render(body, ramp('#c9b4ea'), dict(eyes='happy', mouth='grin', blush=2,
                                           sx=1.12, sy=0.86, lean=0, hop=0,
                                           look=(0, 0), tint=None, fx=[('sparkle', 0)]))
```

- Canvas is 44×44 with the 32×32 body box at (6, 10), so effects (!, ?, zZz, notes) fit. Anchor side effects to `shoulder()`, never to the narrow top row.
- Eyes 3×4 from `EYES`; shine is added from `SHINE_AT` at the same top-left corner on both eyes (never mirrored).
- One key signal + one support per emotion; don't change eyes, mouth, body, and effects all at once.
- Acting rules that worked: shock = white eye + 1 px pupil, no shine · sad = lid sagging outward, shine moved low · angry = lid slanting to the nose, warm tint (+hue toward red), throbbing vein · sulky = half lid glancing aside, puffed sides, blush · hop = squash → stretch launch → hold at peak → stretch fall → squash land → overshoot → settle (100/80/160/80/100 ms) · idle = ±1 px breath at 250 ms plus a 100 ms blink.
- Tints: use the blend presets `ANGER`, `FEAR`, `GLOOM` (mix toward a colour). Hue-rotation tints go wrong per body colour (purple → blue, cream → green).
- Bodies: `Body(widths=[...])` or `Body(mask=['..##..', ...])` for free shapes (clouds); both resample cleanly for squash/stretch/lean.
- In-between acting: `deform_eye` shortens eyes on hard squash (sy ≤ 0.9) and lengthens them on stretch (sy ≥ 1.1) automatically.
- Secondary motion: draw top parts with a `topper(s, rows, top, r, tip)`; set `tip` per frame so the part lags: squash/launch `(0, 1)`, peak/fall `(0, -1)`, overshoot `(0, 1)`, sway left → `(1, 0)`.
- Effects pop: set `pop=1` on the frame an effect first appears (1 px overshoot), then drop it.
- When the rig changes, freeze the previous rig as `rig_rN.py` and point that round's script at it, so old renders still reproduce.
- Partial-body acting: `dent=(side, height_frac, depth)` for a poke (touch reaction: dent → pushed away → rebound → giggle, with `fx=[('poke', side)]`); `melt=1..2` spreads the bottom rows (sad 1, gloomy 2, combine with lower `sy`).
- Blink with in-betweens: open → `half` 50 ms → `blink` 70 ms → `half` 50 ms → open; add an occasional double blink.
- Accessories drawn through `render(..., extras=fn)` get `(s, rows, top, bottom, pose)`; keep them low on the belly so they never meet the blush (blush sits on the eyes' bottom row).
- Growth stages: keep the eye size fixed and shrink the body, so the baby's eyes are relatively bigger. Adult branches must differ in silhouette (check `silhouette()`), not only colour.

## Review loop (each pass)

1. Render: `sheet(frames, busy=True)` (light, dark, green, checker backgrounds), the silhouette sheet, and the 3× small sheet.
2. Read the images. Check each rubric item and write the failures down before changing code.
3. Fix the worst failure first; re-render; look again. Stop a round when the remaining issues are design questions (not craft bugs) and record them.

### Rubric

| # | Check | How |
|---|---|---|
| R1 | Silhouette is distinct and recognisable filled black | silhouette sheet; must differ from the other candidates |
| R2 | Reads as a **creature**, not an object or vegetable | ask "what is this?" at 3×; if the answer is a food or object, change shape or colour |
| R3 | Every expression reads at 3× without context | expression sheet; sad must not read angry (brows: inner ends **up**) |
| R4 | Clean lines: no ragged curve steps, `qa()['orphans']` explained | zoom sheet |
| R5 | Works on light, dark and busy backgrounds | busy sheet; outline must hold |
| R6 | One flaw / personality hook visible in the default pose | e.g. sleepy lids, worried brows, rain when crying |
| R7 | One signature feature that survives every growth stage | sprout, star, scarf, folded ear |
| R8 | Colour count ≤ 12 per character | `qa()['colors']` |
| R9 | Not a recognisable existing IP (Kirby, Chiikawa, Pusheen, Mametchi…) | compare in words; change shape/colour if close |

## Pitfalls already hit

- Ellipse-built bodies → uneven stair steps; switch to per-row widths.
- Shading ellipse equal to the body size → a hard diagonal stripe or a half-dark body.
- Brows placed outside the eyes read angry; put them directly above, inner end higher.
- Ears drawn inside the body outline vanish from the silhouette; give them their own layer and a gap.
- Cream body + leaf on top reads as a turnip; a pointed top reads as an onion or pear.
- `Sprite.set(x, y, None)` is a no-op, not an erase; use `s.px.pop((x, y), None)`.
- Effects drawn on a 32×32 canvas get clipped at the top; use the rig's larger canvas.
- White square eyes read as glasses or a robot; round the white (diamond 3×4) instead.
- Two shines on wide eyes read as sparkly delight, not surprise.
- Heart eyes at 3×3 can read as 'w'; check them at 3×.

## Finishing a round

1. Copy renders to `art/concepts/roundN/`, add `NOTES.md` (what changed, self-review table, next tasks).
2. Re-run the round scripts and confirm committed PNGs reproduce pixel-for-pixel.
3. Commit, push to the `mobile` remote, open a PR on SunilJeong95/Mobile, merge it.
