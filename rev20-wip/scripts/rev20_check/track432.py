import sys, json; sys.path.insert(0,'/root/r20/py')
from thumbtrack import polymask, xform
from track import *
poly432=[(700,182),(725,172),(752,180),(758,200),(750,230),(735,270),(715,310),(698,340),(680,370),(665,400),(650,430),(640,460),(630,500),(620,560),(540,560),(540,390),(570,375),(585,355),(600,335),(615,315),(630,290),(645,265),(660,240),(675,215),(690,192)]
polys={int(k):v for k,v in json.load(open('/root/r20/thumb_polys.json')).items()}
for n in range(429,435): polys[n]=poly432
cur=poly432; prev=434
for n in range(435,450):
    R=load(prev); I=load(n)
    m=polymask(cur); ys,xs=np.nonzero(m)
    box=(max(0,xs.min()-20),max(0,ys.min()-20),min(1280,xs.max()+20),min(720,ys.max()+20))
    r=fit(R,I,box,(1,0,0),erode(handmask(I),2))
    cur=xform(cur,*r[1:]); polys[n]=cur; prev=n
    print(n,[round(float(v),3) for v in r],flush=True)
json.dump({int(k):v for k,v in polys.items()},open('/root/r20/thumb_polys.json','w'))
