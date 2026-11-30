# Side-view animations for Cerva: walk (4f), run (6f), jump (6f), facing right and left.
# Reuses the side sprites from build.py: keeps head/torso/arm/tail, redraws legs + shoes per frame.
# Usage: python3 anim.py  -> writes anim/cerva_{walk,run,jump}_{right,left}.txt, then renders them.
import os, subprocess
from PIL import Image, ImageDraw
import build
W,H,PAL=build.W,build.H,build.PAL
HIPS={'far':21,'near':28}; HIP_Y=47; GROUND_ANKLE=51

def cells_line(pts,w):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).line(pts,fill=1,width=w)
    if w>1:
        d=ImageDraw.Draw(im)
        for x,y in pts: d.ellipse([x-w//2,y-w//2,x+w//2,y+w//2],fill=1)
    return {(x,y) for y in range(H) for x in range(W) if im.getpixel((x,y))}

def paint(g,cells,colour,sep=True,top=0):
    if sep:   # dark edge where this part overlaps anything already drawn (separates near from far)
        for x,y in cells:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                nx,ny=x+dx,y+dy
                if 0<=nx<W and 0<=ny<H and (nx,ny) not in cells and g[ny][nx]!='.' and ny>=top: g[ny][nx]='K'
    for x,y in cells:
        if 0<=x<W and 0<=y<H: g[y][x]=colour(x,y) if callable(colour) else colour

def leg(g,hx,hy,ax,ay,base,shade,sep):
    c=cells_line([(hx,hy),(ax,ay)],3)
    paint(g,c,lambda x,y: shade if x>=max(cx for cx,cy in c if cy==y) else base,sep,top=hy)

def shoe(g,ax,ay,base,shade,bell,sep):
    # front shoe: original shape
    c=set()
    for x in range(ax-2,ax+7): c.add((x,ay+1)); c.add((x,ay+2))
    for x in range(ax-1,ax+6): c.add((x,ay+3))
    c|={(ax+7,ay+1),(ax+8,ay),(ax+8,ay-1)}
    paint(g,c,lambda x,y: shade if (y==ay+2 and x>=ax+4) else base,sep)
    if bell: g[ay-2][ax+8]='E'; g[ay-2][ax+9]='e'

def frame(src,dy,near,far,lean=0,swing=0):
    """src: side grid facing right. dy: body drop. near/far: (ankle dx from hip, ankle lift)."""
    colours={'near':(src[49][28],src[49][30],src[53][30]),'far':(src[49][21],src[49][22],src[53][21])}
    g=[['.']*W for _ in range(H)]
    hy=HIP_Y+dy
    def ankle(which,pose):
        dx,lift=pose
        return HIPS[which]+dx,GROUND_ANKLE-lift
    def legonly(which,pose,sep):
        base,shade,_=colours[which]; ax,ay=ankle(which,pose)
        leg(g,HIPS[which]+1,hy,ax+1,ay,base,shade,sep)
    def shoeonly(which,pose,sep):
        _,_,shoec=colours[which]; ax,ay=ankle(which,pose)
        shoe(g,ax,ay,shoec,'M',True,sep)     # back shoe is the same shoe as the front one
    legonly('far',far,False)
    # body: everything above the legs (+ the hand's claws), dropped by dy, head leaning by `lean`
    for y in range(0,48):
        for x in range(W):
            c=src[y][x]
            if c=='.' or (y==47 and not 23<=x<=27): continue
            nx=x+(lean if y<34 else 0); ny=y+dy
            if 0<=nx<W and 0<=ny<H: g[ny][nx]=c
    if swing:   # swing the lower arm: vacate it, then redraw it shifted (more at the hand)
        arm=[]
        for y in range(41,48):
            for x in range(23,28):
                if src[y][x]!='.' and (y<47 or 23<=x<=27): arm.append((x,y,src[y][x]))
        for x,y,c in arm:
            fill=src[y][21] if y<46 else (src[46][21] if y==46 else '.')
            g[y+dy][x]=fill
        for x,y,c in arm:
            sh=swing if y>=44 else swing//2
            g[y+dy][x+sh]=c
    legonly('near',near,True)
    shoeonly('far',far,True)     # back shoe drawn over the front leg so its curled toe always shows
    shoeonly('near',near,True)
    return g

def outline(g):
    out=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x]=='.' and any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
                out[y][x]='K'
    return out

ANIMS={
 # name: (fps, [(body dy, near ankle (dx,lift), far ankle (dx,lift), head lean, arm swing)])
 # feet are spaced so the back shoe's curled toe + bell always peek out from behind the front shoe
 'walk':(8,[(1,(4,0),(-5,0),0,-2),(0,(1,0),(-5,2),0,0),(1,(-12,0),(11,0),0,2),(0,(2,2),(-5,0),0,0)]),
 'run':(12,[(0,(5,0),(-6,2),1,-3),(1,(1,0),(-6,4),1,-1),(0,(-10,1),(10,2),1,2),
            (0,(-13,2),(12,0),1,3),(1,(2,4),(-5,0),1,1),(0,(5,2),(-6,1),1,-2)]),
 'jump':(10,[(2,(3,0),(-5,0),0,-2),(0,(3,0),(-5,0),0,2),(0,(4,3),(-5,5),0,3),
             (0,(3,5),(-5,6),0,3),(0,(4,1),(-5,2),0,1),(2,(4,0),(-6,0),0,-1)]),
}
os.makedirs('anim',exist_ok=True)
for name,(fps,frames) in ANIMS.items():
    for facing,src,flip in (('right',build.side_r,False),('left',build.side,True)):
        spec='palette:\n'+''.join(f'  {k} = {v or "transparent"}\n' for k,v in PAL.items())
        for i,(dy,near,far,lean,swing) in enumerate(frames):
            g=outline(frame(src,dy,near,far,lean,swing))
            if flip: g=[r[::-1] for r in g]
            spec+=f'frame: {name}_{i}\n'+''.join('  '+''.join(r)+'\n' for r in g)
        p=f'anim/cerva_{name}_{facing}.txt'; open(p,'w').write(spec)
        subprocess.run(['python3','render.py',p,'6',str(fps)],check=True)
