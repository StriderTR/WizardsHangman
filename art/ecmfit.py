import numpy as np, sys, warnings
from PIL import Image
warnings.filterwarnings('ignore')
def fit(imgpath, tx0,ty0,tw,th, ngroups=8, per=8, iters=25, seed=1, trans=None):
    rng=np.random.default_rng(seed)
    im=np.array(Image.open(imgpath).convert('RGB')).astype(np.float32)
    T=[]
    for ty in range(ty0,ty0+th):
        for tx in range(tx0,tx0+tw):
            T.append(im[ty*8:ty*8+8,tx*8:tx*8+8].reshape(64,3))
    T=np.array(T)   # n,64,3
    n=len(T)
    def kmeans(px,k,it=8):
        # px (m,3)
        u=np.unique(px,axis=0)
        if len(u)<=k:
            c=np.zeros((k,3),np.float32);c[:len(u)]=u;c[len(u):]=u[0]
            return c
        c=u[rng.choice(len(u),k,replace=False)].copy()
        for _ in range(it):
            d=((px[:,None,:]-c[None])**2).sum(2);a=d.argmin(1)
            for j in range(k):
                m=a==j
                if m.any(): c[j]=px[m].mean(0)
        return c
    def tilecost(G):   # G: k,3 ; returns per tile cost
        d=((T[:,:,None,:]-G[None,None])**2).sum(3).min(2).sum(1)
        return d
    best=None
    for rs in range(6):
        # init: groups from random tiles' own kmeans
        G=[kmeans(T[i],per) for i in rng.choice(n,ngroups,replace=False)]
        for _ in range(iters):
            costs=np.stack([tilecost(g) for g in G],1)
            a=costs.argmin(1)
            for j in range(ngroups):
                m=np.where(a==j)[0]
                if len(m)==0:
                    G[j]=kmeans(T[rng.integers(n)],per);continue
                G[j]=kmeans(T[m].reshape(-1,3),per,10)
        costs=np.stack([tilecost(g) for g in G],1);a=costs.argmin(1)
        tot=costs[np.arange(n),a].sum()
        if best is None or tot<best[0]: best=(tot,[g.copy() for g in G],a.copy())
    tot,G,a=best
    # snap to 12-bit
    G=[np.clip(np.round(g/17),0,15)*17 for g in G]
    out=np.zeros_like(im[ty0*8:(ty0+th)*8,tx0*8:(tx0+tw)*8])
    idx=np.zeros((n,64),np.uint8)
    for i in range(n):
        g=G[a[i]];d=((T[i][:,None,:]-g[None])**2).sum(2);ix=d.argmin(1);idx[i]=ix
        rec=g[ix].reshape(8,8,3)
        ty=i//tw;tx=i%tw
        out[ty*8:ty*8+8,tx*8:tx*8+8]=rec
    err=np.sqrt(((out-im[ty0*8:(ty0+th)*8,tx0*8:(tx0+tw)*8])**2).sum(2))
    return out.astype(np.uint8),G,a,idx,err
if __name__=='__main__':
    out,G,a,idx,err=fit('art2_1x.png',0,0,22,21)
    print('mean err',err.mean(),'pixels with err>60:',(err>60).sum())
    Image.fromarray(out).resize((176*4,168*4),Image.NEAREST).save('fit_4x.png')
    orig=Image.open('art2_1x.png').convert('RGB').crop((0,0,176,168)).resize((176*4,168*4),Image.NEAREST)
    sheet=Image.new('RGB',(176*8,168*4));sheet.paste(orig,(0,0));sheet.paste(Image.fromarray(out).resize((176*4,168*4),Image.NEAREST),(176*4,0));sheet.save('fit_compare.png')
    np.save('fit_groups.npy',np.array(G))
    print([int((a==j).sum()) for j in range(8)])
