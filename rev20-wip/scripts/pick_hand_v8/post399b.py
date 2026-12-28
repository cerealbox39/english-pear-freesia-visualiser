import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from post399 import comp as comp0
from leftover import near_hand, handmask, dil, ero, POL
from postsnap import flower_hold
import numpy as np, cv2, json
G=json.load(open('/root/r21/geom.json')); CAM390=np.array(G['CAM']['398'])
from anim2 import PICK
from leftover import head
LCOL=cv2.imread('/root/r21/bg/0390.png').astype(np.float32)
STALK=PICK*(~dil(head,2)).astype(np.float32)
SA=cv2.warpAffine(STALK,CAM390,(1280,720)); SC=cv2.warpAffine(LCOL,CAM390,(1280,720))
def comp(n):
    if n<=402: return comp0(n),0   # pinch: stalk stays hidden behind the hand (no piece showing below the thumb)
    out=comp0(n)
    if n>=410: return out,0   # after the snap the plant left in the ground stays behind the hand
    hm=handmask(out); hm=ero(dil(hm,2),2)
    fr=dil(near_hand(min(n,449),out),1)
    fl=flower_hold(out,hm)
    G=cv2.blur(out[...,1],(9,9))
    inner=hm&~fr
    t_in=np.median(G[fr&hm]) if (fr&hm).sum()>50 else 190
    t_out=np.percentile(G[inner],40) if inner.sum()>50 else 150
    dark=G<0.5*(t_in+t_out)
    vis=(SA>0.3)&hm&~fr&~fl&dark
    k,lab,st,_=cv2.connectedComponentsWithStats(vis.astype(np.uint8))
    keep=np.zeros_like(vis)
    for i in range(1,k):
        if st[i,4]>=80: keep|=lab==i
    a=SA*dil(keep,1)*hm*(~fr)*(~fl)
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),0.5)[...,None]
    return out*(1-a)+SC*a, int((a[...,0]>0.5).sum())
if __name__=='__main__':
    import os; os.makedirs('/root/r21/p399b',exist_ok=True)
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        o,c=comp(n); cv2.imwrite(f'/root/r21/p399b/{n:04d}.png',np.clip(o,0,255).astype(np.uint8)); print(n,c,flush=True)
