import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
plate=np.load('/root/r20/plate.npy')
plant=np.load('/root/r20/plantmask.npy')
yy,xx=np.mgrid[0:720,0:1280]
head=dilate(plant&(yy<=270)&(xx>=686)&(xx<=800),6)
box=(480,0,1180,720)
out={int(k):v for k,v in json.load(open('/root/r20/params.json')).items()}
s390,tx390,ty390=out[390][1:]
def to_abs(sp,txp,typ): return (sp*s390, sp*tx390+txp, sp*ty390+typ)
def to_rel(s,tx,ty): sp=s/s390; return (sp, tx-sp*tx390, ty-sp*ty390)
prev=[to_rel(*out[407][1:]),to_rel(*out[408][1:])]
res={}
for n in range(409,451):
    I=load(n)
    pred=tuple(2*np.array(prev[-1])-np.array(prev[-2]))
    hw=warp(head.astype(np.float32)[...,None].repeat(3,2)*255,pred[0],pred[1],pred[2])[...,0]>60
    valid=~dilate(handmask(I),4)&~hw
    best=None
    for st in [pred, prev[-1]]:
        r=fit(plate,I,box,st,valid)
        if best is None or r[0]>best[0]: best=r
    prev.append(best[1:])
    out[n]=[float(best[0])]+[float(v) for v in to_abs(*best[1:])]
    print(n, round(float(best[0]),4), [round(float(v),3) for v in best[1:]], flush=True)
    json.dump(out,open('/root/r20/params.json','w'))
