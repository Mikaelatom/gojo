# Side-view animations for Cerva: walk (4f), run (6f), jump (6f), facing right and left.
# Reuses the side sprites from build.py: keeps head/torso/arm/tail, redraws legs + shoes per frame.
# Usage: python3 anim.py  -> writes anim/cerva_{walk,run,jump}_{right,left}.txt, then renders them.
import os, subprocess
from PIL import Image, ImageDraw
import build
W,PAL=build.W,build.PAL; H=build.H+build.LEG_EXTRA   # 50x64, long legs
HIPS={'far':23,'near':26}; HIP_Y=47; GROUND_ANKLE=59   # side view: hips nearly overlap
DARKER={'W':'L','L':'M','M':'D','D':'R','R':'R'}   # back leg is shaded darker so it sits behind

def cells_line(pts,w):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).line(pts,fill=1,width=w)
    if w>1:
        d=ImageDraw.Draw(im)
        for x,y in pts: d.ellipse([x-w//2,y-w//2,x+w//2,y+w//2],fill=1)
    return {(x,y) for y in range(H) for x in range(W) if im.getpixel((x,y))}

def paint(g,cells,colour,sep=True,top=0,ignore=frozenset()):
    if sep:   # dark edge where this part overlaps anything already drawn (separates near from far)
        for x,y in cells:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                nx,ny=x+dx,y+dy
                if 0<=nx<W and 0<=ny<H and (nx,ny) not in cells and (nx,ny) not in ignore and g[ny][nx]!='.' and ny>=top: g[ny][nx]='K'
    for x,y in cells:
        if 0<=x<W and 0<=y<H: g[y][x]=colour(x,y) if callable(colour) else colour

def leg(g,hx,hy,ax,ay,base,shade,sep,bend=1):
    # thigh + shin with the knee pushed `bend` px forward (the facing direction)
    kx=(hx+ax)//2+bend
    pts=[(hx,hy),(kx,(hy+ay)//2),(ax,ay)]
    c=cells_line(pts,3)
    paint(g,c,lambda x,y: shade if x>=max(cx for cx,cy in c if cy==y) else base,sep,top=hy)
    return c

def shoe(g,ax,ay,base,shade,bell,sep,tilt=0,ignore=frozenset()):
    if tilt:   # pushing off: foot bent at the toes - heel raised high, shoe angled down, only the toe on the ground
        rows={ay-2:(ax-2,ax),ay-1:(ax-3,ax+2),ay:(ax-2,ax+4),ay+1:(ax,ax+6),ay+2:(ax+2,ax+8),ay+3:(ax+4,ax+8)}
        c={(x,y) for y,(x0,x1) in rows.items() for x in range(x0,x1+1)}
        c|={(ax+9,ay+2),(ax+10,ay+1),(ax+10,ay)}
        paint(g,c,lambda x,y: shade if (x,y+1) not in c else base,sep,ignore=ignore)
        if bell: g[ay-1][ax+10]='E'; g[ay-1][ax+11]='e'
        return
    c=set()
    for x in range(ax-2,ax+7): c.add((x,ay+1)); c.add((x,ay+2))
    for x in range(ax-1,ax+6): c.add((x,ay+3))
    c|={(ax+7,ay+1),(ax+8,ay),(ax+8,ay-1)}
    paint(g,c,lambda x,y: shade if (y==ay+2 and x>=ax+4) else base,sep,ignore=ignore)
    if bell: g[ay-2][ax+8]='E'; g[ay-2][ax+9]='e'

def frame(src,dy,near,far,lean=0,swing=0):
    """src: side grid facing right. dy: body drop. near/far: (ankle dx from hip, ankle lift)."""
    colours={'near':(src[49][28],src[49][30],src[53][30]),'far':(src[49][21],src[49][22],src[53][21])}
    g=[['.']*W for _ in range(H)]
    hy=HIP_Y+dy
    legcells={}
    def ankle(which,pose):
        return HIPS[which]+pose[0],GROUND_ANKLE-pose[1]
    def tilt(pose): return pose[2] if len(pose)>2 else 0
    def bend(pose):
        if len(pose)>3: return pose[3]
        return min(2,pose[1])            # lifted foot: knee eases forward 1-2px; planted leg straight
    def legonly(which,pose,sep):
        base,shade,_=colours[which]; ax,ay=ankle(which,pose); t=tilt(pose)
        legcells[which]=leg(g,HIPS[which]+1,hy,(ax-1 if t else ax+1),(ay-3 if t else ay),base,shade,sep,bend(pose))
    def shoeonly(which,pose,sep):
        _,_,shoec=colours[which]; ax,ay=ankle(which,pose)
        shoe(g,ax,ay,shoec,'M',True,sep,tilt(pose),ignore=legcells[which])
    legonly('far',far,False)            # back leg + back shoe: always behind
    shoeonly('far',far,False)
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
    legonly('near',near,True)           # front leg + front shoe: always in front
    shoeonly('near',near,True)
    return g

def outline(g):
    out=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x]=='.' and any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):
                out[y][x]='K'
    return out

def cycle(foot,dys,leans,swings):
    """foot: per-frame (p, lift, tilt) for the near foot; far foot runs half a cycle behind."""
    n=len(foot); out=[]
    for i in range(n):
        pn,ln,tn=foot[i]; pf,lf,tf=foot[(i+n//2)%n]
        out.append((dys[i],(pn-1,ln,tn),(pf+1,lf,tf),leans[i],swings[i]))
    return out
# near foot over one cycle: planted and sliding back (front -> back), heel-up push-off, then swing forward lifted
# near foot over the cycle (p = ankle x from body centre, lift): the far foot runs half a cycle behind.
#   contact (legs apart) -> down -> passing (lifted foot next to the planted one) -> up -> mirrored
WALK=[(8,0,0),(5,0,0),(1,0,0),(-3,0,0),(-8,0,0),(-5,1,0),(0,3,0),(4,2,0)]
RUN=[(9,0,0),(2,0,0),(-6,2,0),(-2,5,0),(4,4,0),(9,2,0)]
ANIMS={
 # name: (fps, [(body dy, near ankle (dx,lift[,tilt[,knee bend]]), far ankle (...), head lean, arm swing)])
 'walk':(10,cycle(WALK,[1,1,0,0,1,1,0,0],[0]*8,[-2,-1,0,1,2,1,0,-1])),
 'run':(12,cycle(RUN,[0,1,0,0,1,0],[1]*6,[-3,-1,2,3,1,-2])),
 'jump':(10,[(3,(3,0,0,3),(-4,0,0,3),0,-2),(0,(2,0,0,0),(-3,1,0,0),0,2),(0,(3,5,0,2),(-3,6,0,2),0,3),
             (0,(3,6,0,2),(-2,7,0,2),0,3),(0,(3,2,0,1),(-3,3,0,1),0,1),(3,(4,0,0,3),(-5,0,0,3),0,-1)]),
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
