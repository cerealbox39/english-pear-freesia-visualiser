import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
plate2=np.load('/root/r20/plate2.npy'); pm2=np.load('/root/r20/plantmask2.npy')
yy,xx=np.mgrid[0:720,0:1280]
ring=dilate(pm2,3); ys,xs=np.nonzero(ring); tv=plate2.mean(2)[ys,xs]
cy,cx=ys.mean(),xs.mean()
def score(G,hm,s,dx,dy):
    y2=np.round(cy+(ys-cy)*s+dy).astype(int); x2=np.round(cx+(xs-cx)*s+dx).astype(int)
    ok=(y2>=0)&(y2<720)&(x2>=0)&(x2<1280)
    y2,x2,t=y2[ok],x2[ok],tv[ok]; v=~hm[y2,x2]
    if v.sum()<600: return -1,0
    a=t[v]; b=G[y2[v],x2[v]]; a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6)),int(v.sum())
prev=(1.0,2,-43); res={}
for n in range(410,429):
    I=load(n); G=I.mean(2); hm=dilate(handmask(I),3)
    best=(-2,)+prev+(0,)
    s0,dx0,dy0=prev
    for s in (s0-0.03,s0,s0+0.03):
        for dy in range(int(dy0)-8,int(dy0)+9,2):
            for dx in range(int(dx0)-6,int(dx0)+19,2):
                sc,c=score(G,hm,s,dx,dy)
                if sc>best[0]: best=(sc,s,dx,dy,c)
    _,s,bx,by,_=best
    for dy in range(by-1,by+2):
        for dx in range(bx-1,bx+2):
            sc,c=score(G,hm,s,dx,dy)
            if sc>best[0]: best=(sc,s,dx,dy,c)
    prev=best[1:4]; res[n]=best; print(n,[round(v,3) for v in best],flush=True)
json.dump({k:list(v) for k,v in res.items()},open('/root/r20/plant2_offsets.json','w'))
