# Clean plate of the picked freesia in frame-390 coordinates, from rev19's own frames (no repainting).
# Needs rev19 frames extracted to /root/r20/f19/%04d.png and camera params in params.json (fit with track.fit).
import sys; sys.path.insert(0,'/root/r20/py')
from track import *
CAN=390; H,W=720,1280
order=list(range(384,399))+list(range(383,355,-1))   # static-camera frames first, then nearest zoom
plate=np.zeros((H,W,3),np.float32); have=np.zeros((H,W),bool)
for n in order:
    I=load(n); valid=~dilate(handmask(I),6)
    if not (384<=n<=398):
        I=warp_ab(I,n,CAN); valid=warp_ab(valid,n,CAN,Image.NEAREST)&erode(warp_ab(np.ones((H,W),bool),n,CAN,Image.NEAREST),2)
    take=valid&~have; plate[take]=I[take]; have|=take
miss=~have; plate[miss]=warp_ab(load(366),366,CAN)[miss]
np.save('/root/r20/plate.npy',plate)
