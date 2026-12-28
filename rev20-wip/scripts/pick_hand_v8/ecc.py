import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
SA=S.copy(); SA[1500:,:,3]=0  # hand+wrist only for matching
def gray(x): return cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
def ecc(I, A, iters=300, blur=1.2, extra_mask=None):
    W=warp_rgba(SA,A)
    T=gray(W[...,:3]); m=(W[...,3]>250).astype(np.uint8)
    if extra_mask is not None: m&=extra_mask.astype(np.uint8)
    D=np.eye(2,3,dtype=np.float32)
    cc,D=cv2.findTransformECC(cv2.GaussianBlur(T,(0,0),blur),cv2.GaussianBlur(gray(I),(0,0),blur),D,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,iters,1e-7),m,1)
    # input(D x) ~ template(x) = sprite(A^-1 x)  -> new A maps sprite->input: x_in = D(A(s))
    A3=np.vstack([A,[0,0,1]]); D3=np.vstack([D,[0,0,1]])
    return cc,(D3@A3)[:2]
if __name__=='__main__':
    A=full_A(np.load('/root/r21/A390.npy'))
    I=frame19(390)
    for k in range(3): cc,A=ecc(I,A); print(cc)
    np.save('/root/r21/A390f.npy',A); print(A)
    W=warp_rgba(S,A); d=np.abs(over(I,W)-I).mean(-1)
    print('mean diff in hand',d[W[...,3]>250].mean())
    cv2.imwrite('/root/r21/ov390b.jpg', np.concatenate([over(I,W*np.array([1,1,1,0.5])), np.clip(d*4,0,255)[...,None].repeat(3,-1)],1)[100:720,300:1700].astype(np.uint8))
