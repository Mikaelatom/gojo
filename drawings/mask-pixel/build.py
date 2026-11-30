# Builds mask.txt (palette + one grid per frame) from shapes. Render with: python3 render.py mask.txt 10
from PIL import Image, ImageDraw
W,H=50,56
F=1.5  # shapes designed on a 32px grid, scaled up
PAL={'.':None,'K':'#1a1c2c','D':'#4a5470','M':'#566c86','L':'#94b0c2','W':'#f4f4f4','R':'#29243a'}
def sc(pts): return [(round(x*F)+1,round(y*F)) for x,y in pts]
def base():
    g=[['.']*W for _ in range(H)]
    def poly(pts,c=None,pattern=None):
        im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon(sc(pts),fill=1)
        for y in range(H):
            for x in range(W):
                if im.getpixel((x,y)): g[y][x]=pattern(x,y) if pattern else c
    hatch=lambda x,y:'M' if (x+y)%3==0 else 'L'
    cross=lambda x,y:'M' if (x+y)%4==0 or (x-y)%4==0 else 'L'
    poly([(6,1),(4,4),(3,9),(5,15),(8,19),(11,19),(7,14),(5,9),(5,5)],pattern=hatch)          # horn
    poly([(9,19),(10,13),(13,6),(14,12),(16,10),(18,14),(21,10),(24,7),(26,12),(28,16),(28,19)],'W')  # crown
    for x0,x1,top in [(14,15,21),(19,20,11),(25,26,17),(31,32,18),(37,38,12)]:               # spike stripes
        for x in range(x0,x1+1):
            for y in range(top,29):
                if g[y][x]!='.': g[y][x]='D'
                if x==x1 and g[y][x]=='D': g[y][x]='M'   # lit edge on the right
    poly([(27,16),(28,16),(28,18.6),(26,18.6)],'D')
    for y in (29,30):
        for x in range(12,45): g[y][x]='M' if x%4==0 else 'L'                                    # band
    poly([(8,21),(29,21),(28,27),(26,31),(22,33),(15,33.5),(11.5,32),(9,29),(8,25)],'W')                    # face
    poly([(8,21),(17,21),(17,26),(8,26)],pattern=cross)                                         # hatched quadrant
    poly([(18,27),(28,27),(26,31),(22,33),(18,33)],'M')                                         # shaded panel
    for y in range(40,H):
        for x in range(27,44):
            if g[y][x]=='M' and (x*7+y*3)%6==0: g[y][x]='D'
            if g[y][x]=='M' and x<=29: g[y][x]='L'
    for x in range(W):
        if g[39][x]!='.': g[39][x]='K'
        if g[40][x]=='W' and x<26: g[40][x]='L'
    for y in range(31,H):
        if g[y][26]!='.': g[y][26]='K'
    return g
def eye(g,blink=False):
    for x in range(29,44): g[38][x]='K'
    dome=[(29,37),(30,36),(31,35),(32,34),(33,34),(34,33),(35,33),(36,33),(37,33),(38,34),(39,34),(40,35),(41,36),(42,37)]
    for x,y in dome: g[y][x]='K'
    if blink:
        for x in range(31,41): g[37][x]='K'
    else:
        for x,y in [(35,34),(36,34),(34,35),(37,35),(34,36),(37,36),(35,37),(36,37)]: g[y][x]='K'   # iris ring
        g[35][35]='D'; g[35][36]='D'; g[36][35]='D'; g[36][36]='K'                                    # pupil
def mouth(g,o):
    # wedge-shaped grin like the sketch: flat top, pointed on the left, deepest at the divider.
    # o = how far the jaw drops (0 = closed grin, teeth together)
    top=42
    bottom={18:45,19:45,20:46,21:46,22:47,23:47,24:47,25:47}   # closed grin's lower edge
    g[top+1][17]='K'
    for x,bot in bottom.items():
        inner=bot-top-1                       # rows of teeth when closed
        g[top][x]='K'
        y=top+1
        g[y][x]='W'; y+=1                     # upper teeth
        if o==0:
            if inner>=2: g[y][x]='L'; y+=1    # line where the teeth meet
        else:
            for _ in range(o): g[y][x]='R'; y+=1
        for _ in range(inner-2):              # lower teeth
            g[y][x]='W'; y+=1
        g[y][x]='K'
def outline(g):
    out=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x]=='.' and any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
                out[y][x]='K'
    return out
frames=[]
for name,a,bl in [('talk_0',0,False),('talk_1',1,False),('talk_2',2,False),('talk_3',1,False),
                  ('talk_4',0,False),('talk_5',2,False),('talk_6',1,False),('talk_7',0,True)]:
    g=base(); eye(g,bl); mouth(g,a); frames.append((name,outline(g)))
spec='palette:\n'+''.join(f'  {k} = {v or "transparent"}\n' for k,v in PAL.items())
for n,g in frames: spec+=f'frame: {n}\n'+''.join('  '+''.join(r)+'\n' for r in g)
open('mask.txt','w').write(spec)
