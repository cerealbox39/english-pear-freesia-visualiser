import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leftover import *
B=cv2.imread('/root/r21/bg/0390.png')
pmd=dil(PM,4)
G=cv2.inpaint(B,pmd.astype(np.uint8)*255,7,cv2.INPAINT_TELEA).astype(np.float32)
# add a little grass texture back into the inpainted zone from a nearby patch (shifted copy)
tex=np.roll(B.astype(np.float32),(0,-150),(0,1))
hp=tex-cv2.GaussianBlur(tex,(0,0),3)
G=np.where(pmd[...,None],G+hp*0.9,G)
cv2.imwrite('/root/r21/ground.png',np.clip(G,0,255).astype(np.uint8))
Lalpha=LA; Lcol=LC
C600=cv2.imread('/root/r21/all/0600.png').astype(np.float32)
REG=np.zeros((720,1280),bool); REG[90:580,560:880]=True
def flower_hold(I,hm):
    mn=I.min(-1); mx=I.max(-1); b,g=I[...,2],I[...,1]
    white=(mn>165)&((mx-mn)<75)&(b>0.85*g)
    k,lab,st,cen=cv2.connectedComponentsWithStats(ero(white,1).astype(np.uint8))
    ys,xs=np.nonzero(hm)
    m=np.zeros(hm.shape,np.uint8)
    if len(ys)==0: return m>0
    top=np.percentile(ys,1); hgt=np.percentile(ys,99)-top
    near=dil(hm,15)
    xl=np.percentile(xs,40); cands=[i for i in range(1,k) if st[i,4]>60 and cen[i][1]<top+0.45*hgt and cen[i][0]>xl and near[lab==i].any() and (PM&~head)[lab==i].mean()<0.5]
    if not cands: return m>0
    big=max(cands,key=lambda i:st[i,4]); c=cen[big]
    sel=[i for i in cands if np.hypot(*(cen[i]-c))<0.9*np.sqrt(st[big,4])+60]
    P=np.concatenate([np.stack(np.nonzero(lab==i)[::-1],1) for i in sel]).astype(np.int32)
    cv2.fillPoly(m,[cv2.convexHull(P)],1)
    return dil(m>0,8)
def fix(n, dbg=False):
    I=cv2.imread(f'/root/r21/all/{n:04d}.png').astype(np.float32)
    hm=handmask(I); hm=ero(dil(hm,2),2); hm=dil(ero(hm,2),2)
    fl=flower_hold(I,hm)&~PM if n>=429 else flower_hold(I,hm)&~(PM&~head)
    if n>=452:
        mn_=I.min(-1); mx_=I.max(-1)
        wb=(mn_>150)&((mx_-mn_)<80)
        k_,lab_,st_,_=cv2.connectedComponentsWithStats(wb.astype(np.uint8))
        bigw=np.isin(lab_,[i for i in range(1,k_) if st_[i,4]>350])
        fl=fl|dil(bigw,5)
        fl=fl|dil(ero(dil(fl,6),6),0)
    # 1) erase rev19's re-drawn leftover plant: anything in the plant zone that differs from the ground, outside the hand and the held flower
    diff=np.abs(I-G).max(-1)>18
    erase=REG&diff&~dil(hm,2)&~fl
    erase=dil(erase,2)&REG&~hm&~fl
    out=I.copy(); out[erase]=G[erase]
    # 2) original plant (minus the picked flower) stays in the ground: over the curled fingers, behind thumb and back of the hand
    nh=near_hand(n,I) if n<=449 else dil(hm,1)
    front=dil(nh,1)
    a=Lalpha*(~front)*(~fl)
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),0.5)
    out=out*(1-a[...,None])+Lcol*a[...,None]
    over_fingers=int(((Lalpha>0.5)&hm&~front).sum())
    keep=np.ones((720,1280),np.float32)
    if n>=516: keep[149-8:572+8,498-8:777+8]=0
    if n>=556: keep*=(np.abs(I-C600).max(-1)>28)
    keep=cv2.GaussianBlur(keep,(0,0),2)[...,None]
    out=I+(out-I)*keep
    return out, over_fingers
if __name__=='__main__':
    import os; os.makedirs('/root/r21/ps',exist_ok=True)
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        out,ov=fix(n); cv2.imwrite(f'/root/r21/ps/{n:04d}.png',np.clip(out,0,255).astype(np.uint8)); print(n,'plant over fingers px',ov,flush=True)
