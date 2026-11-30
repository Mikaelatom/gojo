# Cerva full-body sprite (36x36). Builds cerva.txt; render with: python3 render.py cerva.txt 12
from PIL import Image, ImageDraw
W,H=36,36
PAL={'.':None,'K':'#1a1c2c','D':'#4a5470','M':'#566c86','L':'#94b0c2','W':'#f4f4f4','R':'#29243a','E':'#e43b44','e':'#a22633'}
g=[['.']*W for _ in range(H)]
def poly(pts,c=None,pat=None):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(pts,fill=1)
    for y in range(H):
        for x in range(W):
            if im.getpixel((x,y)): g[y][x]=pat(x,y) if pat else c
def line(pts,c,w=1):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).line(pts,fill=1,width=w)
    for y in range(H):
        for x in range(W):
            if im.getpixel((x,y)): g[y][x]=c
def px(x,y,c): g[y][x]=c
hatch=lambda x,y:'M' if (x+y)%3==0 else 'L'
# tail (behind body), spade tip
line([(22,29),(28,30),(31,28),(31,26)],'D',1)
poly([(30,25),(31,23),(32,25),(31,26)],'D')
# horn
poly([(5,1),(4,4),(5,8),(8,11),(10,11),(7,7),(6,4)],pat=hatch)
# jester hat: four points, alternating dark/white, bells on the tips
for pts,c in [([(9,11),(11,4),(13,11)],'D'),([(12,11),(16,2),(19,11)],'W'),([(18,11),(21,3),(24,11)],'D'),([(23,11),(26,5),(28,11)],'W')]:
    poly(pts,c)
for x,y in [(11,3),(16,1),(21,2),(26,4)]: px(x,y,'E')
for x in range(9,29): px(x,10,'M' if x%3==0 else 'L'); px(x,11,'L')
# face (simplified): white mask, shaded lower-right, one red eye, wide grin
poly([(10,12),(27,12),(27,16),(25,19),(20,20),(14,20),(11,18)],'W')
poly([(21,16),(27,16),(25,19),(20,20),(21,20)],'M')
# shaded top-right around the eye (hatched like the sketch)
for y in range(12,15):
    for x in range(19,28):
        if g[y][x]=='W': g[y][x]='M' if (x+y)%2==0 else 'L'
for x in range(20,26): px(x,14,'K')                                   # eye: dome
for x,y in [(20,13),(21,12),(22,12),(23,12),(24,12),(25,13)]: px(x,y,'K')
px(21,13,'W'); px(22,13,'E'); px(23,13,'e'); px(24,13,'W')
# small grin, lower-left: crescent with teeth
for x in range(12,19): px(x,15,'K')
px(12,16,'K'); px(18,16,'K')
for x in range(13,18): px(x,16,'W' if x%2 else 'L')
px(13,17,'K'); px(17,17,'K')
for x in range(14,17): px(x,17,'W')
for x in range(14,17): px(x,18,'K')
# neck ruff (zigzag)
for x in range(12,25):
    px(x,20,'W' if x%2 else 'L'); px(x,21,'L' if x%2 else 'W')
# torso: harlequin split
poly([(13,22),(23,22),(23,27),(13,27)],pat=lambda x,y:'D' if x<18 else 'L')
for y in (23,25): px(18,y,'E')                                       # bell buttons
for x in range(13,24): px(x,28,'K')                                   # belt
# arms hanging at the sides, 1px gap from the torso so the outline separates them; claws
for y in range(23,29): px(10,y,'L'); px(11,y,'L'); px(25,y,'D'); px(26,y,'D')
px(12,22,'L'); px(24,22,'D'); px(11,22,'L'); px(25,22,'D')
px(9,29,'W'); px(11,29,'W'); px(25,29,'W'); px(27,29,'W')
# legs (colours swap vs torso) + curly shoes
poly([(14,29),(16,29),(16,32),(14,32)],'L'); poly([(20,29),(22,29),(22,32),(20,32)],'D')
poly([(11,33),(17,33),(17,34),(12,34)],'D'); px(10,32,'D'); px(11,33,'D'); px(9,31,'E')
poly([(19,33),(25,33),(24,34),(19,34)],'L'); px(26,32,'L'); px(25,33,'L'); px(27,31,'E')
# auto outline
out=[r[:] for r in g]
for y in range(H):
    for x in range(W):
        if g[y][x]=='.' and any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
            out[y][x]='K'
spec='palette:\n'+''.join(f'  {k} = {v or "transparent"}\n' for k,v in PAL.items())+'frame: idle_0\n'+''.join('  '+''.join(r)+'\n' for r in out)
open('cerva.txt','w').write(spec)
