# Cerva full-body sprite (50x56). Builds cerva.txt; render with: python3 render.py cerva.txt 10
from PIL import Image, ImageDraw
W,H=50,56
PAL={'.':None,'K':'#1a1c2c','D':'#4a5470','M':'#566c86','L':'#94b0c2','W':'#f4f4f4','R':'#29243a','E':'#e43b44','e':'#a22633'}
g=[['.']*W for _ in range(H)]
def mask(fn):
    im=Image.new('L',(W,H),0); fn(ImageDraw.Draw(im))
    return [(x,y) for y in range(H) for x in range(W) if im.getpixel((x,y))]
def poly(pts,c=None,pat=None,edge=None):
    for x,y in mask(lambda d:d.polygon(pts,fill=1)): g[y][x]=pat(x,y) if pat else c
    if edge:
        for x,y in mask(lambda d:d.polygon(pts,outline=1)): g[y][x]=edge
def line(pts,c,w=1):
    for x,y in mask(lambda d:d.line(pts,fill=1,width=w)): g[y][x]=c
def px(x,y,c): g[y][x]=c
def region(x0,y0,x1,y1,fn):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if g[y][x]!='.': g[y][x]=fn(x,y,g[y][x])

# --- tail (behind everything): thin, curls up, spade tip
line([(33,41),(41,41),(45,37),(45,33)],'D',2)
poly([(42,32),(45,27),(48,32),(45,33)],'D'); px(44,31,'M'); px(45,29,'M'); px(44,30,'M')

# --- horn: diagonal pencil hatching, shadow on its right/lower edge
poly([(7,1),(5,6),(5,11),(7,15),(11,18),(15,18),(10,13),(9,9),(8,5)],pat=lambda x,y:'M' if (x+y)%3==0 else 'L')
for x,y in [(9,7),(9,10),(10,12),(12,15),(13,16),(14,17)]: px(x,y,'D')

# --- jester hat: four points, dark/white alternating, lit on the left
spikes=[([(13,17),(14,6),(20,17)],'D'),([(18,17),(23,2),(28,17)],'W'),
        ([(26,17),(31,4),(34,17)],'D'),([(32,17),(38,8),(40,17)],'W')]
for pts,c in spikes:
    poly(pts,c)
    cells=mask(lambda d:d.polygon(pts,fill=1)); tip=pts[1]
    for y in set(y for _,y in cells):
        row=sorted(x for x,yy in cells if yy==y)
        if y>tip[1]+1 and len(row)>2:
            px(row[0],y,'M' if c=='D' else 'W')         # lit left edge
            if c=='W': px(row[-1],y,'L')                # shaded right edge
            if c=='D': px(row[-1],y,'R') if len(row)>4 else None
for (pts,c) in spikes:                       # red bells on the tips
    tx,ty=pts[1]
    for x,y in [(tx-1,ty-1),(tx,ty-1),(tx-1,ty),(tx,ty)]: px(x,y,'E')
    px(tx,ty,'e')
# hat band with diamond studs
for x in range(12,41):
    px(x,17,'K'); px(x,18,'L'); px(x,19,'M')
for x in range(15,40,5): px(x,18,'W'); px(x,19,'L')

# --- face
poly([(13,20),(39,20),(39,26),(36,31),(30,34),(21,34),(16,31),(13,26)],'W')
# four panels like the sketch: hatched top-left, eye top-right, grin bottom-left, shaded bottom-right
region(13,20,25,25,lambda x,y,c:('M' if (x+y)%3==0 or (x-y)%3==0 else 'L') if c=='W' else c)
region(27,27,39,34,lambda x,y,c:('D' if (x*7+y*3)%6==0 else 'M') if c=='W' else c)
region(27,27,27,34,lambda x,y,c:'L' if c in 'MD' else c)                   # lit edge of the shaded panel
for x in range(13,40):
    if g[26][x]!='.': g[26][x]='K'                                         # horizontal divider
for y in range(20,35):
    if g[y][26]!='.': g[y][26]='K'                                         # vertical divider
# eye: dome sitting on the divider, red iris
for x,y in [(27,25),(28,24),(29,23),(30,22),(31,21),(32,21),(33,21),(34,21),(35,22),(36,23),(37,24),(38,25)]: px(x,y,'K')
for x,y,c in [(32,23,'E'),(33,23,'E'),(31,24,'E'),(32,24,'K'),(33,24,'K'),(34,24,'e'),(32,25,'e'),(33,25,'e'),(31,25,'L'),(34,25,'L')]: px(x,y,c)
# grin: wedge in the bottom-left panel, pointed on the left, cut off by the divider
top=28
bottom={18:30,19:30,20:31,21:31,22:31,23:32,24:32,25:32}
px(17,top+1,'K')
for x,bot in bottom.items():
    px(x,top,'K')
    for y in range(top+1,bot): px(x,y,'W')
    if bot-top>=3: px(x,top+2,'L')                                         # where the teeth meet
    px(x,bot,'K')
# --- neck ruff: scalloped collar
for x in range(15,36):
    px(x,34,'L' if x%3==0 else 'W')
    px(x,35,'W' if x%3!=2 else 'L')
    if x%3==1: px(x,36,'W')
# --- torso: harlequin split, lit left edge, shadow right edge
poly([(17,37),(33,37),(33,45),(17,45)],pat=lambda x,y:'D' if x<25 else 'L')
region(17,37,17,45,lambda x,y,c:'M'); region(33,37,33,45,lambda x,y,c:'M')
for y in (39,42): px(25,y,'E'); px(25,y+1,'e')       # bell buttons
# belt + buckle
for x in range(17,34): px(x,46,'R')
for x in (24,25,26): px(x,46,'L')
px(25,46,'W')

# --- arms (1px gap from torso so outline separates them) with claws
for y in range(37,46):
    px(13,y,'W'); px(14,y,'L'); px(15,y,'L')
    px(35,y,'M'); px(36,y,'D'); px(37,y,'D')
px(16,37,'L'); px(34,37,'D')
for x in (12,14,16): px(x,47,'W')
for x in (13,14,15): px(x,46,'L')
for x in (34,36,38): px(x,47,'W')
for x in (35,36,37): px(x,46,'D')

# --- legs (colours swapped vs torso)
for y in range(47,52):
    for x in range(19,23): px(x,y,'D' if x>19 else 'M')
    for x in range(28,32): px(x,y,'L' if x<31 else 'M')
# --- curly shoes with bells on the toes
for x in range(15,24): px(x,52,'D'); px(x,53,'D')
for x in range(17,24): px(x,54,'D')
px(16,52,'M'); px(17,52,'M'); px(15,53,'D'); px(14,52,'D'); px(14,51,'D'); px(13,50,'E'); px(14,50,'e')
for x in range(27,36): px(x,52,'L'); px(x,53,'L')
for x in range(27,34): px(x,54,'L')
px(34,53,'M'); px(35,53,'M'); px(36,52,'L'); px(36,51,'L'); px(36,50,'E'); px(37,50,'e')
# --- auto outline
out=[r[:] for r in g]
for y in range(H):
    for x in range(W):
        if g[y][x]=='.' and any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
            out[y][x]='K'
spec='palette:\n'+''.join(f'  {k} = {v or "transparent"}\n' for k,v in PAL.items())+'frame: idle_0\n'+''.join('  '+''.join(r)+'\n' for r in out)
open('cerva.txt','w').write(spec)
