import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
plate2=np.load('/root/r20/plate2.npy'); lab=np.load('/root/r20/lab2.npy')
keep=[34,42,46,35,33,43,31,40]
pm2=np.isin(lab,keep)
pm2=erode(dilate(pm2,2),2)
np.save('/root/r20/plantmask2.npy',pm2)
ring=dilate(pm2,4)
ys,xs=np.nonzero(ring)
G2=plate2.mean(2)
tv=G2[ys,xs]
def score(G,hm,dx,dy):
    yy=ys+dy; xx=xs+dx
    ok=(yy>=0)&(yy<720)&(xx>=0)&(xx<1280)
    yy,xx=yy[ok],xx[ok]; t=tv[ok]
    v=~hm[yy,xx]
    if v.sum()<1500: return -1, v.sum()
    a=t[v]; b=G[yy[v],xx[v]]
    a=a-a.mean(); b=b-b.mean()
    return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6)), int(v.sum())
res={}
prev=(0,0)
frames=list(range(452,409,-1))
for n in frames:
    I=load(n); G=I.mean(2); hm=dilate(handmask(I),3)
    best=(-2,0,0,0)
    rx=range(prev[0]-40,prev[0]+41,2); ry=range(prev[1]-16,prev[1]+17,2)
    for dy in ry:
        for dx in rx:
            s,c=score(G,hm,dx,dy)
            if s>best[0]: best=(s,dx,dy,c)
    s0,bx,by,c=best
    for dy in range(by-2,by+3):
        for dx in range(bx-2,bx+3):
            s,c2=score(G,hm,dx,dy)
            if s>best[0]: best=(s,dx,dy,c2)
    prev=best[1:3]; res[n]=best
    print(n,[round(best[0],3)]+list(best[1:]),flush=True)
json.dump({k:list(v) for k,v in res.items()},open('/root/r20/plant_track.json','w'))
