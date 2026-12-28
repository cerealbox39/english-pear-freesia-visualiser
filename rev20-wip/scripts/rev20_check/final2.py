import sys; sys.path.insert(0,'/root/r20/py')
from masks import *
from hollows import box_blur
oldA=np.load('/root/r20/oldA.npy'); oldF=np.load('/root/r20/oldF.npy'); oldA_nh=np.load('/root/r20/oldA_nohead.npy')
newA=np.load('/root/r20/newA.npy'); newF=np.load('/root/r20/newF.npy'); BG=np.load('/root/r20/BG.npy')
for n in range(409,460): P[n]=P[408]
FIRST, SWITCH, XF_END, LAST = 348, 410, 413, 449
def over(base, a, F):
    a=a[...,None]; return a*F+(1-a)*base
def front_region(n):
    return thumb_region(n) if n<=398 else polymask(POL[n])
def weights(I, n):
    hm=erode(dilate(handmask(I),2),2)
    th=front_region(n)
    back=hm&~th
    wgt=box_blur(dilate(back,2).astype(np.float32),3)
    wgt=np.clip(wgt*(1-box_blur(th.astype(np.float32),3)),0,1)
    return wgt, hm, th
def flower_mask(I, n):
    poly=np.array(POL[n]); tip=poly[np.argmin(poly[:,1])]
    yy,xx=np.mgrid[0:720,0:1280]
    near=(xx-tip[0])**2+(yy-tip[1])**2 < 110**2
    mn=I.min(-1); mx=I.max(-1)
    b,g=I[...,2],I[...,1]
    white=(mn>175)&((mx-mn)<60)&(b>0.9*g)&near
    lab,k=components(erode(white,1))
    if k==0: return np.zeros_like(white)
    sz=np.bincount(lab.ravel()); sz[0]=0
    big=lab==np.argmax(sz)
    big=erode(dilate(big,6),6)
    ys,xs=np.nonzero(big); y0,y1,x0,x1=ys.min()-2,ys.max()+3,xs.min()-2,xs.max()+3
    sub=big[y0:y1,x0:x1]
    outside=np.zeros_like(sub); outside[0,:]=~sub[0,:]; outside[-1,:]=~sub[-1,:]; outside[:,0]|=~sub[:,0]; outside[:,-1]|=~sub[:,-1]
    for _ in range(400):
        nx=dilate(outside,1)&~sub
        if (nx==outside).all(): break
        outside=nx
    filled=big.copy(); filled[y0:y1,x0:x1]=~outside
    return dilate(filled,7)
def plant_frame(n, I=None):
    if I is None: I=load(n)
    if n<FIRST or n>LAST: return I
    wgt,hm,th=weights(I,n)
    if n<SWITCH:
        Aw=warp_ab(oldA[...,None].repeat(3,2)*255,390,n)[...,0]/255
        Fw=warp_ab(oldF,390,n)
        return over(I, Aw*wgt, Fw)
    # after the snap: the leftover plant stays put in the ground (rev19 dragged it with the hand)
    fl=flower_mask(I,n)
    keep=dilate(hm,1)|fl
    zone=np.zeros(hm.shape,bool); zone[20:620,520:920]=True
    out=I.copy(); rep=zone&~keep; out[rep]=BG[rep]
    t=float(np.clip((n-SWITCH)/(XF_END-SWITCH),0,1))
    vis=np.where(hm, wgt, 1.0)*(1-box_blur(fl.astype(np.float32),3))
    vis=vis*zone
    Ao=warp_ab(oldA_nh[...,None].repeat(3,2)*255,390,n)[...,0]/255
    Fo=warp_ab(oldF,390,n)
    out=over(out, Ao*vis*(1-t), Fo)
    out=over(out, newA*vis*t, newF)
    return out
