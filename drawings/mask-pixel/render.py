# Renders a palette+grid spec (.txt) to NAME.png, NAME_x10.png, NAME_preview.png
import sys,os
from PIL import Image,ImageDraw
src=sys.argv[1]; s=int(sys.argv[2]) if len(sys.argv)>2 else 10
pal={};rows=[];mode=None
for line in open(src):
    t=line.strip()
    if t=='palette:':mode='p';continue
    if t.startswith('frame:'):mode='f';continue
    if not t:continue
    if mode=='p':
        k,v=[a.strip() for a in t.split('=')];pal[k]=None if v=='transparent' else tuple(int(v[i:i+2],16) for i in(1,3,5))+(255,)
    else: rows.append(t)
h,w=len(rows),len(rows[0]);im=Image.new('RGBA',(w,h),(0,0,0,0))
for y,r in enumerate(rows):
    for x,c in enumerate(r):
        if pal[c]: im.putpixel((x,y),pal[c])
n=os.path.splitext(src)[0];im.save(n+'.png')
big=im.resize((w*s,h*s),Image.NEAREST);big.save(f'{n}_x{s}.png')
pv=Image.new('RGBA',big.size)
d=ImageDraw.Draw(pv)
for y in range(h):
    for x in range(w): d.rectangle([x*s,y*s,x*s+s-1,y*s+s-1],fill=(200,200,200,255) if (x+y)%2 else (230,230,230,255))
pv.alpha_composite(big);d=ImageDraw.Draw(pv)
for i in range(w+1):d.line([(i*s,0),(i*s,h*s)],fill=(0,0,0,40))
for i in range(h+1):d.line([(0,i*s),(w*s,i*s)],fill=(0,0,0,40))
pv.save(n+'_preview.png')
