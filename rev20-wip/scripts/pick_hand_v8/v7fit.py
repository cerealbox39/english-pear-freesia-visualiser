import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from v7 import *
T=cv2.imread('/root/r21/p399b/0399.png').astype(np.float32)
def g(x): return cv2.GaussianBlur(cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2)
best=None
for sprname,spr in [('half',HALF),('open',OPEN)]:
    M=M_open(398).copy()
    A=M[:2].astype(np.float32)
    S=spr.copy(); S[1300:,:,3]=0
    for it in range(3):
        W=cv2.warpAffine(S,A,(1280,720)); m=(W[...,3]>250).astype(np.uint8)
        D=np.eye(2,3,dtype=np.float32)
        try: cc,D=cv2.findTransformECC(g(W[...,:3]),g(T),D,cv2.MOTION_AFFINE,(3,300,1e-7),m,1)
        except cv2.error as e: print('fail'); break
        A=(np.vstack([D,[0,0,1]])@np.vstack([A,[0,0,1]]))[:2].astype(np.float32)
        print(sprname,it,cc)
    np.save(f'/root/r21/M_{sprname}399.npy',np.vstack([A,[0,0,1]]))
