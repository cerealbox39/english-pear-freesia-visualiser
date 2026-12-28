import sys; sys.path.insert(0,'/root/r20/py')
from layer import *
def build2():
    A0,F,head=build()            # head alpha/colour from before
    G=ground_image()
    r,g,b=[plate[...,i] for i in range(3)]
    S=b-0.62*g; SG=G[...,2]-0.62*G[...,1]
    yy=np.arange(H)[:,None]
    A=np.where(yy<=266,A0,0).astype(np.float32)
    F=F.copy()
    widths=[]
    for y,cx in cl:
        y=int(y)
        if y<=266: continue
        xc=int(round(cx)); row=S[y,xc-6:xc+7]; bg=SG[y,xc]
        core=row[4:9].max()
        half=(row>(bg+core)/2).astype(int)
        # contiguous run around centre
        c=6; l=c; rr=c
        while l>0 and half[l-1]: l-=1
        while rr<12 and half[rr+1]: rr+=1
        w=np.clip(rr-l+1,3,6); widths.append(w)
    widths=np.array(widths,float)
    k=9; wsm=np.convolve(np.pad(widths,k//2,mode='edge'),np.ones(k)/k,mode='valid')
    i=0
    for y,cx in cl:
        y=int(y)
        if y<=266: continue
        hw=wsm[i]/2; i+=1
        for x in range(int(cx)-6,int(cx)+7):
            d=abs(x+0.0-cx)
            a=float(np.clip(hw+0.5-d,0,1))
            if a<=0.05: continue
            A[y,x]=max(A[y,x],a)
            F[y,x]=np.clip((plate[y,x]-(1-a)*G[y,x])/a,0,255) if a<1 else plate[y,x]
    return A,F
if __name__=='__main__':
    A,F=build2(); np.save('/root/r20/A.npy',A); np.save('/root/r20/F.npy',F)
    vis=(A[...,None]*F+(1-A[...,None])*np.array([230,150,100]))
    Image.fromarray(np.concatenate([plate[150:500,640:780],vis[150:500,640:780]],1).astype(np.uint8)).resize((560,700),Image.NEAREST).save('/root/r20/layer_on_skin.png')
