import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
plate2=np.load('/root/r20/plate2.npy'); pm2=np.load('/root/r20/plantmask2.npy')
ring=dilate(pm2,3); ys,xs=np.nonzero(ring); tv=plate2.mean(2)[ys,xs]
def score(G,hm,dx,dy):
    y2=ys+dy; x2=xs+dx; ok=(y2>=0)&(y2<720)&(x2>=0)&(x2<1280)
    y2,x2,t=y2[ok],x2[ok],tv[ok]; v=~hm[y2,x2]
    if v.sum()<600: return -1,0
    a=t[v]; b=G[y2[v],x2[v]]; a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6)),int(v.sum())
res={}
for n in list(range(410,437,2)):
    I=load(n); G=I.mean(2); hm=dilate(handmask(I),3)
    best=(-2,0,0,0)
    for dy in range(-70,31,3):
        for dx in range(-40,131,3):
            s,c=score(G,hm,dx,dy)
            if s>best[0]: best=(s,dx,dy,c)
    _,bx,by,_=best
    for dy in range(by-3,by+4):
        for dx in range(bx-3,bx+4):
            s,c=score(G,hm,dx,dy)
            if s>best[0]: best=(s,dx,dy,c)
    res[n]=best; print(n,[round(best[0],3)]+list(best[1:]),flush=True)
