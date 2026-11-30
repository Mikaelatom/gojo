# Fallback renderer for the palette + grid spec format (use scripts/pixelart.py when it exists).
# Usage: python render_spec.py SPEC.txt [scale=10] [fps=8]
# Writes: NAME.png (frame 0, 1x), NAME_xS.png (frame 0 scaled), NAME_sheet.png (all frames in a row, 1x),
#         NAME.gif (scaled animation), NAME_preview.png (every frame, scaled, checkerboard + pixel grid)
import sys, os
from PIL import Image, ImageDraw

src = sys.argv[1]
s = int(sys.argv[2]) if len(sys.argv) > 2 else 10
fps = int(sys.argv[3]) if len(sys.argv) > 3 else 8

pal, frames, mode = {}, [], None
for line in open(src):
    t = line.strip()
    if t == 'palette:': mode = 'p'; continue
    if t.startswith('frame:'): mode = 'f'; frames.append([]); continue
    if not t: continue
    if mode == 'p':
        k, v = [a.strip() for a in t.split('=')]
        pal[k] = None if v == 'transparent' else tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    else:
        frames[-1].append(t)

ims = []
for rows in frames:
    h, w = len(rows), len(rows[0])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if pal[c]: im.putpixel((x, y), pal[c])
    ims.append(im)

n = os.path.splitext(src)[0]
w, h = ims[0].size
ims[0].save(n + '.png')
ims[0].resize((w * s, h * s), Image.NEAREST).save(f'{n}_x{s}.png')
sheet = Image.new('RGBA', (w * len(ims), h))
for i, im in enumerate(ims): sheet.paste(im, (i * w, 0))
sheet.save(n + '_sheet.png')
bigs = [im.resize((w * s, h * s), Image.NEAREST) for im in ims]
bigs[0].save(n + '.gif', save_all=True, append_images=bigs[1:], duration=1000 // fps, loop=0, disposal=2)

def prev(big):
    pv = Image.new('RGBA', big.size); d = ImageDraw.Draw(pv)
    for y in range(h):
        for x in range(w):
            d.rectangle([x * s, y * s, x * s + s - 1, y * s + s - 1],
                        fill=(200, 200, 200, 255) if (x + y) % 2 else (230, 230, 230, 255))
    pv.alpha_composite(big); d = ImageDraw.Draw(pv)
    for i in range(w + 1): d.line([(i * s, 0), (i * s, h * s)], fill=(0, 0, 0, 40))
    for i in range(h + 1): d.line([(0, i * s), (w * s, i * s)], fill=(0, 0, 0, 40))
    return pv

pv = Image.new('RGBA', (w * s * len(bigs), h * s))
for i, b in enumerate(bigs): pv.paste(prev(b), (i * w * s, 0))
pv.save(n + '_preview.png')
