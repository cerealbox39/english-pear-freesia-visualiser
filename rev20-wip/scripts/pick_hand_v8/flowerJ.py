import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from postsnap import *
A=cv2.imread('/root/r21/all/0428.png').astype(np.float32); B=cv2.imread('/root/r21/all/0429.png').astype(np.float32)
fa=flower_hold(A,handmask(A)); fb=flower_hold(B,handmask(B))
def c(m): ys,xs=np.nonzero(m); return np.array([xs.mean(),ys.mean()]), np.sqrt(m.sum())
ca,sa=c(fa); cb,sb=c(fb); s=sb/sa
F0=np.array([[s,0,cb[0]-s*ca[0]],[0,s,cb[1]-s*ca[1]]],np.float32)
T=cv2.GaussianBlur(gray(A),(0,0),1.5); m=dil(fa,4).astype(np.uint8)
try:
    cc,F=cv2.findTransformECC(T,cv2.GaussianBlur(gray(B),(0,0),1.5),F0.copy(),cv2.MOTION_AFFINE,(3,300,1e-7),m,1)
    print('ecc',cc)
except cv2.error: F=F0; print('init only')
# ECC gives B(F x)=A(x): F maps 428 coords -> 429 coords
print(F0,F)
np.save('/root/r21/F428_429.npy',F)
