import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
plate=np.load('/root/r20/plate.npy'); plant=np.load('/root/r20/plantmask.npy')
yy,xx=np.mgrid[0:720,0:1280]
head=(xx>=686)&(yy<=290)
reg=plant&~head&(yy<300)
ring=dilate(reg,3)
ys,xs=np.nonzero(ring); tv=plate.mean(2)[ys,xs]
def score(G,hm,dx,dy):
    y2=ys+dy; x2=xs+dx; ok=(y2>=0)&(y2<720)&(x2>=0)&(x2<1280)
    y2,x2,t=y2[ok],x2[ok],tv[ok]; v=~hm[y2,x2]
    if v.sum()<800: return -1
    a=t[v]; b=G[y2[v],x2[v]]; a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6))
prev=(0,0); res={}
for n in range(409,429):
    I=load(n); G=I.mean(2); hm=dilate(handmask(I),3)
    best=(-2,0,0)
    for dy in range(prev[1]-8,prev[1]+9):
        for dx in range(prev[0]-6,prev[0]+20):
            s=score(G,hm,dx,dy)
            if s>best[0]: best=(s,dx,dy)
    prev=best[1:]; res[n]=best; print(n,round(best[0],3),best[1],best[2],flush=True)
json.dump(res,open('/root/r20/bud_track.json','w'))
