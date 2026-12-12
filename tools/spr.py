import os as _o
ART=_o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))),'art')
import numpy as np
from PIL import Image
M=ART+'/'
b=np.array(Image.open(M+'only_none_1x.png').convert('RGB')).astype(float)
rng=np.random.default_rng(3)
def kmeans(px,k,it=20):
    u=np.unique(px,axis=0)
    if len(u)<=k:
        c=np.zeros((k,3));c[:len(u)]=u;c[len(u):]=u[0];return c
    # farthest-first init for stability
    c=[px.mean(0)]
    for _ in range(k-1):
        d=np.min([((px-x)**2).sum(1) for x in c],axis=0);c.append(px[d.argmax()])
    c=np.array(c)
    for _ in range(it):
        a=((px[:,None]-c[None])**2).sum(2).argmin(1)
        for j in range(k):
            if (a==j).any(): c[j]=px[a==j].mean(0)
    return c
chars={}
for c in ('hang','hs','ha','hb','hn','hk','gl','gr','armor','cat','glp','grp'):
    a=np.array(Image.open(M+'only_%s_1x.png'%c).convert('RGB')).astype(float)
    m=(np.abs(a-b).sum(2)>0);m[:,176:]=False
    ys,xs=np.where(m);chars[c]=(a,m,xs.min(),ys.min(),xs.max(),ys.max())
groups={'hang':5,'gl':6,'gr':6,'armor':7,'cat':7,'glp':6,'grp':6,'hs':5,'ha':5,'hb':5,'hn':5,'hk':5}
gpal={}
for g,members in ((5,['hang','hs','ha','hb','hn','hk']),(6,['gl','gr']),(7,['armor','cat'])):
    px=np.concatenate([chars[c][0][chars[c][1]] for c in members])
    cen=kmeans(px,7);cen=np.clip(np.round(cen/17),0,15)*17
    P=np.zeros((8,3));P[1:]=cen;gpal[g]=P
np.save('build/spal.npy',np.array([gpal[5],gpal[6],gpal[7]]))
planes=[bytearray(),bytearray(),bytearray()];sat=bytearray();ents=[];nspr=0;recon=np.zeros((192,256,4),np.uint8)
info=[]
HC=None
for c in ('hang','hs','ha','hb','hn','hk','gl','gr','armor','cat','glp','grp'):
    a,m,x0,y0,x1,y1=chars[c];g=groups[c];P=gpal[g]
    idx=np.zeros((192,256),int)
    ys,xs=np.where(m)
    d=((a[ys,xs][:,None]-P[None,1:])**2).sum(2);idx[ys,xs]=d.argmin(1)+1
    grid=[(cy,cx) for cy in range(y0,y1+1,16) for cx in range(x0,x1+1,16)]
    if c in('hs','ha','hb','hn','hk'):
        grid=HC
        cov=np.zeros((192,256),bool)
        for (cy,cx) in HC: cov[cy:cy+16,cx:cx+16]=True
        print(c,'pixels outside hang cells',int((m&~cov).sum()))
    for (cy,cx) in grid:
        if True:
            cell=np.zeros((16,16),int);sub=idx[cy:cy+16,cx:cx+16];cell[:sub.shape[0],:sub.shape[1]]=sub
            if not cell.any() and c not in('hs','ha','hb','hn','hk'):continue
            for bit in range(3):
                for q in ((0,0),(8,0),(0,8),(8,8)):  # TL, BL, TR, BR
                    for r in range(8):
                        v=0
                        for x in range(8): v=(v<<1)|((cell[q[0]+r,q[1]+x]>>bit)&1)
                        planes[bit].append(v)
            ents.append((c,bytes([cy-1,cx,nspr*4,g<<1])));info.append((c,cx,cy,g));nspr+=1
            if c=='hang': HC=[(i[2],i[1]) for i in info if i[0]=='hang']
            ty,tx=cy,cx
            for yy in range(16):
                for xx in range(16):
                    if cell[yy,xx] and ty+yy<192 and tx+xx<256: recon[ty+yy,tx+xx,:3]=P[cell[yy,xx]];recon[ty+yy,tx+xx,3]=255
# bolt patterns (diamonds) in the guard group: red and green colour indices
def nearest(P,col): return int(((P[1:]-np.array(col))**2).sum(1).argmin())+1
ri=nearest(gpal[6],(255,70,60));gi=nearest(gpal[6],(110,255,120))
print('bolt idx',ri,gi,gpal[6][ri],gpal[6][gi])
for ci in (ri,gi):
    cell=np.zeros((16,16),int)
    for yy in range(16):
        for xx in range(16):
            if abs(xx-7.5)+abs(yy-7.5)<=6: cell[yy,xx]=ci
    for bit in range(3):
        for q in ((0,0),(8,0),(0,8),(8,8)):
            for r in range(8):
                v=0
                for x in range(8): v=(v<<1)|((cell[q[0]+r,q[1]+x]>>bit)&1)
                planes[bit].append(v)
BOLTR=nspr*4;BOLTG=nspr*4+4;nspr+=2
si=nearest(gpal[5],(40,34,60));print('shadow idx',si,gpal[5][si])
cell=np.zeros((16,16),int)
for yy in range(16):
    for xx in range(16):
        if ((xx-7.5)/7.5)**2+((yy-8)/2.6)**2<=1: cell[yy,xx]=si
for bit in range(3):
    for q in ((0,0),(8,0),(0,8),(8,8)):
        for r in range(8):
            v=0
            for x in range(8): v=(v<<1)|((cell[q[0]+r,q[1]+x]>>bit)&1)
            planes[bit].append(v)
SHAD=nspr*4;nspr+=1
def push(cell):
    global nspr
    for bit in range(3):
        for q in ((0,0),(8,0),(0,8),(8,8)):
            for r in range(8):
                v=0
                for x in range(8): v=(v<<1)|((cell[q[0]+r,q[1]+x]>>bit)&1)
                planes[bit].append(v)
    n=nspr*4;nspr+=1;return n
di=nearest(gpal[6],(14,12,22));d2=nearest(gpal[6],(34,30,46))
print('smoke idx dark',di,gpal[6][di],'mid',d2,gpal[6][d2],'green',gi,gpal[6][gi])
rs=np.random.default_rng(5)
def puff(main,spk,rad):
    c=np.zeros((16,16),int)
    for yy in range(16):
        for xx in range(16):
            dd=((xx-7.5)**2+(yy-7.5)**2)**0.5+rs.uniform(-1.2,1.2)
            if dd<=rad: c[yy,xx]=main if rs.random()>0.22 else spk
    return c
SMKA=push(puff(di,gi,7)); SMKB=push(puff(gi,di,6))
def holecell(cx,cy):
    c=np.zeros((16,16),int)
    for yy in range(16):
        for xx in range(16):
            X=cx+xx;Y=cy+yy
            if abs(X-46)/13.0+abs(Y-77.5)/6.7<=1: c[yy,xx]=di
    return c
HOLEL=push(holecell(34,71));HOLER=push(holecell(50,71))
from PIL import Image as _I,ImageDraw as _D
def batcell(up):
    im=_I.new('L',(16,16),0);dr=_D.Draw(im)
    if up:
        wl=[(7,9),(0,3),(2,8),(4,7),(6,10)]
    else:
        wl=[(7,9),(0,12),(3,9),(5,11),(7,10)]
    wr=[(15-x,y) for x,y in wl]
    dr.polygon(wl,fill=1);dr.polygon(wr,fill=1)
    dr.rectangle([7,7,8,11],fill=1);dr.point([(6,6),(9,6)],fill=1)
    return (np.array(im)>0).astype(int)*di
BATA=push(batcell(True));BATB=push(batcell(False))

# win-celebration sparkles (3 patterns): gold star, small gold star (twinkle), silver cross
def sparkcell(kind,col):
    c=np.zeros((16,16),int)
    for yy in range(16):
        for xx in range(16):
            dx=abs(xx-7.5);dy=abs(yy-7.5)
            if kind==0: on=(dx<=0.5 and dy<=7.5) or (dy<=0.5 and dx<=7.5) or (dx<=1.5 and dy<=1.5)
            elif kind==1: on=(dx<=0.5 and dy<=4.5) or (dy<=0.5 and dx<=4.5) or (dx<=1.5 and dy<=1.5)
            else: on=(abs(dx-dy)<=0.6 and dx<=5.5) or (dx<=0.5 and dy<=2.5) or (dy<=0.5 and dx<=2.5)
            if on: c[yy,xx]=col
    return c
gold=nearest(gpal[5],(255,204,68)); silv=nearest(gpal[7],(230,230,255))
print('gold idx',gold,gpal[5][gold],'silver idx',silv,gpal[7][silv])
SPKG=push(sparkcell(0,gold)); SPKB=push(sparkcell(1,gold)); SPKS=push(sparkcell(2,silv))
def E(c): return [e for cc,e in ents if cc==c]
hang=E('hang')
N=max(len(E('glp')),len(E('grp')),len(E('gl')),len(E('gr')))
HID=bytes([0xC8,0,0,0])
def pad(l): return b''.join(l)+HID*(N-len(l))
GLI=pad(E('gl'));GLP=pad(E('glp'));GRI=pad(E('gr'));GRP=pad(E('grp'))
for e in hang: sat+=e
for k in range(3): sat+=bytes([0xC8,0,BOLTR,12])
sat+=bytes([0xC8,0,SHAD,10])
for k in range(3): sat+=bytes([0xC8,0,SMKA,12])
sat+=bytes([0xC8,0,HOLEL,12,0xC8,0,HOLER,12])
for e in E('armor'): sat+=e
for e in E('cat'): sat+=e
GLOFF=len(sat);sat+=GLI;GROFF=len(sat);sat+=GRI
sat+=bytes([0xD0,0,0,0])
print('N',N,'entries',len(sat)//4)
print('sprites',nspr,info)
def db(name,bb):
    o=name+'\n'
    for i in range(0,len(bb),16): o+='       BYTE '+','.join('>%02X'%x for x in bb[i:i+16])+'\n'
    return o
open('src/spr.inc','w').write(db('D_SP0',planes[0])+db('D_SP1',planes[1])+db('D_SP2',planes[2])+db('D_SAT',sat)+db('D_GLI',GLI)+db('D_GLP',GLP)+db('D_GRI',GRI)+db('D_GRP',GRP))
open('build/spr_meta.txt','w').write('%d %d %d %d %d'%(nspr,len(sat),BOLTR,BOLTG,SHAD)+' %d %d %d'%(N*4,GLOFF,GROFF)+' %d %d %d %d'%(SMKA,SMKB,HOLEL,HOLER))
Image.fromarray(recon).save('build/spr_recon.png')

open('src/spr_equ.inc','w').write("SPLEN  EQU  %d\nSATLEN EQU  %d\nBOLTR  EQU  %d\nBOLTG  EQU  %d\nSHADN  EQU  %d\nGBLK   EQU  %d\nGLOFF  EQU  >0700+%d\nGROFF  EQU  >0700+%d\nSMKA   EQU  %d\nSMKB   EQU  %d\nHOLEL  EQU  %d\nHOLER  EQU  %d\n"%(nspr*32,len(sat),BOLTR,BOLTG,SHAD,N*4,GLOFF,GROFF,SMKA,SMKB,HOLEL,HOLER))
open('src/spr_equ.inc','a').write('BATA   EQU  %d\nBATB   EQU  %d\n'%(BATA,BATB))
open('src/spr_equ.inc','a').write('SPKG   EQU  %d\nSPKB   EQU  %d\nSPKS   EQU  %d\n'%(SPKG,SPKB,SPKS))
