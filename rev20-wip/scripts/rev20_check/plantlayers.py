import sys; sys.path.insert(0,'/root/r20/py')
from track import *
from hollows import box_blur
H,W=720,1280
def soft_layer(plate, mask):
    w=(~dilate(mask,2)).astype(np.float32); den=box_blur(w,31)+1e-6
    G=np.stack([box_blur(plate[...,c]*w,31)/den for c in range(3)],-1)
    hs=box_blur(mask.astype(np.float32),3)
    a=np.where(erode(mask,1),1.0,np.clip(hs*1.2,0,1)); a[~dilate(mask,1)]=0
    F=plate.copy(); e=(a>0.1)&(a<1)
    F[e]=np.clip((plate[e]-(1-a[e,None])*G[e])/a[e,None],0,255)
    return a.astype(np.float32),F,G
if __name__=='__main__':
    plate=np.load('/root/r20/plate.npy'); pm=np.load('/root/r20/plantmask.npy')
    A=np.load('/root/r20/A.npy'); Fs=np.load('/root/r20/F.npy')
    a,F,G=soft_layer(plate,pm)
    sel=A>a; F[sel]=Fs[sel]; a=np.maximum(a,A)
    yy,xx=np.mgrid[0:H,0:W]
    np.save('/root/r20/oldA.npy',a); np.save('/root/r20/oldF.npy',F)
    np.save('/root/r20/oldA_nohead.npy',np.where((xx>=686)&(yy<=290),0,a).astype(np.float32))
    plate2=np.load('/root/r20/plate2.npy'); pm2=np.load('/root/r20/plantmask2.npy')
    a2,F2,G2=soft_layer(plate2,pm2)
    np.save('/root/r20/newA.npy',a2); np.save('/root/r20/newF.npy',F2)
    # clean ground for 410+ (camera static): old plate ground, else plate2 ground, else ground estimate
    BG=warp_ab(plate,390,409)
    oldpl=warp_ab(dilate(pm,3),390,409,Image.NEAREST)
    p2ok=(plate2.sum(-1)>0)&~dilate(pm2,3)
    use2=oldpl&p2ok; BG[use2]=plate2[use2]
    rest=oldpl&~p2ok
    Gw=warp_ab(G,390,409); BG[rest]=Gw[rest]
    np.save('/root/r20/BG.npy',BG)
    print('rest px',rest.sum())
    v=np.concatenate([BG[40:560,540:900],(a2[...,None]*F2+(1-a2[...,None])*BG)[40:560,540:900]],1)
    Image.fromarray(v.astype(np.uint8)).save('/root/r20/bg_check.png')
