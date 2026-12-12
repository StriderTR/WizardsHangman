import os as _o
ART=_o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))),'art')
import sys,numpy as np
sys.path.insert(0,ART)
from ecmfit import fit
from PIL import Image
SRC=ART+'/only_none_1x.png'
TW,TH=22,24
out,G,a,idx,err=fit(SRC,0,0,TW,TH,ngroups=5,seed=int(__import__("os").environ.get("SEED","1")))
print('fit mean err',err.mean())
n=TW*TH
# unique patterns with flips
def variants(p):
    t=p.reshape(8,8)
    return [(t,0),(t[:,::-1],1),(t[::-1],2),(t[::-1,::-1],3)]
pats={};order=[];assign=[None]*n
for i in range(n):
    best=None
    for v,f in variants(idx[i]):
        k=v.tobytes()
        if k in pats: best=(pats[k],f);break
    if best is None:
        k=idx[i].tobytes();pats[k]=len(order);order.append(idx[i].copy());best=(pats[k],0)
    assign[i]=best
print('unique',len(order))
P=len(order);LIM=int(__import__("os").environ.get("LIM","255"))
cnt=np.zeros(P)
for pi,f in assign: cnt[pi]+=1
Ord=np.array(order)
grp=np.zeros(P,int)
for i in range(n): grp[assign[i][0]]=a[i]
Gd=[((g[:,None,:]-g[None,:,:])**2).sum(2)**0.5/20.0 for g in G]; Gd=[x**2 for x in Gd]
def flipv(t,f):
    t=t.reshape(8,8)
    if f&1:t=t[:,::-1]
    if f&2:t=t[::-1]
    return t.reshape(64)
V=np.array([[flipv(Ord[q],f) for f in range(4)] for q in range(P)])  # P,4,64
U=np.zeros((P,len(G)))
for i in range(n): U[assign[i][0],a[i]]+=1
C=np.zeros((P,P));F=np.zeros((P,P),int)
for p in range(P):
    ct=np.zeros((P,4))
    for g in range(len(G)):
        if U[p,g]==0: continue
        ct+=U[p,g]*Gd[g][Ord[p][None,None,:],V].sum(2)
    ct/=U[p].sum()
    C[p]=ct.min(1);F[p]=ct.argmin(1)
np.fill_diagonal(C,1e18)
EDGEIMP=float(__import__('os').environ.get('EDGEIMP','1'))*1.0
BOX=[(32,68,64,86),(14,0,34,90),(126,10,154,38),(118,50,148,104),(52,28,70,44),(94,36,112,52),(150,64,168,82),(0,38,12,56),(42,30,56,58),(100,105,140,130),(60,58,72,72)]
imp=np.ones(P)
for p in range(P):
    if len(np.unique(Ord[p]))<=2: imp[p]=1000
for i in range(n):
    ty,tx=divmod(i,TW);x0,y0=tx*8,ty*8
    for (bx0,by0,bx1,by1) in BOX:
        if x0<bx1 and x0+8>bx0 and y0<by1 and y0+8>by0: imp[assign[i][0]]=12

SRCI=np.array(Image.open(SRC).convert('RGB')).astype(int)
for i in range(n):
    ty,tx=divmod(i,TW);x0,y0=tx*8,ty*8
    if y0<100 or y0>=170: continue
    t=SRCI[y0:y0+8,x0:x0+8]
    k=(np.abs(t-np.array((17,17,34))).sum(2)<6).sum()
    if 0<k<64: imp[assign[i][0]]=max(imp[assign[i][0]],EDGEIMP) if imp[assign[i][0]]<1000 else imp[assign[i][0]]
alive=np.ones(P,bool);remap={}
while alive.sum()>LIM:
    M=np.where(alive[None,:],C,1e18)
    m=M.min(1);q=M.argmin(1)
    w=np.where(alive,m*cnt*imp,1e18)
    p=int(w.argmin());qq=int(q[p])
    alive[p]=False;remap[p]=(qq,int(F[p,qq]));cnt[qq]+=cnt[p]
def res(p):
    f=0
    while p in remap:
        q,g=remap[p];f^=g;p=q
    return p,f
newid={int(p):k for k,p in enumerate(np.where(alive)[0])}
names=np.zeros(n,int);attr=np.zeros(n,int);recon=np.zeros((TH*8,TW*8,3),np.uint8)
for i in range(n):
    p,f=assign[i];b,g=res(p);f^=g
    names[i]=newid[b];attr[i]=(a[i]<<1)|((f&1)<<6)|((f&2)<<4)
    t=flipv(Ord[b],f);ty,tx=divmod(i,TW)
    recon[ty*8:ty*8+8,tx*8:tx*8+8]=G[a[i]][t].reshape(8,8,3).astype(np.uint8)
orig=np.array(Image.open(SRC).convert('RGB'))[:TH*8,:TW*8].astype(float)
panel=np.array(Image.open(SRC).convert('RGB'))[100,230].astype(float)
best=min(((np.linalg.norm(g[k]-panel),j,k) for j,g in enumerate(G) for k in range(8)));print('panel',panel,best)

# ---- text group: reuse the navy strip palette group; free entries become white + panel brown
import sys as _s;_s.path.insert(0,ART);import mkart
import itertools as _it
T1=np.array((26,20,70.));T2=np.array((250,235,170.));T3=np.array((70,45,40.))
_bc=None
for _g in range(len(G)):
    for _s_,_f_,_p_ in _it.product(range(8),repeat=3):
        if _f_ in (_s_,_p_): continue
        c=np.abs(G[_g][_s_]-T1).sum()+np.abs(G[_g][_f_]-T2).sum()+np.abs(G[_g][_p_]-T3).sum()+(40 if _s_==_p_ else 0)
        if _bc is None or c<_bc[0]: _bc=(c,_g,_s_,_f_,_p_)
_,TG,NAVY,WHT,BRN=_bc
assert (TG,WHT,BRN)==(4,2,0),(TG,WHT,BRN)
print('text group',TG,'strip bg',G[TG][NAVY],'fg',G[TG][WHT],'panel bg',G[TG][BRN])
best=(0,TG,BRN)
NP=len(newid);assert NP<=177,NP
POOL=190;LET0=222;PQ=248;PEX=249;PDOT=250;PDASH=251;PSL=252;PUL=253;PNAV=254
def _pat(rows,fg,bg):
    t=np.full((8,8),bg)
    for r in range(8):
        for x in range(8):
            if rows[r]&(0x80>>x): t[r,x]=fg
    return t
extra={}
for i,ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'): extra[LET0+i]=_pat(mkart.font8(ch),WHT,BRN)
for k,ch in zip((PQ,PEX,PDOT,PDASH),'?!.-'): extra[k]=_pat(mkart.font8(ch),WHT,BRN)
extra[PUL]=_pat([0,0,0,0,0,0x3F,0x3F,0x3F],WHT,NAVY)
extra[PSL]=_pat([0,0,0,0,0,0xFC,0xFC,0xFC],WHT,NAVY)
extra[PNAV]=np.full((8,8),NAVY)

# ---- castle-tower panel + strip caps: warm brick tiles from the existing palette (no new colours)
import random as _rnd
_R=_rnd.Random(11)
ROLE={'SKY':(26,20,70),'LT':(176,96,40),'MD':(136,68,34),'DK':(104,60,34),'MORT':(64,48,34),'SHD':(17,17,17),'STONE':(125,125,160),'HI':(170,150,120)}
_bestc=None
for _g in range(len(G)):
    _m={r:int(np.argmin([np.abs(G[_g][k]-np.array(c)).sum() for k in range(8)])) for r,c in ROLE.items()}
    _c=sum(np.abs(G[_g][_m[r]]-np.array(c)).sum() for r,c in ROLE.items())
    if _bestc is None or _c<_bestc[0]: _bestc=(_c,_g,_m)
_,BG,BM=_bestc
print('brick group',BG,{r:tuple(int(x) for x in G[BG][k]) for r,k in BM.items()})
PB0,PB1,PB2,PB3,PSA,PSB,PSLIT,PMER,PBASE,PAPOS=range(180,190)
def _brick(var,cap=None,inner=False,slit=False,base=False):
    t=np.full((8,8),BM['MD'])
    R=_rnd.Random(100+var)
    for c in (0,1):
        y0=c*4;jx=0 if c==0 else 4
        for h in (0,1):
            x0=0 if (h==0) else 4
        tone=R.randrange(3)
        sh=[('LT','MD','DK'),('MD','MD','DK'),('LT','LT','MD')][tone]
        for r in range(3):
            for x in range(8): t[y0+r,x]=BM[sh[r]]
        t[y0+3,:]=BM['MORT']
        for r in range(3): t[y0+r,jx]=BM['MORT']
        for _ in range(3):
            t[y0+R.randrange(3),R.randrange(8)]=BM[R.choice(('LT','MD','DK'))]
        for r in range(3): t[y0+r,jx]=BM['MORT']
    if cap: t[0,:]=BM['STONE']; t[1,:]=np.where(R.random()<2,BM['HI'],0)
    if base:
        t[0,:]=BM['STONE'];t[1,:]=BM['HI'];t[7,:]=BM['SHD']
    if inner: t[:,7]=BM['SHD'];t[:,6]=np.where(t[:,6]==BM['MORT'],BM['MORT'],BM['DK'])
    if slit:
        t[:,1:7]=BM['STONE'];t[:,1]=BM['HI']
        t[1:7,3]=BM['SHD'];t[1:7,4]=BM['SHD'];t[:,7]=BM['SHD']
    return t
for _k,_v in zip((PB0,PB1,PB2,PB3),range(4)): extra[_k]=_brick(_v)
extra[PSA]=_brick(5,inner=True);extra[PSB]=_brick(6,inner=True)
extra[PSLIT]=_brick(7,slit=True)
extra[PMER]=_brick(8,cap=True);extra[PBASE]=_brick(9,base=True)
extra[PAPOS]=_pat(mkart.font8("'"),WHT,BRN)
PPL,PEQ,P7=177,178,179
for _k,_ch in zip((PPL,PEQ,P7),'+=7'): extra[_k]=_pat(mkart.font8(_ch),WHT,BRN)
for k in range(POOL,POOL+32): extra[k]=np.full((8,8),NAVY)
# big letters: 26 x (3 planes x 32 bytes), tile order TL,TR,BL,BR, 8 bytes each
big=bytearray()
for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    r8=mkart.font8(ch);px=np.full((16,16),NAVY)
    for y in range(8):
        for x in range(8):
            if r8[y]&(0x80>>x): px[2*y:2*y+2,2*x:2*x+2]=WHT
    tiles=[px[0:8,0:8],px[0:8,8:16],px[8:16,0:8],px[8:16,8:16]]
    for b in range(3):
        for t in tiles:
            for r in range(8):
                v=0
                for x in range(8): v=(v<<1)|((int(t[r,x])>>b)&1)
                big.append(v)
e=np.sqrt(((recon-orig)**2).sum(2));print('final mean err',e.mean(),'>60:',(e>60).sum(),'patterns',len(newid))
Image.fromarray(recon).save('build/recon_1x.png')
Image.fromarray(recon).resize((1024,768),Image.NEAREST).save('build/recon_4x.png')
cmp=Image.new('RGB',(1024,768*2//2+0));
# tile pattern planes
pl=[bytearray(),bytearray(),bytearray()]
inv={k:p for p,k in newid.items()}
for k in range(256):
    if k==255: t=np.full((8,8),best[2])
    elif k in extra: t=extra[k]
    elif k in inv:
        t=Ord[inv[k]].reshape(8,8)
    else: t=np.zeros((8,8),int)
    for r in range(8):
        for b in range(3):
            v=0
            for x in range(8): v=(v<<1)|((int(t[r,x])>>b)&1)
            pl[b].append(v)
pal=bytearray()
SP=np.load('build/spal.npy')
for g in list(G)+list(SP):
    for c in g:
        r,gg,bb=[int(round(x/17)) for x in c]
        pal+=bytes([r,(gg<<4)|bb])
# tile-only palette entries (index 0 of the sprite groups) = coloured text backgrounds: indigo, teal, purple
for _e,(_r,_g2,_b2) in ((40,(2,3,6)),(48,(1,5,4)),(56,(4,2,6))):
    pal[2*_e]=_r;pal[2*_e+1]=(_g2<<4)|_b2
def db(name,b):
    o=name+'\n'
    for i in range(0,len(b),16):
        o+='       BYTE '+','.join('>%02X'%x for x in b[i:i+16])+'\n'
    return o
open('src/data.inc','w').write(db('D_NAM',bytes(names.astype(np.uint8)))+db('D_ATT',bytes(attr.astype(np.uint8)))+db('D_PL0',pl[0])+db('D_PL1',pl[1])+db('D_PL2',pl[2])+db('D_PAL',pal))
full=np.zeros((24,32),int);fa=np.zeros((24,32),int)
full[:,:22]=names.reshape(24,22);fa[:,:22]=attr.reshape(24,22)
full[:,22:]=255;fa[:,22:]=best[1]<<1
full[21:24,:22]=PNAV;fa[21:24,:22]=TG<<1
def _put(y,x,tile,fx=0,fy=0):
    full[y,x]=tile;fa[y,x]=(BG<<1)|(0x40 if fx else 0)|(0x20 if fy else 0)
_RR=_rnd.Random(7)
for y in range(1,24):
    for x in (22,31):
        t=_RR.choice((PSA,PSB))
        if y==23: continue
        if (x==22 and y in (5,15)) or (x==31 and y in (9,19)): t=PSLIT
        _put(y,x,t,fx=(x==31),fy=_RR.random()<0.5 and t!=PSLIT)
for x in range(22,32):
    _put(23,x,PBASE,fx=_RR.random()<0.5)
for x,k in zip(range(22,32),'MgMMgMMgMM'):
    if k=='M': _put(0,x,PMER,fx=_RR.random()<0.5)
    else: full[0,x]=PNAV;fa[0,x]=TG<<1
for y in range(21,24):
    for x in list(range(0,3))+list(range(19,22)):
        t=_RR.choice((PB0,PB1,PB2,PB3));fx=_RR.random()<0.5;fy=_RR.random()<0.5
        if x==2: t=_RR.choice((PSA,PSB));fx=False
        if x==19: t=_RR.choice((PSA,PSB));fx=True
        _put(y,x,t,fx=fx,fy=fy)
db0=db('D_NAM',bytes(full.reshape(-1).astype(np.uint8)))+db('D_ATT',bytes(fa.reshape(-1).astype(np.uint8)))
open('src/data.inc','w').write(db0+db('D_PL0',pl[0])+db('D_PL1',pl[1])+db('D_PL2',pl[2])+db('D_PAL',pal))
atn=np.zeros(256,int)
for i in range(n):
    atn[names[i]]=(attr[i]&7)<<1
atn[255]=best[1]<<1
open('src/data.inc','a').write(db('D_ATN',bytes(atn.astype(np.uint8))))
np.save('build/names.npy',names);np.save('build/attr.npy',attr)

# ---- gallows rope removal: best existing pattern/flip/group for each rope tile (source without the rope)
NR=np.array(Image.open(ART+'/only_norope_1x.png').convert('RGB'))[:TH*8,:TW*8].astype(float)
RT=[(4,1),(4,2),(4,3),(4,4),(4,5),(5,5)]
alt=b''
for (tx,ty) in RT:
    tgt=NR[ty*8:ty*8+8,tx*8:tx*8+8].reshape(64,3)
    bestc=(1e18,0,0,0)
    for k,pp in inv.items():
        for f in range(4):
            t=flipv(Ord[pp],f)
            for g in range(len(G)):
                c=((G[g][t]-tgt)**2).sum()
                if c<bestc[0]: bestc=(c,newid[pp],f,g)
    c,nm,f,g=bestc
    off=ty*32+tx
    at=(g<<1)|((f&1)<<6)|((f&2)<<4)
    print('rope tile',(tx,ty),'err/px',(c/64)**0.5,'name',nm,'grp',g)
    alt+=bytes([off>>8,off&255,nm,at])
open('src/data.inc','a').write(db('D_RALT',alt))

# ---- door opening: tiles that differ between the closed and open door images
CL=np.array(Image.open(ART+'/only_none_1x.png').convert('RGB'))[:TH*8,:TW*8].astype(float)
OP=np.array(Image.open(ART+'/only_dooropen_1x.png').convert('RGB'))[:TH*8,:TW*8].astype(float)
dalt=b'';nd=0
for ty in range(TH):
    for tx in range(TW):
        if np.abs(CL[ty*8:ty*8+8,tx*8:tx*8+8]-OP[ty*8:ty*8+8,tx*8:tx*8+8]).max()<1: continue
        tgt=OP[ty*8:ty*8+8,tx*8:tx*8+8].reshape(64,3)
        bestc=(1e18,0,0,0)
        for k,pp in inv.items():
            for f in range(4):
                t=flipv(Ord[pp],f)
                for g in range(len(G)):
                    c=((G[g][t]-tgt)**2).sum()
                    if c<bestc[0]: bestc=(c,newid[pp],f,g)
        c,nm,f,g=bestc
        off=ty*32+tx
        dalt+=bytes([off>>8,off&255,nm,(g<<1)|((f&1)<<6)|((f&2)<<4)]);nd+=1
        print('door tile',(tx,ty),'err/px',round((c/64)**0.5,1))
open('src/data.inc','a').write(db('D_DALT',dalt))
_DN=nd


# backdrop colour: darkest tile-palette entry nearest the night-sky blue
_pp=[tuple(int(round(c/17)) for c in g[k]) for g in G for k in range(8)]
_be=min(range(len(_pp)),key=lambda e:sum((x-y)**2 for x,y in zip(_pp[e],(1,1,2))))
open('src/art_equ.inc','w').write('BDRP   EQU  >%02X87\nTXA    EQU  >%02X\nPOOL   EQU  %d\nLET0   EQU  %d\nPQ     EQU  %d\nPEX    EQU  %d\nPDOT   EQU  %d\nPDASH  EQU  %d\nPSL    EQU  %d\nPUL    EQU  %d\nPNAV   EQU  %d\n'%(_be,TG<<1,POOL,LET0,PQ,PEX,PDOT,PDASH,PSL,PUL,PNAV))
open('src/art_equ.inc','a').write('DCNT   EQU  %d\nPAPOS  EQU  %d\nPPL    EQU  %d\nPEQ    EQU  %d\nP7     EQU  %d\n'%(_DN,PAPOS,PPL,PEQ,P7))
_hg=[bytearray(),bytearray(),bytearray()]
for ch in '+=7':
    t=_pat(mkart.font8(ch),WHT,BRN)
    for b in range(3):
        for r in range(8):
            v=0
            for x in range(8): v=(v<<1)|((int(t[r,x])>>b)&1)
            _hg[b].append(v)
open('src/artdb.inc','w').write(db('D_HG',bytes(_hg[0]+_hg[1]+_hg[2])))
_fnt=b''.join(bytes(mkart.font8(ch)) for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ'")
_pm=''.join('       DATA >%04X,>%04X\n'%((0xFFFF if (WHT>>b)&1 else 0),(0xFFFF if (NAVY>>b)&1 else 0)) for b in range(3))
open('src/artdb.inc','a').write(db('D_FNT',_fnt)+'PMASK\n'+_pm)
print('backdrop entry',_be,_pp[_be])

# flame colour entries for the flicker (palette entries actually used by the flame pixels)
SRCI2=np.array(Image.open(SRC).convert('RGB'))[:TH*8,:TW*8]
def fl_entries(col):
    ent={}
    ys,xs=np.nonzero((SRCI2==np.array(col)).all(2))
    for y,x in zip(ys,xs):
        i=(y//8)*TW+(x//8);g=a[i]
        rc=recon[y,x].astype(float)
        k=int(np.argmin([np.abs(G[g][j]-rc).sum() for j in range(8)]))
        if np.abs(G[g][k]-np.array(col)).sum()<75: ent[g*8+k]=tuple(int(round(c/17)) for c in G[g][k])
    return ent
FO=fl_entries((255,140,40));FY=fl_entries((255,214,90))
print('flame orange',FO,'yellow',FY)
def lst(name,ent): return db(name,bytes(sum(([e,v[0]] for e,v in sorted(ent.items())),[])+[255]))
open('src/data.inc','a').write(lst('D_FLO',FO)+lst('D_FLY',FY))
