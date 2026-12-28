import sys; sys.path.insert(0,'/root/r20/py')
import final4 as F4
from final4 import load, thumb_full, handmask, erode, dilate, box_blur, np
from track import components
def thumb_snap(n, I=None, band=7):
    """tracked thumb region snapped to the painted thumb edge (thumb is lighter than the fingers behind it)"""
    if I is None: I=load(n)
    R0=thumb_full(n)
    hm=handmask(I)
    G=box_blur(I[...,1],3)
    core=erode(R0,band)&hm
    behind=hm&~dilate(R0,band)
    if core.sum()<50 or behind.sum()<50: return R0
    t_in=np.median(G[core]); t_out=np.median(G[behind])
    T=0.5*(t_in+t_out)
    ring=dilate(R0,band)&~erode(R0,band)
    cand=(ring&(G>=T)&hm)|erode(R0,band)
    # grow from the core through thumb-coloured pixels only
    cur=erode(R0,band)
    for _ in range(band*2+2):
        nx=dilate(cur,1)&cand
        if (nx==cur).all(): break
        cur=nx
    cur=erode(dilate(cur,2),2)
    cur=dilate(erode(cur,1),1)
    # keep any part of R0 far from the edge band (palm, wrist)
    return cur|erode(R0,band)

def near_hand(n, I=None, R=7):
    """thumb + back of the hand: the pale, near-camera parts of the hand. The darker curled fingers stay behind the plant."""
    if I is None: I=load(n)
    th=thumb_snap(n,I)
    hm=handmask(I); hm=erode(dilate(hm,2),2)
    G=box_blur(I[...,1],9)
    core=erode(th,7)&hm
    t_in=np.median(G[core]) if core.sum()>50 else 190
    behind=hm&~dilate(th,7)
    t_out=np.percentile(G[behind],30) if behind.sum()>50 else 160
    T=0.55*t_in+0.45*t_out
    light=hm&(G>=T)
    big=dilate(erode(light,R),R)          # drop thin highlight streaks on the curled fingers
    lab,k=components(big)
    keep=np.zeros_like(big)
    if k:
        sz=np.bincount(lab.ravel()); sz[0]=0
        for i in range(1,k+1):
            if sz[i]>3000 or (sz[i]>300 and (lab==i)[th].any()): keep|=lab==i
    keep=erode(dilate(keep,6),6)
    return (th|keep)&dilate(hm,2)
