---
name: pixel-art
description: Make real pixel art (sprites, characters, items, icons, tiles, turnarounds, animated sprite sheets and GIFs) as PNG files by writing a palette + character-grid text spec and rendering it with a bundled Python/Pillow script, then looking at the result and fixing it. Use whenever the user asks for pixel art, a sprite, a retro / 8-bit / 16-bit graphic, a game asset at small resolution, a sprite sheet, a walk/run/jump animation, or wants their own drawing or sketch turned into pixel art — even if they just say "draw me a little knight" or "make an icon for my game".
---

# Pixel art

## The method (why it works)

Claude can't paint, but it can place every pixel exactly. So pixel art is made as **text**:
a small palette (one character per colour) plus a grid where each character is one pixel.
`scripts/pixelart.py` turns that into real PNGs, a sprite sheet and a GIF, and a scaled-up
preview that Claude **looks at with the Read tool** and then corrects. Draw → render → look → fix
is the whole loop; never hand over a sprite you haven't looked at.

Don't generate pixel art with SVG, HTML canvas, or downscaled "AI images": they blur, anti-alias,
or produce mixed-size pixels. Text grid → PNG keeps every pixel crisp and editable.

## Workflow

1. **Pin down the brief** (pick sensible defaults rather than asking): subject, size, view
   (side / front / top-down / 3/4), animated or not, where it will be used.
   Default sizes: icon/item 16×16, character 16×16 or 32×32, portrait 32×32–48×48, tile 16×16.
   If the user wants detail, or it's a game character that will animate, go bigger
   (50×56–50×64 worked well): there's room for a face, shading and legs that can actually walk.
2. **Choose a palette first** — 4–16 colours. Each material gets 3 shades (shadow, base,
   highlight) plus one shared dark outline colour. A ready-made palette is in
   `references/palettes.md`; use it unless the user has their own.
3. **Write the spec** in the user's project (e.g. `art/knight.txt`). Format:
   ```
   palette:
     . = transparent
     K = #1a1c2c
     G = #38b764
   frame: idle_0
     ..KK..
     .KGGK.
   frame: idle_1
     ...
   ```
   Every frame must be the same size. Keep rows aligned; use `.` for empty pixels.
   **Above ~32×32, don't type grids by hand — write a small `build.py`** that paints shapes onto a
   grid (Pillow `ImageDraw.polygon`/`line` on a 1-bit image, then copy the filled cells into the
   grid; pattern functions like `lambda x,y: 'M' if (x+y)%3==0 else 'L'` for hatching) and writes
   the `.txt` spec. The spec stays the editable source; `build.py` regenerates it. Keep both.
4. **Render**:
   ```
   python ~/.claude/skills/pixel-art/scripts/pixelart.py art/knight.txt --scale 10
   ```
   Options: `--mirror` (write only the left half of a symmetric sprite; end a row with `|`
   for odd widths so the centre column isn't doubled), `--outline K` (auto 1px outline in
   colour K around everything opaque), `--fps 8` for the GIF, `-o DIR` for output.
   Outputs: `NAME.png` (1× real asset), `NAME_xN.png` (scaled), `NAME_sheet.png` (frames in a
   row), `NAME.gif` (animation), `NAME_preview.png` (scaled, checkerboard + pixel grid).
   **If `pixelart.py` isn't there**, use the bundled fallback
   `python scripts/render_spec.py SPEC.txt [scale] [fps]` (same spec format and outputs, no
   `--mirror`/`--outline` — do the outline in `build.py`, see below).
5. **Look, properly.** Read `NAME_preview.png`, critique it against the rules below, edit, re-render.
   Usually 2–3 passes. Silhouette first, then shading, then details. The Read tool shrinks wide
   images, so for anything detailed **crop the area in question and scale it up** (Pillow crop +
   NEAREST resize) before judging it, and print the grid rows as text to see exactly which pixel
   is what. When the user points at a problem (a circled area in a screenshot), zoom on *that exact
   area* in *every* frame, and don't say it's fixed until you've seen it fixed.
6. **Deliver**: send the `_xN.png` / `.gif` to the user (SendUserFile) and say the 1× `.png` /
   `_sheet.png` is the actual game asset. Keep the `.txt` spec and `build.py`. **When re-sending a
   revised GIF, give it a new filename** (e.g. `_v2.gif`): a re-sent file with the same name can show
   the user the old cached version, and they'll (fairly) think nothing changed.

## Turning the user's own drawing into pixel art

- If there are several photos of the same drawing, pick the sharpest, then crop and enlarge the
  drawing itself to read the details.
- **Faithfulness beats simplification.** List the drawing's defining features (panel layout,
  which side the eye/mouth/horn is on, shapes that are cut off, which areas are shaded) and keep
  every one. Simplifying a defining feature makes it "not look like him", even if the pixel art is
  good. Keep features at the size and position they have in the drawing.
- Change only what the user asked for. If they say "fix the back foot", leave the front one alone.
- Ask what the shapes *are* when it matters for the design (a "crown" may be a jester's hat; a
  "mask" may be a demon) — it changes the shading, the personality and the extra views.

## Art rules that matter

- **Silhouette first.** Block the shape in one colour and check it reads as the thing at 1×.
  If the silhouette fails, no shading will save it.
- **Leave a 1px empty margin** around the sprite, or the outline gets clipped at the canvas edge.
- **Light from one direction** (top-left by default): highlights on top/left, shadows bottom/right.
- **Few colours, 3 shades per material.** More colours ≠ better; it looks noisy.
  One small saturated accent (e.g. red eye + bells on a grey character) pops far more than many.
- **No pillow shading** (darkening evenly toward every edge) — it flattens the form.
- **Clean lines:** avoid "jaggies" (uneven steps like 1-2-1-3). Curves use steadily changing
  runs (3-2-1-1 or 1-1-2-3); diagonals use even steps.
- **No orphan pixels** — a lone pixel of a colour that doesn't describe anything is noise.
- **Eyes and faces are 1–2 pixels** at 16×16. At 50px a face can carry real design (panels,
  a domed eye with an iris, a toothy grin) — and then the face must match the user's design.
- **Outline colour:** a very dark, slightly coloured tone (not pure #000). Optionally
  "sel-out": outline segments next to a lit area use a darker shade of that material instead.
- **Outlines in build.py:** auto-outline = every empty pixel 4-touching a filled one becomes K.
  It only draws the *outside* edge, so parts that overlap (arm over torso, one leg over the other)
  need separating: leave a 1px empty gap between them, or paint K on the neighbours of the part in
  front where it touches something already drawn. Don't add a polygon outline *and* auto-outline
  to the same shape — the double line turns thin parts solid black.
- **Characters:** ~2–3 heads tall at 16–32px reads best (chibi: a big head is fine). Feet on the
  bottom row-ish, consistent across frames so animation doesn't jitter.

## Turnarounds (front / side / back) for games

- Same canvas size and same ground row in every view, so the character doesn't jump when turning.
- **Asymmetric characters can't just be mirrored.** When a character faces screen-*left*, the
  viewer sees the character's own *left* side; facing screen-right shows their right side. Work out
  which features (one eye, a horn, a scar, two-tone/harlequin clothing) are on which side, and
  repaint each side view accordingly. Mirroring the right view to get the left one puts a
  single eye on both sides. Mirror only the parts that really are symmetric.
- Back view: mirror the front, then replace the face with the back of the head and move anything
  that sticks out (tail, horn) to the side it's actually on.
- Ship a sheet with a fixed frame order (e.g. front, right, back, left) and say the order.

## Animation

- Copy the previous frame and change only what moves; keep size and ground line fixed.
- Typical counts: idle 2–4 frames (bob 1px, ~4–6 fps), walk 8 frames (~10 fps), run 6 frames
  (~12 fps), jump 6 frames (~10 fps), attack 3–5 frames with a held anticipation frame.
- Squash & stretch: on landing, 1px shorter and 1–2px wider; in the air, 1px taller.
- Name frames `idle_0`, `walk_0`… and render one spec per animation per facing direction
  (`hero_walk_right.txt`, `hero_walk_left.txt`), or put all in one spec if the user wants a single sheet.
- For any animation, build the frames in code from parts (body copied from the base sprite,
  limbs redrawn per frame from a pose table) — far fewer mistakes than editing 8 grids by hand.
- **Side-view walk / run / jump have hard rules — read `references/side-walk-cycles.md` before
  making one.** Getting layering or hip placement wrong makes the legs look like they spin around
  each other, and the user will notice immediately.

## Tiles

Make the tile, then check it tiles: render a 3×3 copy (quick Pillow snippet) and look for
seams before delivering.

## Files

- `scripts/pixelart.py` — renderer (Python 3 + Pillow; `pip install pillow` if missing).
- `scripts/render_spec.py` — fallback renderer (same spec format) for when `pixelart.py` is missing.
- `references/palettes.md` — default palettes with ready-to-paste palette blocks.
- `references/side-walk-cycles.md` — rules and a pose table for side-view walk, run and jump.
- `examples/slime.txt` — a 2-frame mirrored sprite (`--mirror --outline K`).
