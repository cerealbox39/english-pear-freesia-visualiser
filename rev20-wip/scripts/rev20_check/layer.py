import sys; sys.path.insert(0,'/root/r20/py')
from track import *
from hollows import box_blur
H,W=720,1280
plate=np.load('/root/r20/plate.npy')
plant=np.load('/root/r20/plantmask.npy')
cl=np.load('/root/r20/centerline.npy')
def ground_image():
    w=(~dilate(plant,2)).astype(np.float32)
    den=box_blur(w,31)+1e-6
    G=np.stack([box_blur(plate[...,c]*w,31)/den for c in range(3)],-1)
    return G
def build():
    G=ground_image()
    r,g,b=[plate[...,i] for i in range(3)]
    S=b-0.62*g; SG=G[...,2]-0.62*G[...,1]
    A=np.zeros((H,W),np.float32); F=plate.copy()
    HW=4.5
    for y,cx in cl:
        y=int(y); xc=int(round(cx))
        core=max(np.max(S[y,xc-2:xc+3]), SG[y,xc]+22)
        for x in range(xc-7,xc+8):
            d=abs(x-cx); fall=float(np.clip(HW+0.5-d,0,1))
            if fall<=0: continue
            a=float(np.clip((S[y,x]-SG[y,x])/(0.8*(core-SG[y,x])),0,1))*fall
            if a<0.1: continue
            A[y,x]=a
            F[y,x]=np.clip((plate[y,x]-(1-a)*G[y,x])/a,0,255)
    yy,xx=np.mgrid[0:H,0:W]
    head=plant&(yy<=266)&(yy>=130)&(xx>=688)&(xx<=800)
    # head alpha: unmix edges against ground too
    hs=box_blur(head.astype(np.float32),3)
    ha=np.where(erode(head,1),1.0,np.clip(hs*1.2,0,1))
    ha[~dilate(head,1)]=0
    sel=ha>A
    edge=sel&(ha<1)&(ha>0.1)
    F[edge]=np.clip((plate[edge]-(1-ha[edge,None])*G[edge])/ha[edge,None],0,255)
    A=np.where(sel,ha,A)
    Astem=np.where(yy>266,A,0)  # stalk-only alpha (no head)
    return A,F,head
if __name__=='__main__':
    A,F,head=build()
    np.save('/root/r20/A.npy',A); np.save('/root/r20/F.npy',F)
    v=plate.copy()
    vis=(A[...,None]*F+(1-A[...,None])*np.array([230,150,100]))
    Image.fromarray(np.concatenate([plate[150:500,640:780],vis[150:500,640:780]],1).astype(np.uint8)).resize((560,700),Image.NEAREST).save('/root/r20/layer_on_skin.png')
