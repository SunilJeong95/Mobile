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

## Building a silhouette

1. **Hand-author the outline as per-row widths** (`from_widths({y: w})`) or `#` rows (`from_rows`). Ellipse unions give ragged curve steps; per-row widths let you pick even steps (2-1-1-1-0-1…) and are the single biggest quality jump found so far.
2. Fill with `ramp['base']`, shade, then add parts (ears, sprout, tail) as their own layer when they must read separately, `merge(under, over)`.
3. Outline last, then face, then accessories that sit on top of the outline.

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

## Finishing a round

1. Copy renders to `art/concepts/roundN/`, add `NOTES.md` (what changed, self-review table, next tasks).
2. Re-run the round scripts and confirm committed PNGs reproduce pixel-for-pixel.
3. Commit, push to the `mobile` remote, open a PR on SunilJeong95/Mobile, merge it.
