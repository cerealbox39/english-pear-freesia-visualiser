import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim import *
n=398; bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
P=pose_at(n); out,back,front=render(n,P,bg,True)
al=np.maximum(back[...,3],front[...,3])
m=(cv2.erode((al>250).astype(np.uint8),np.ones((7,7),np.uint8))); m[650:]=0
g=lambda x: cv2.GaussianBlur(cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2)
B=cv2.imread('/root/r21/f20/0399.png').astype(np.float32)
best=None
for init in [np.eye(2,3,dtype=np.float32)]:
    D=init.copy()
    for mode in [cv2.MOTION_EUCLIDEAN]:
        cc,D=cv2.findTransformECC(g(out),g(B),D,mode,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,400,1e-7),m,1)
        print(mode,cc,D)
np.save('/root/r21/D398_399.npy',D)
# D maps my coords x -> 399 coords: B(D x) ~ mine(x)
Wm=cv2.warpAffine(out,D,(1280,720),flags=cv2.INTER_LINEAR)  # mine placed in 399 coords
cv2.imwrite('/root/r21/align.jpg',np.concatenate([out[100:600,420:900],Wm[100:600,420:900],B[100:600,420:900]],1).astype(np.uint8))
