import sys; sys.path.insert(0,'/root/r20/py')
from track import *
H,W=720,1280
plate=np.load('/root/r20/plate.npy')
r,g,b=[plate[...,i] for i in range(3)]
stemness=b-0.62*g
cl=np.load('/root/r20/centerline.npy')
plant=np.load('/root/r20/plantmask.npy')

def box_blur(a, k):
    from numpy.lib.stride_tricks import sliding_window_view
    p=k//2; ap=np.pad(a,((p,p),(p,p)),mode='edge')
    c=ap.cumsum(0).cumsum(1); c=np.pad(c,((1,0),(1,0)))
    return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/(k*k)

def build_layer():
    A=np.zeros((H,W),np.float32); F=plate.copy()
    HW=4.5
    for y,cx in cl:
        y=int(y)
        side=[int(round(cx))+o for o in list(range(-14,-7))+list(range(8,15))]
        bg_s=np.median(stemness[y,side]); G=np.median(plate[y,side],0)
        xs=np.arange(int(cx)-6,int(cx)+8)
        core=np.max(stemness[y,int(round(cx))-2:int(round(cx))+3])
        for x in xs:
            d=abs(x-cx)
            fall=np.clip(HW+0.5-d,0,1)
            a=np.clip((stemness[y,x]-bg_s)/max(0.75*(core-bg_s),6),0,1)*fall
            if a<0.12: continue
            A[y,x]=a
            F[y,x]=np.clip((plate[y,x]-(1-a)*G)/a,0,255)
    # flower head + its buds above the stalk
    yy,xx=np.mgrid[0:H,0:W]
    head=plant&(yy<=266)&(yy>=130)&(xx>=688)&(xx<=800)
    hs=box_blur(head.astype(np.float32),3)
    hs=np.where(head,np.maximum(hs,0.7),hs*0.6)
    # where head soft edge, unmix against local ground
    G=box_blur(plate[...,0],1)  # placeholder
    sel=(hs>A)
    A=np.where(sel,hs,A)
    return A,F,head

def reconstruct(seed, mask, iters=12):
    cur=seed&mask
    for _ in range(iters):
        nxt=dilate(cur,1)&mask
        if (nxt==cur).all(): break
        cur=nxt
    return cur

def back_fingers(I, n, T=172, R=7):
    hm=handmask(I)
    hm=erode(dilate(hm,2),2)
    gl=box_blur(I[...,1],9)
    light=hm&(gl>=T)
    core=dilate(erode(light,R),R)          # drop thin light stripes along the fingers
    thumb=reconstruct(core, light, 6)
    thumb=erode(dilate(thumb,3),3)         # fill small gaps in the thumb
    back=hm&~thumb
    return back, hm

def compose(n, A, F, ret_masks=False):
    I=load(n)
    Aw=warp_ab(A[...,None].repeat(3,2)*255,390,n)[...,0]/255
    Fw=warp_ab(F,390,n)
    back,hm=back_fingers(I,n)
    if n>=410:
        yy=np.arange(H)[:,None]
    # soft weight: back fingers, extended 2px past finger edge so antialiased edges are covered
    thumb=hm&~back
    wgt=dilate(back,2)&~dilate(thumb,1)
    wgt=box_blur(wgt.astype(np.float32),3)
    wgt=np.where(dilate(thumb,0),0,wgt)
    a=(Aw*wgt)[...,None]
    out=a*Fw+(1-a)*I
    if ret_masks: return out,back,thumb,Aw
    return out
