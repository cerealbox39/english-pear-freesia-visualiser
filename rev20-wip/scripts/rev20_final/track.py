import numpy as np
from PIL import Image
F='/root/r20/f19'
def load(n): return np.asarray(Image.open(f'{F}/{n:04d}.png').convert('RGB')).astype(np.float32)
def gray(a): return a.mean(2)
def skin(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    return (r>g+12)&(r>b+28)&(r>140)
def ncc_search(I, T, Tm, cx, cy, rad):
    # T template gray, Tm mask(bool); search top-left around (cx,cy)
    h,w=T.shape; best=(-2,0,0)
    tm=Tm.astype(np.float32); n=tm.sum()
    Tz=(T-(T*tm).sum()/n)*tm; Tn=np.sqrt((Tz**2).sum())
    for dy in range(-rad,rad+1):
        for dx in range(-rad,rad+1):
            x,y=cx+dx,cy+dy
            if x<0 or y<0 or x+w>I.shape[1] or y+h>I.shape[0]: continue
            P=I[y:y+h,x:x+w]
            Pm=(P*tm).sum()/n; Pz=(P-Pm)*tm
            s=(Pz*Tz).sum()/(np.sqrt((Pz**2).sum())*Tn+1e-6)
            if s>best[0]: best=(s,x,y)
    return best

def warp(R, s, tx, ty, cx=700, cy=250):
    # map: target p = s*(q - c) + c + t  ; output in target coords
    H,W=R.shape[:2]
    a=1/s; # inverse: q = (p - c - t)/s + c
    coeffs=(a,0,cx-(cx+tx)*a, 0,a,cy-(cy+ty)*a)
    im=Image.fromarray(np.clip(R,0,255).astype(np.uint8))
    return np.asarray(im.transform((W,H),Image.AFFINE,coeffs,resample=Image.BILINEAR)).astype(np.float32)

def score(R, I, box, s, tx, ty, valid):
    x0,y0,x1,y1=box
    Wp=warp(R[...,:],s,tx,ty)
    a=gray(Wp)[y0:y1,x0:x1]; b=gray(I)[y0:y1,x0:x1]; m=valid[y0:y1,x0:x1]
    a=a[m]; b=b[m]; a=a-a.mean(); b=b-b.mean()
    return (a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6)

def fit(R, I, box, init=(1,0,0), valid=None):
    if valid is None: valid=~skin(I)
    s,tx,ty=init; best=score(R,I,box,s,tx,ty,valid)
    for step_t,step_s in [(4,0.02),(2,0.01),(1,0.005),(0.5,0.0025)]:
        improved=True
        while improved:
            improved=False
            for ds,dx,dy in [(step_s,0,0),(-step_s,0,0),(0,step_t,0),(0,-step_t,0),(0,0,step_t),(0,0,-step_t)]:
                c=score(R,I,box,s+ds,tx+dx,ty+dy,valid)
                if c>best+1e-5: best=c; s,tx,ty=s+ds,tx+dx,ty+dy; improved=True
    return best,s,tx,ty

import json
P={int(k):v for k,v in json.load(open('/root/r20/params.json')).items()}
C0=(700,250)
def warp_ab(arr, a, b, resample=Image.BILINEAR):
    """warp image/mask in frame a coords into frame b coords"""
    sa,txa,tya=P[a][1:]; sb,txb,tyb=P[b][1:]
    k=sa/sb; cx,cy=C0
    # p_a = k*(p_b - c - t_b) + c + t_a
    coeffs=(k,0,-k*(cx+txb)+cx+txa, 0,k,-k*(cy+tyb)+cy+tya)
    H,W=arr.shape[:2]
    if arr.dtype==bool:
        im=Image.fromarray((arr*255).astype(np.uint8))
        return np.asarray(im.transform((W,H),Image.AFFINE,coeffs,resample=resample))>127
    im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
    return np.asarray(im.transform((W,H),Image.AFFINE,coeffs,resample=resample)).astype(np.float32)

def dilate(m, r):
    out=m.copy()
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r: continue
            out|=np.roll(np.roll(m,dy,0),dx,1)
    return out
def erode(m,r): return ~dilate(~m,r)

def handmask(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>g+10)&(r>b+22)&(r>120)
    return m

def components(m):
    # simple 4-connected labeling via BFS on numpy (small region)
    lab=np.zeros(m.shape,int); cur=0
    ys,xs=np.nonzero(m)
    from collections import deque
    for y,x in zip(ys,xs):
        if lab[y,x]: continue
        cur+=1; q=deque([(y,x)]); lab[y,x]=cur
        while q:
            cy,cx=q.popleft()
            for ny,nx in ((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1),(cy+1,cx+1),(cy-1,cx-1),(cy+1,cx-1),(cy-1,cx+1)):
                if 0<=ny<m.shape[0] and 0<=nx<m.shape[1] and m[ny,nx] and not lab[ny,nx]:
                    lab[ny,nx]=cur; q.append((ny,nx))
    return lab,cur
