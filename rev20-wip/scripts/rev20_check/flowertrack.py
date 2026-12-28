import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
plate=np.load('/root/r20/plate.npy'); plant=np.load('/root/r20/plantmask.npy')
yy,xx=np.mgrid[0:720,0:1280]
head=plant&(yy<=270)&(xx>=686)&(xx<=800)
mn=plate.min(-1); mx=plate.max(-1)
wh=head&(mn>170)&((mx-mn)<75)
lab,k=components(wh); sz=np.bincount(lab.ravel()); sz[0]=0
fl=lab==np.argmax(sz)
fl=erode(dilate(fl,3),3)
# include tube down to stalk start
fl|=head&(yy>=225)&(xx<720)
np.save('/root/r20/flowermask_plate.npy',fl)
ys,xs=np.nonzero(fl); cy,cx=ys.mean(),xs.mean()
G=plate.mean(2); tv=G[ys,xs]
print('flower px',len(ys),'centre',round(cx),round(cy))
def score(Gf,hm,s,dx,dy):
    y2=np.round(cy+(ys-cy)*s+dy).astype(int); x2=np.round(cx+(xs-cx)*s+dx).astype(int)
    ok=(y2>=0)&(y2<720)&(x2>=0)&(x2<1280); v=ok.copy(); v[ok]&=~hm[y2[ok],x2[ok]]
    if v.sum()<300: return -1
    a=tv[v]; b=Gf[y2[v],x2[v]]; a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6))
res={}; prev=(1.0,0,0)
for n in range(409,452):
    I=load(n); Gf=I.mean(2); hm=dilate(handmask(I),2)
    best=(-2,)+prev
    s0,dx0,dy0=prev
    for s in (s0-0.02,s0,s0+0.02,s0+0.04):
        for dy in range(int(dy0)-14,int(dy0)+15,2):
            for dx in range(int(dx0)-30,int(dx0)+31,2):
                sc=score(Gf,hm,s,dx,dy)
                if sc>best[0]: best=(sc,s,dx,dy)
    _,s,bx,by=best
    for dy in range(by-2,by+3):
        for dx in range(bx-2,bx+3):
            sc=score(Gf,hm,s,dx,dy)
            if sc>best[0]: best=(sc,s,dx,dy)
    prev=best[1:]; res[n]=best; print(n,[round(v,3) for v in best],flush=True)
json.dump({k:list(v) for k,v in res.items()},open('/root/r20/flower_track.json','w'))
