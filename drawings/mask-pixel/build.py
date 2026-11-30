# Builds mask.txt (palette + grid spec) from shapes, then renders PNGs from the spec.
from PIL import Image, ImageDraw
W,H=32,36
PAL={'.':None,'K':'#1a1c2c','D':'#4a5470','M':'#566c86','L':'#94b0c2','W':'#f4f4f4'}
g=[['.']*W for _ in range(H)]
def poly(pts,c,pattern=None):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(pts,fill=1)
    for y in range(H):
        for x in range(W):
            if im.getpixel((x,y)): g[y][x]=pattern(x,y) if pattern else c
def px(x,y,c): g[y][x]=c
hatch=lambda x,y:'M' if (x+y)%2==0 and y%2==0 else 'L'          # horn: diagonal hatching
cross=lambda x,y:'M' if (x+y)%3==0 or (x-y)%3==0 else 'L'  # cross-hatched panel
# horn (curves up-left to a point)
poly([(6,1),(4,4),(3,9),(5,15),(8,19),(11,19),(7,14),(5,9),(5,5)],None,hatch)
# crown spikes (white base) and band
poly([(9,19),(10,13),(13,6),(14,12),(16,10),(18,14),(21,10),(24,7),(26,12),(28,16),(28,19)],'W')
for xs,top in [((9,10),14),((12,13),7),((16,16),11),((20,21),12),((24,25),8)]:
    for x in range(xs[0],xs[1]+1):
        for y in range(top,19): 
            if g[y][x]!='.': g[y][x]='D'
poly([(27,16),(28,16),(28,18),(26,18)],'D')
for x in range(8,30): px(x,19,'L'); px(x,20,'L')
for x in range(10,29,3): px(x,19,'M'); px(x,20,'M')
# face shield
poly([(8,21),(29,21),(28,27),(26,31),(22,33),(15,33),(11,30),(8,25)],'W')
poly([(8,21),(17,21),(17,26),(8,26)],None,cross)      # cross-hatched quadrant
poly([(18,27),(28,27),(26,31),(22,33),(18,33)],'M')            # shaded lower-right
for y in range(27,34):
    for x in range(18,28):
        if g[y][x]=='M' and (x*7+y*3)%5==0: g[y][x]='D'
for x in range(9,29): px(x,26,'K') if g[26][x]!='.' else None  # divider
for y in range(21,34):
    if g[y][17]!='.': g[y][17]='K'
# eye panel: half-ellipse lid + pupil
for x in range(19,28): px(x,25,'K')
for x,y in [(19,24),(20,23),(21,22),(22,22),(23,22),(24,22),(25,22),(26,23),(27,24)]: px(x,y,'K')
for x,y in [(23,23),(24,23),(23,24),(24,24)]: px(x,y,'K')
px(23,23,'L')
# mouth slit (lens shape) lower-left
for x in range(11,17): px(x,29,'K')
for x in range(12,16): px(x,30,'D')
px(11,30,'K'); px(16,30,'K')
# auto outline
out=[r[:] for r in g]
for y in range(H):
    for x in range(W):
        if g[y][x]=='.' and any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx] not in '.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
            out[y][x]='K'
spec='palette:\n'+''.join(f'  {k} = {v or "transparent"}\n' for k,v in PAL.items())+'frame: mask\n'+''.join('  '+''.join(r)+'\n' for r in out)
open('mask.txt','w').write(spec)
