import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
from compose import box_blur
def gblur(I): return box_blur(I[...,1],5)
def refine(I, ex, ys, win=8, prev=None):
    G=gblur(I)
    gx=np.zeros_like(G); gx[:,3:-3]=G[:,6:]-G[:,:-6]   # x-gradient over 6px
    hm=handmask(I)
    out=[]
    for y,x in zip(ys,ex):
        xi=int(round(x)); xs=np.arange(xi-win,xi+win+1)
        xs=xs[(xs>3)&(xs<1276)]
        v=gx[y,xs]-0.6*np.abs(xs-x)
        # right side must be thumb-light and hand
        ok=hm[y,np.clip(xs+4,0,1279)]
        v=np.where(ok,v,-1e9)
        out.append(float(xs[np.argmax(v)]))
    out=np.array(out)
    # robust smooth
    k=7; sm=out.copy()
    for i in range(len(out)): sm[i]=np.median(out[max(0,i-k):i+k+1])
    sm=np.convolve(np.pad(sm,3,mode='edge'),np.ones(7)/7,mode='valid')
    return sm
def shift_track(Ia, Ib, ex, ys, rad=14):
    # estimate translation of the thumb edge band between frames a->b
    Ga=gblur(Ia); Gb=gblur(Ib)
    best=None
    pts=[(int(y),int(round(x))) for y,x in zip(ys,ex)][::3]
    for dy in range(-rad,rad+1):
        for dx in range(-rad,rad+1):
            s=0
            for y,x in pts:
                ya,yb=y,y+dy
                if not(10<=yb<710 and 10<=y<710 and 22<=x+dx<1258 and 22<=x<1258): continue
                a=Ga[y,x-10:x+11]; b=Gb[yb,x+dx-10:x+dx+11]
                s+=np.abs(a-b).sum()
            if best is None or s<best[0]: best=(s,dx,dy)
    return best[1],best[2]
