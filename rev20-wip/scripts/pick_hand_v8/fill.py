import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import json
G=json.load(open('/root/r21/geom.json'))
AH={int(k):np.array(v) for k,v in G['AH'].items()}; CAM={int(k):np.array(v) for k,v in G['CAM'].items()}
def h3(A): return np.vstack([A,[0,0,1]])
def skinmask(n):
    I=frame20(n); b,g,r=I[...,0],I[...,1],I[...,2]
    m=(r>g+10)&(r>b+22)&(r>120)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    k,lab,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m,bool)
    for i in range(1,k):
        if st[i,4]>400: keep|=lab==i
    return keep
def oldmask(n, dil=6):
    if n not in AH: return np.zeros((720,1280),bool)
    m=warp_rgba(S[...,3],AH[n])>8
    if n<362: m=skinmask(n)
    else: m|=skinmask(n)
    if dil: m=cv2.dilate(m.astype(np.uint8),np.ones((2*dil+1,2*dil+1),np.uint8))>0
    return m
def fill(n, lo=320, hi=398):
    I=frame20(n); need=oldmask(n,4); out=I.copy(); src=np.full(need.shape,-1)
    cands=sorted([m for m in range(lo,hi+1) if m!=n], key=lambda m:abs(m-n))
    for m in cands:
        if not need.any(): break
        # map frame m -> frame n : p_n = CAM[n] CAM[m]^-1 p_m
        M=(h3(CAM[n])@np.linalg.inv(h3(CAM[m])))[:2]
        Im=cv2.warpAffine(frame20(m),M,(1280,720),flags=cv2.INTER_LINEAR,borderValue=0)
        valid=cv2.warpAffine((~oldmask(m,7)).astype(np.uint8)*255,M,(1280,720),flags=cv2.INTER_NEAREST,borderValue=0)>128
        sel=need&valid
        out[sel]=Im[sel]; src[sel]=m; need&=~sel
    return out, src, need
if __name__=='__main__':
    import os; os.makedirs('/root/r21/bg',exist_ok=True)
    rng=range(int(sys.argv[1]),int(sys.argv[2]))
    for n in rng:
        out,src,need=fill(n)
        cv2.imwrite(f'/root/r21/bg/{n:04d}.png',out.astype(np.uint8))
        np.save(f'/root/r21/bg/src{n:04d}.npy',src.astype(np.int16))
        print(n,'unfilled',int(need.sum()))
