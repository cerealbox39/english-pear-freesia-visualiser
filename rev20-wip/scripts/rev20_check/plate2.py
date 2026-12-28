import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
H,W=720,1280
plate2=np.zeros((H,W,3),np.float32); have=np.zeros((H,W),bool)
for n in list(range(452,459))+list(range(451,443,-1)):
    I=load(n); valid=~dilate(erode(handmask(I),3),9)
    take=valid&~have; plate2[take]=I[take]; have|=take
print('missing',(~have).sum())
np.save('/root/r20/plate2.npy',plate2)
r,g,b=[plate2[...,i] for i in range(3)]
m=(b>g*0.68); box=np.zeros_like(m); box[40:560,560:900]=True; m&=box
lab,nl=components(m); sizes=np.bincount(lab.ravel()); sizes[0]=0
order=np.argsort(sizes)[::-1]
for i in order[:8]:
    ys,xs=np.nonzero(lab==i); print(i,sizes[i],xs.min(),xs.max(),ys.min(),ys.max())
np.save('/root/r20/lab2.npy',lab)
Image.fromarray(plate2[40:560,560:900].astype(np.uint8)).save('/root/r20/plate2_crop.png')
