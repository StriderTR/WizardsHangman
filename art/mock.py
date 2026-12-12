import os
ONLY=os.environ.get('ONLY','all');NOCH=ONLY!='all'
import random, math
from PIL import Image, ImageDraw
random.seed(7)
W,H=256,192
SW=176
OX,OY=80,70
img=Image.new('RGB',(W,H),(8,8,24)); d=ImageDraw.Draw(img)
def P(x,y,z=0): return (OX+(x-y)*8, OY+(x+y)*4-z)
def poly(pts,c): d.polygon([(round(a),round(b)) for a,b in pts],fill=c)
def line(a,b,c): d.line([(round(a[0]),round(a[1])),(round(b[0]),round(b[1]))],fill=c)
def px(x,y,c):
    if 0<=x<W and 0<=y<H: img.putpixel((int(x),int(y)),c)
# ---------- palette
SKY0=(10,10,34);SKY1=(24,22,66);SKY2=(46,36,92)
MOON=(236,232,196);MOON2=(196,192,160)
TOWER=(18,16,44);TOWER2=(28,24,60)
MORT=(40,36,62)
BRK=[(96,90,128),(106,100,140)]
BRK_D=[(70,64,98),(78,72,108)]
BRK_L=[(124,118,156),(136,130,168)]
FLOOR=[(84,80,110),(94,90,122),(78,74,106)]
FEDGE=(50,46,76)
MOSS=(60,122,72);MOSS2=(42,92,56)
WOOD=[(118,78,44),(104,68,38),(90,58,32)];WOOD_D=(66,40,22);WOOD_L=(142,98,58)
WOODR=[(78,50,28),(70,44,24)]
GOLD=(240,192,64)
ROBE=(104,50,150);ROBE_D=(70,34,106);ROBE_L=(138,76,184)
SKIN=(236,200,168);BEARD=(214,214,226);BEARD_D=(160,160,184)
FIRE1=(255,214,90);FIRE2=(255,140,40);FIRE3=(210,70,30)
GREEN=(70,230,110);GREEN_D=(30,140,70)
def sky():
    for y in range(0,H):
        t=min(1,y/110)
        c=tuple(int(SKY0[i]+(SKY2[i]-SKY0[i])*t) for i in range(3))
        # banded (dither between bands)
        d.line([(0,y),(SW-1,y)],fill=SKY0 if y<40 else (SKY1 if y<80 else (SKY2 if y<122 else ((17,17,34) if y<166 else (40,30,86)))))
sky()
# stars
for _ in range(34):
    x=random.randrange(0,SW);y=random.randrange(0,60)
    px(x,y,(200,200,230) if random.random()<.6 else (255,255,255))
# moon
mx,my=140,24
d.ellipse([mx-12,my-12,mx+12,my+12],fill=MOON)
d.ellipse([mx-4,my-8,mx+8,my+4],fill=MOON2)
for (a,b) in [(-6,4),(3,-2),(6,7),(-3,-8)]:
    d.ellipse([mx+a-2,my+b-2,mx+a+2,my+b+2],fill=MOON2)
# distant towers
def tower(x,top,w,roof):
    d.rectangle([x,top,x+w,70],fill=TOWER)
    poly([(x-2,top),(x+w+2,top),(x+w/2,top-roof)],TOWER2)
    for wy in (top+8,top+18):
        d.rectangle([x+w//2-1,wy,x+w//2,wy+3],fill=(255,200,90))
pass
# ---------- helpers
def vface(axis,fixed,a0,a1,z0,z1,pal,mort=MORT,bw=1.0,bh=4,off=0):
    def pt(u,z): return P(fixed,u,z) if axis=='x' else P(u,fixed,z)
    poly([pt(a0,z0),pt(a1,z0),pt(a1,z1),pt(a0,z1)],pal[0])
    k=0;z=z0
    while z<z1:
        zz=min(z+bh,z1)
        u=a0-(0.5*bw if k%2 else 0)+off
        while u<a1:
            ua=max(u,a0);ub=min(u+bw,a1)
            if ub>ua:
                poly([pt(ua,z),pt(ub,z),pt(ub,zz),pt(ua,zz)],random.choice(pal))
            u+=bw
        k+=1;z=zz
    z=z0
    while z<=z1:
        line(pt(a0,z),pt(a1,z),mort);z+=bh
    k=0;z=z0
    while z<z1:
        zz=min(z+bh,z1)
        u=a0+(0.5*bw if k%2 else 0)
        while u<=a1:
            line(pt(u,z),pt(u,zz),mort);u+=bw
        k+=1;z=zz
def top(x0,x1,y0,y1,z,c,edge=None):
    poly([P(x0,y0,z),P(x1,y0,z),P(x1,y1,z),P(x0,y1,z)],c)
    if edge:
        pts=[P(x0,y0,z),P(x1,y0,z),P(x1,y1,z),P(x0,y1,z)]
        for i in range(4): line(pts[i],pts[(i+1)%4],edge)
def box(x0,x1,y0,y1,z0,z1,lp,rp,tc,edge=None,mort=MORT,bh=4):
    vface('y',y1,x0,x1,z0,z1,lp,mort,bh=bh)
    vface('x',x1,y0,y1,z0,z1,rp,mort,bh=bh)
    top(x0,x1,y0,y1,z1,tc,edge)
# ---------- back walls
WH=60
vface('x',0,0,10,0,WH,BRK_D,MORT,bw=1.0)
vface('y',0,0,12,0,WH,BRK,MORT,bw=1.0)
# battlements
for i in range(0,12,2):
    a=P(i,0,WH);b=P(i+1,0,WH)
    poly([a,b,(b[0],b[1]-5),(a[0],a[1]-5)],BRK_L[0])
    line((a[0],a[1]-5),(b[0],b[1]-5),BRK_L[1])
for j in range(0,10,2):
    a=P(0,j,WH);b=P(0,j+1,WH)
    poly([a,b,(b[0],b[1]-5),(a[0],a[1]-5)],BRK[0])
# arched doorway on wall y=0 (x 5..8)
def arch(x0,x1,h):
    for u in [x0+i*0.05 for i in range(int((x1-x0)/0.05)+1)]:
        pass
    poly([P(x0,0,0),P(x1,0,0),P(x1,0,h),P(x0,0,h)],(20,14,30))
    # arch top
    cx=(x0+x1)/2;r=(x1-x0)/2
    pts=[P(x0,0,h)]
    for i in range(1,12):
        a=math.pi*i/12
        pts.append(P(cx-r*math.cos(a),0,h+r*8*math.sin(a)))
    pts.append(P(x1,0,h)); poly(pts,(20,14,30))
    # warm glow inside
    if __import__('os').environ.get('DOOROPEN'): return_open=True
    else: return_open=False
    if not return_open:
     poly([P(x0+.25,0,0),P(x1-.25,0,0),P(x1-.25,0,h-2),P(x0+.25,0,h-2)],(120,60,30))
     for i in range(0,int(h),3):
         line(P(x0+.25,0,i),P(x1-.25,0,i),(168,86,40) if (i//3)%2 else (140,70,32))
     # door slats
     for u in (x0+1,x0+2):
         line(P(u,0,0),P(u,0,h-2),(60,34,20))
    # stone frame
    for i in range(0,13):
        a=math.pi*i/12
    pts2=[P(x0-.2,0,0),P(x0-.2,0,h)]
    for i in range(1,12):
        a=math.pi*i/12
        pts2.append(P(cx-(r+.2)*math.cos(a),0,h+(r+.2)*8*math.sin(a)))
    pts2.append(P(x1+.2,0,h));pts2.append(P(x1+.2,0,0))
    for i in range(len(pts2)-1): line(pts2[i],pts2[i+1],BRK_L[0])
arch(5.0,8.0,30)
# banners on wall x=0 (y 1.5..3 and 5.. )
def banner(axis,fixed,u0,u1,z0,z1,c,cd):
    def pt(u,z): return P(fixed,u,z) if axis=='x' else P(u,fixed,z)
    poly([pt(u0,z1),pt(u1,z1),pt(u1,z0+3),pt((u0+u1)/2,z0),pt(u0,z0+3)],c)
    line(pt(u0,z1),pt(u1,z1),GOLD)
    m=pt((u0+u1)/2,(z0+z1)/2+3)
    d.ellipse([m[0]-3,m[1]-3,m[0]+3,m[1]+3],fill=GOLD)
    d.ellipse([m[0]-1,m[1]-3,m[0]+4,m[1]+3],fill=c)
banner('x',0,3.35,4.55,28,52,(80,36,120),(50,20,80))
# ---------- floor
NX,NY=12,10
for y in range(NY):
    for x in range(NX):
        c=FLOOR[(x*7+y*3+((x*y)%3))%3]
        top(x,x+1,y,y+1,0,c,FEDGE)
# foundation under the courtyard
vface('y',NY,0,NX,-16,0,BRK_D,MORT,bw=1.0)
vface('x',NX,0,NY,-16,0,[(58,52,84),(64,58,92)],MORT,bw=1.0)
# cracks/moss/pebbles
for _ in range(60):
    x=random.uniform(0,NX);y=random.uniform(0,NY)
    s=P(x,y,0)
    px(s[0],s[1],MOSS if random.random()<.5 else MOSS2)
# rune circle (magic) in centre-right floor
cx,cy=8.2,3.6
for i in range(40):
    a=2*math.pi*i/40
    p=P(cx+1.7*math.cos(a),cy+1.7*math.sin(a),0)
    px(p[0],p[1],(230,180,60) if i%2==0 else (200,150,45))
for i in range(5):
    a=2*math.pi*(i/5)-1.57;b=2*math.pi*((i+2)%5/5)-1.57
    line(P(cx+1.5*math.cos(a),cy+1.5*math.sin(a),0),P(cx+1.5*math.cos(b),cy+1.5*math.sin(b),0),(215,165,55))
# ---------- platform with stairs
PL=(0,4.0,4.2,10.0)
box(0,4,4.2,10,0,32,BRK_D,BRK,FLOOR[1],FEDGE)
# plank top
for k in range(0,6):
    y=4.2+k*(10-4.2)/6
    line(P(0,y,32),P(4,y,32),WOOD_D)
poly([P(0,4.2,32),P(4,4.2,32),P(4,10,32),P(0,10,32)],WOOD[0])
for k in range(0,6):
    y=4.2+k*(10-4.2)/6
    line(P(0,y,32),P(4,y,32),WOOD_D)
for k in range(1,5):
    x=k
    line(P(x,4.2,32),P(x,10,32),WOOD[2])
# stairs: 8 steps
STY0,STY1=6,8
for i in range(8,0,-1):
    x0=12-i-0.0; x1=13-i-0.0
    x0=max(x0,4)+0.0
    box(x0,x1,STY0,STY1,0,4*i,BRK_D,BRK,BRK_L[0],FEDGE,bh=4)
    # tread highlight
    line(P(x0,STY1,4*i),P(x1,STY1,4*i),BRK_L[1])
# trapdoor
tx0,tx1,ty0,ty1=2.0,3.6,6.2,7.8
poly([P(tx0,ty0,32),P(tx1,ty0,32),P(tx1,ty1,32),P(tx0,ty1,32)],(30,19,12))
for yy in (6.73,7.27):
    line(P(tx0,yy,32),P(tx1,yy,32),(120,80,46))
    line(P(tx0,yy+0.06,32),P(tx1,yy+0.06,32),(12,7,5))
for (p,q) in (((tx0,ty0),(tx1,ty0)),((tx1,ty0),(tx1,ty1)),((tx1,ty1),(tx0,ty1)),((tx0,ty1),(tx0,ty0))):
    line(P(p[0],p[1],32),P(q[0],q[1],32),WOOD_D)
# ---------- gallows
def post(x0,x1,y0,y1,z0,z1):
    vface('y',y1,x0,x1,z0,z1,[WOOD[1]],WOOD_D,bw=9,bh=99)
    vface('x',x1,y0,y1,z0,z1,[WOODR[0]],WOOD_D,bw=9,bh=99)
    top(x0,x1,y0,y1,z1,WOOD_L)
post(1.4,1.9,9.2,9.7,32,100)
# beam toward trapdoor along y (from 9.7 to 6.6)
top(1.4,1.9,6.6,9.7,100,WOOD_L)
vface('y',9.7,1.4,1.9,92,100,[WOOD[1]],WOOD_D,bw=9,bh=99)
vface('x',1.9,6.6,9.7,92,100,[WOODR[0]],WOOD_D,bw=9,bh=99)
# brace
line(P(1.65,9.45,70),P(1.65,8.4,98),WOOD_D);line(P(1.7,9.45,71),P(1.7,8.4,99),WOOD[2])
# noose rope
rx,ry=P(1.65,7.0,92)
tx,ty=P(1.65,7.0,66)
if not __import__('os').environ.get('NOROPE'):
    line((rx,ry),(tx,ty),(210,180,120))
    d.ellipse([tx-3,ty,tx+3,ty+7],outline=(210,180,120))
# ---------- props
def torch(wx,wy,z,axis):
    p=P(wx,wy,z)
    d.rectangle([p[0]-1,p[1],p[0],p[1]+7],fill=WOOD_D)
    poly([(p[0]-3,p[1]),(p[0]+2,p[1]),(p[0]+3,p[1]-2),(p[0]-4,p[1]-2)],(60,60,70))
    for dy,wd,c in ((-3,2,FIRE1),(-5,1,FIRE2),(-7,0,FIRE3)):
        d.rectangle([p[0]-1-wd+0,p[1]+dy-1,p[0]-1+wd,p[1]+dy+1],fill=c)
    px(p[0]-1,p[1]-8,FIRE3)
    return p
torch(3.0,0,34,'y');torch(10.0,0,34,'y');torch(0,2.3,40,'x');torch(0,9.3,56,'x')
# cauldron
def cauldron(x,y):
    p=P(x,y,0)
    cx,cy=p
    d.ellipse([cx-9,cy-12,cx+9,cy+2],fill=(20,20,28))
    d.ellipse([cx-7,cy-12,cx+7,cy-6],fill=GREEN_D)
    d.ellipse([cx-5,cy-11,cx+5,cy-8],fill=GREEN)
    for (a,b) in ((-3,-13),(2,-14),(4,-12)):
        px(cx+a,cy+b,(190,255,200));px(cx+a+1,cy+b,GREEN)
    d.rectangle([cx-8,cy+1,cx-6,cy+4],fill=(20,20,28));d.rectangle([cx+6,cy+1,cx+8,cy+4],fill=(20,20,28))
    # glow on floor
    for i in range(-14,15):
        for j in range(-4,5):
            if (i*i)/196+(j*j)/16<1 and (i+j)%2==0:
                px(cx+i,cy+3+j,(60,120,90))
    return p
pass
# barrels near right wall
def barrel(x,y):
    cx,cy=P(x,y,0)
    d.ellipse([cx-6,cy-12,cx+6,cy-7],fill=WOOD_L)
    d.rectangle([cx-6,cy-9,cx+6,cy],fill=WOOD[1])
    d.ellipse([cx-6,cy-3,cx+6,cy+3],fill=WOOD[1])
    d.rectangle([cx-6,cy-7,cx+6,cy-6],fill=(50,50,60));d.rectangle([cx-6,cy-3,cx+6,cy-2],fill=(50,50,60))
    d.ellipse([cx-6,cy-12,cx+6,cy-7],outline=WOOD_D)

# pumpkin (jack o lantern) near stair foot
def pumpkin(x,y):
    cx,cy=P(x,y,0)
    d.ellipse([cx-6,cy-9,cx+6,cy],fill=(230,110,30))
    d.ellipse([cx-3,cy-9,cx+3,cy],fill=(250,140,40))
    d.rectangle([cx-1,cy-12,cx,cy-9],fill=(60,110,50))
    for ex in (-3,2): poly([(cx+ex,cy-6),(cx+ex+2,cy-6),(cx+ex+1,cy-4)],(255,230,90))
    d.rectangle([cx-3,cy-3,cx+3,cy-2],fill=(255,230,90))
def cat(x,y):
    cx,cy=P(x,y,0)
    K=(12,10,18);K2=(34,30,50);EY=(250,220,70)
    d.ellipse([cx-6,cy-3,cx+6,cy+2],fill=(40,34,60))
    d.ellipse([cx-5,cy-10,cx+4,cy],fill=K)           # body
    d.rectangle([cx-5,cy-3,cx+4,cy],fill=K)
    d.ellipse([cx-3,cy-17,cx+3,cy-10],fill=K)       # head
    poly([(cx-3,cy-14),(cx-4,cy-19),(cx-1,cy-16)],K);poly([(cx+3,cy-14),(cx+4,cy-19),(cx+1,cy-16)],K)
    px(cx-2,cy-14,EY);px(cx+1,cy-14,EY)
    px(cx-2,cy-8,K2);px(cx-3,cy-7,K2)
    # tail curling to the right
    for tx,ty in ((5,-1),(6,-2),(7,-4),(7,-6),(6,-8),(5,-9)): px(cx+tx,cy+ty,K)
    d.line([cx-1,cy,cx-1,cy+1],fill=K2)
if ONLY in('all','cat'): cat(10.2,9.2)
# gravestone/skull candle
def candles(x,y,z=0):
    cx,cy=P(x,y,z)
    for dx,hh in ((-3,5),(0,8),(3,6)):
        d.rectangle([cx+dx-1,cy-hh,cx+dx,cy],fill=(230,224,200))
        px(cx+dx-1,cy-hh-2,FIRE1);px(cx+dx-1,cy-hh-1,FIRE2)
candles(3.2,4.9,32)
# crow on post top
cx,cy=P(1.65,9.45,102)
d.ellipse([cx-3,cy-4,cx+3,cy+1],fill=(14,14,22));poly([(cx-3,cy-3),(cx-6,cy-4),(cx-3,cy-2)],(200,160,50))
px(cx-2,cy-3,(255,255,255))
# bats
# ---------- wizard on step 3
def ell(b,fill):
    d.ellipse([min(b[0],b[2]),min(b[1],b[3]),max(b[0],b[2]),max(b[1],b[3])],fill=fill)
def wizard(px0,py0,flip=False,R=None,orb=((120,230,255),(230,255,255)),brim=None,mask=False,staff=True,point=None,back=False):
    R=R or (ROBE,ROBE_D,ROBE_L)
    ROBE_,ROBED_,ROBEL_=R
    BRIM_=brim or ROBE_
    # feet at (px0,py0)
    def Q(x,y): return (px0+(-x if flip else x),py0+y)
    robe=[(-6,0),(6,0),(4,-13),(-4,-13)]
    poly([Q(*p) for p in robe],ROBE_)
    poly([Q(*p) for p in [(1,0),(6,0),(4,-13),(1,-13)]],ROBED_)
    poly([Q(*p) for p in [(-5,0),(-3,0),(-2,-13),(-4,-13)]],ROBEL_)
    # belt
    line(Q(-5,-6),Q(5,-6),(150,150,176) if mask else GOLD)
    # sleeve/arm holding staff
    if point:
        poly([Q(*p) for p in [(4,-12),(8,-12),(9,-8),(4,-9)]],ROBED_)
    elif staff: poly([Q(*p) for p in [(4,-12),(8,-10),(8,-7),(4,-9)]],ROBED_)
    else: poly([Q(*p) for p in [(4,-12),(6,-11),(6,-3),(4,-4)]],ROBED_)
    # staff
    if point:
        hx_,hy_=Q(8,-9);tx_,ty_=hx_+point[0],hy_+point[1]
        bx_,by_=hx_-point[0]//3,hy_-point[1]//3
        line((bx_,by_),(tx_,ty_),WOOD_D);line((bx_,by_+1),(tx_,ty_+1),WOOD[0])
        ell([tx_-3,ty_-3,tx_+3,ty_+3],fill=orb[0]);ell([tx_-1,ty_-1,tx_+1,ty_+1],fill=orb[1])
    elif staff:
        line(Q(8,3),Q(8,-26),WOOD_D);line(Q(9,3),Q(9,-26),WOOD[0])
        ell([Q(6,-31)[0],Q(6,-31)[1],Q(11,-26)[0],Q(11,-26)[1]],fill=orb[0])
        ell([Q(7,-30)[0],Q(7,-30)[1],Q(9,-28)[0],Q(9,-28)[1]],fill=orb[1])
    # head
    if mask:
        poly([Q(*p) for p in [(-3,-16),(3,-16),(2,-11),(0,-9),(-2,-11)]],ROBED_)
        ell([Q(-3,-19)[0],Q(-3,-19)[1],Q(3,-13)[0],Q(3,-13)[1]],fill=(224,220,208))
        px(*Q(-2,-17),(10,6,12));px(*Q(2,-17),(10,6,12));px(*Q(-1,-17),(255,50,40));px(*Q(1,-17),(255,50,40))
        px(*Q(0,-14),(70,60,70));px(*Q(-1,-14),(70,60,70))
    elif back:
        ell([Q(-3,-19)[0],Q(-3,-19)[1],Q(3,-13)[0],Q(3,-13)[1]],fill=BEARD)
        poly([Q(*p) for p in [(-3,-16),(3,-16),(3,-9),(0,-7),(-3,-9)]],BEARD)
        poly([Q(*p) for p in [(0,-16),(3,-16),(3,-9),(0,-7)]],BEARD_D)
    else:
        ell([Q(-3,-19)[0],Q(-3,-19)[1],Q(3,-13)[0],Q(3,-13)[1]],fill=SKIN)
        poly([Q(*p) for p in [(-3,-16),(3,-16),(2,-9),(0,-7),(-2,-9)]],BEARD)
        poly([Q(*p) for p in [(0,-15),(3,-16),(2,-9),(0,-7)]],BEARD_D)
        px(*Q(-1,-17),(20,20,40));px(*Q(1,-17),(20,20,40))
    # hat brim + cone
    poly([Q(*p) for p in [(-8,-19),(8,-19),(6,-21),(-6,-21)]],ROBED_)
    poly([Q(*p) for p in [(-5,-20),(5,-20),(2,-30),(-2,-37),(-1,-30)]],ROBE_)
    poly([Q(*p) for p in [(1,-20),(5,-20),(2,-30),(0,-32)]],ROBED_)
    poly([Q(*p) for p in [(-5,-22),(5,-22),(5,-20),(-5,-20)]],BRIM_)
    px(*Q(0,-24),(200,40,50) if mask else GOLD);px(*Q(1,-27),(200,40,50) if mask else GOLD)
    # shadow
shx,shy=P(9.5,7,12)
if ONLY=="all": d.ellipse([shx-7,shy-2,shx+7,shy+2],fill=(40,34,60))
if ONLY in('all','hang'): wizard(shx,shy-1,staff=False)

def wizard_side(px0,py0,frame=0):
    # profile view facing screen-left. frame 0 stand, 1 stride A (front foot raised), 2 stride B (push off)
    R=(ROBE,ROBE_D,ROBE_L)
    def Q(x,y): return (px0-x,py0+y)   # x>0 = forward (left on screen)
    sw=(2,-3,2)[frame]  # arm swing
    # boots
    BT=(34,24,40)
    if frame==0:
        poly([Q(*p) for p in [(0,0),(5,0),(5,2),(0,2)]],BT); poly([Q(*p) for p in [(-5,0),(-1,0),(-1,2),(-5,2)]],BT)
    elif frame==1:
        poly([Q(*p) for p in [(3,-2),(8,-2),(8,0),(3,0)]],BT); poly([Q(*p) for p in [(-6,0),(-2,0),(-2,2),(-6,2)]],BT)
    else:
        poly([Q(*p) for p in [(1,0),(6,0),(6,2),(1,2)]],BT); poly([Q(*p) for p in [(-7,-1),(-3,-1),(-3,1),(-7,1)]],BT)
    lean=(0,1,0)[frame]
    hem=[(-5,0),(5+lean*2,0)] if frame!=1 else [(-5,0),(6,-2)]
    robe=[hem[0],hem[1],(3+lean,-13),(-3+lean,-13)]
    poly([Q(*p) for p in robe],R[0])
    poly([Q(*p) for p in [(-5,0),(0,0),(0,-13),(-3+lean,-13)]],R[1])
    poly([Q(*p) for p in [(3,0),(5,0),(3+lean,-13),(2+lean,-13)]],R[2])
    line(Q(-4,-6),Q(4,-6),GOLD)
    # arm
    poly([Q(*p) for p in [(-1+lean,-12),(2+lean,-12),(2+sw,-5),(-1+sw,-5)]],R[1])
    px(*Q(1+sw,-4),SKIN);px(*Q(1+sw,-3),SKIN)
    # head profile
    ell([Q(-1+lean,-19)[0],Q(-1+lean,-19)[1],Q(4+lean,-13)[0],Q(4+lean,-13)[1]],fill=SKIN)
    px(*Q(5+lean,-16),SKIN);px(*Q(2+lean,-17),(20,20,40))
    poly([Q(*p) for p in [(-1+lean,-15),(4+lean,-14),(4+lean,-8),(2+lean,-6),(0+lean,-9)]],BEARD)
    poly([Q(*p) for p in [(-1+lean,-15),(1+lean,-14),(1+lean,-8),(0+lean,-9)]],BEARD_D)
    # hat (tip bends back)
    poly([Q(*p) for p in [(-8,-19),(8,-19),(6,-21),(-6,-21)]],R[1])
    poly([Q(*p) for p in [(-5,-20),(5,-20),(0,-30),(-6,-36),(-3,-30)]],R[0])
    poly([Q(*p) for p in [(0,-20),(5,-20),(1,-30),(-1,-30)]],R[1])
    poly([Q(*p) for p in [(-5,-22),(5,-22),(5,-20),(-5,-20)]],R[0])
    px(*Q(0,-24),GOLD);px(*Q(-2,-27),GOLD)
if ONLY=='hk': wizard(shx,shy-1,staff=False,back=True)
if ONLY=='hs': wizard_side(shx,shy-1,0)
if ONLY=='ha': wizard_side(shx,shy-1,1)
if ONLY=='hb': wizard_side(shx,shy-1,2)

def noose(px0,py0):
    RP=(238,187,68);RD=(34,17,34)
    def Q(x,y): return (px0+x,py0+y)
    # loop around the neck (in front of the beard)
    for dx in range(-4,5):
        yy=-13+(1 if abs(dx)<3 else 0)
        px(*Q(dx,yy),RP);px(*Q(dx,yy+1),RD)
    # knot
    for (a,b) in ((4,-15),(5,-15),(4,-14),(5,-14),(4,-13),(5,-13)): px(*Q(a,b),RD if b==-13 else RP)
    # slack tail leaving the knot and curling up beside the hat
    pts=[(5,-16),(6,-18),(7,-20),(7,-22),(6,-24),(6,-26),(7,-28),(7,-30),(6,-32)]
    for i in range(len(pts)-1):
        line(Q(*pts[i]),Q(*pts[i+1]),RP)
        px(*Q(pts[i][0]-1,pts[i][1]),RD)
if ONLY=='hn':
    wizard(shx,shy-1,staff=False);noose(shx,shy-1)
# ---------- warm torch light (ordered dither)
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def warm(c):
    return (min(255,int(c[0]*1.25+22)),min(255,int(c[1]*1.05+8)),int(c[2]*0.8))
pix=img.load()
WARMSET=set(BRK+BRK_D+BRK_L+FLOOR+[MORT,FEDGE,(58,52,84),(64,58,92)])
lights=[P(3.0,0,34),P(10.0,0,34),P(0,2.3,40),P(0,9.3,56),P(8.2,3.6,0)]
for (lx,ly) in lights[:4]:
    for y in range(int(ly)-26,int(ly)+26):
        for x in range(int(lx)-30,int(lx)+30):
            if 0<=x<SW and 0<=y<H:
                dd=math.hypot((x-lx)/1.3,(y-ly))
                if dd<26 and BAY[y%4][x%4]/16< (1-dd/26)*0.9 and pix[x,y] in WARMSET:
                    pix[x,y]=warm(pix[x,y])
# ---------- foreground: guard wizards, armor
def guard(wx,wy,flip,R,orb,brim,point=None):
    gx,gy=P(wx,wy,0)
    d.ellipse([gx-7,gy-2,gx+7,gy+2],fill=(40,34,60))
    wizard(gx,gy-1,flip,R,orb,brim,mask=True,point=point)
if ONLY in('all','gl','glp'): guard(4.2,0.5,True,((34, 30, 46), (14, 12, 22), (64, 58, 84)),((255,70,60),(255,190,170)),(8,6,12),point=(-12,8) if ONLY=='glp' else None)
if ONLY in('all','gr','grp'): guard(8.8,0.5,False,((34, 30, 46), (14, 12, 22), (64, 58, 84)),((110,255,120),(220,255,225)),(8,6,12),point=(-12,8) if ONLY=='grp' else None)
def armor(wx,wy,sc=0.82):
    ax,ay=P(wx,wy,0)
    ST=(160,166,188);SD=ST;SL=ST;RED=(176,40,52);GD=(240,192,64)
    d.ellipse([ax-8,ay-2,ax+8,ay+2],fill=(40,34,60))
    def S(v): return round(v*sc)
    def Qa(x,y): return (ax+S(x),ay+S(y))
    def R_(x0,y0,x1,y1,c):
        a=Qa(x0,y0);b=Qa(x1,y1)
        d.rectangle([min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])],fill=c)
    poly([Qa(-7,1),Qa(7,1),Qa(6,-2),Qa(-6,-2)],ST)
    R_(-4,-2,-1,-10,SD);R_(1,-2,4,-10,SD)
    poly([Qa(-6,-11),Qa(6,-11),Qa(5,-13),Qa(-5,-13)],SD)
    poly([Qa(-6,-24),Qa(6,-24),Qa(5,-12),Qa(-5,-12)],ST)
    poly([Qa(1,-24),Qa(6,-24),Qa(5,-12),Qa(1,-12)],SD)
    poly([Qa(-5,-23),Qa(-2,-23),Qa(-2,-14),Qa(-4,-14)],SL)
    for sx in (-8,6):
        c0=Qa(sx,-27);c1=Qa(sx+3,-21)
        d.ellipse([c0[0],c0[1],max(c1[0],c0[0]+1),max(c1[1],c0[1]+1)],fill=ST)
    d.line([ax,ay-1,ax,ay+S(-21)],fill=(40,34,60));d.line([ax+1,ay-1,ax+1,ay+S(-21)],fill=(40,34,60))
    d.line([ax+S(-4),ay+S(-21),ax+S(5),ay+S(-21)],fill=GD)
    d.line([ax,ay+S(-23),ax+1,ay+S(-23)],fill=GD)
    R_(-2,-20,-1,-18,SD);R_(2,-20,3,-18,SD)
    c0=Qa(-4,-34);c1=Qa(4,-24)
    d.ellipse([c0[0],c0[1],c1[0],c1[1]],fill=ST)
    R_(-3,-30,3,-29,(16,14,28))
    poly([Qa(0,-34),Qa(-3,-39),Qa(2,-39),Qa(5,-35)],RED)
if ONLY in('all','armor'): armor(4.9,9.3)
# bottom strip: the secret word
d.rectangle([0,168,SW-1,H-1],fill=(40,30,86))
#for i in range(0,SW,8): d.line([(i,168),(i+3,168)],fill=(70,52,130))
# ---------- panel
img.paste((38,24,16),(SW,0,W,H))
d.rectangle([SW,0,SW+3,H],fill=(86,56,30))
# font from Hangman project
import re
fd=open('/home/claude/txh/src/data.inc').read()
a=fd.index('D_FONT');b=fd.index('D_',a+5)
FONT=[int(x) for x in re.findall(r'\d+',fd[a+6:b])]
def text(x,y,s,c,sc=1):
    for ch in s:
        o=(ord(ch)-32)*8
        if 0<=o<len(FONT)-7:
            for r in range(8):
                bits=FONT[o+r]
                for cbit in range(8):
                    if bits&(0x80>>cbit):
                        for dx in range(sc):
                            for dy in range(sc): px(x+cbit*sc+dx,y+r*sc+dy,c)
        x+=8*sc
text(SW+8,6,'WIZARDS',(180,120,240));text(SW+12,15,'HANGMAN',GOLD)
d.line([(SW+6,26),(W-4,26)],fill=(120,80,170))
text(SW+6,32,'LEVEL 3',(200,190,220));text(SW+6,41,'HARD',(255,255,255))
text(SW+6,56,'GUESSES',(200,190,220))
for i in range(8):
    c=(150,90,220) if i<5 else (70,48,90)
    d.ellipse([SW+6+i*9,66,SW+12+i*9,72],fill=c)
text(SW+6,80,'MISSED',(200,190,220));text(SW+6,89,'X Q E',(255,110,110))
d.rectangle([SW+6,100,W-6,102],fill=(86,56,30))
letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
used={'O':'g','R':'g','F':'g','X':'r','Q':'r','E':'r'}
for i,ch in enumerate(letters):
    r,c=divmod(i,5)
    col=(240,240,255)
    if ch in used: col=(80,200,110) if used[ch]=='g' else (110,64,64)
    text(SW+8+c*14,108+r*13,ch,col)
pre='mock' if ONLY=='all' else 'only_'+ONLY
img.save(pre+'_1x.png'); img.resize((W*4,H*4),Image.NEAREST).save(pre+'_4x.png')
# ---------- stats
cols=set(img.getdata());print('colours',len(cols))
from collections import Counter
mx=0;over=0;tiles={}
for ty in range(24):
    for tx in range(22):  # scene only
        t=img.crop((tx*8,ty*8,tx*8+8,ty*8+8));
        cs=set(t.getdata());mx=max(mx,len(cs));over+=len(cs)>8
        tiles[t.tobytes()]=1
print('scene tiles 176x192 -> 528 cells; unique',len(tiles),'max colours/tile',mx,'tiles >8 colours',over)
