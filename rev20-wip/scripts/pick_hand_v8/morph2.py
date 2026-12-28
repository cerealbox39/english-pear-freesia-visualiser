import cv2, numpy as np
yy,xx=np.mgrid[0:720,0:1280].astype(np.float32)
def flow(A,B):
    ga=cv2.cvtColor(A.astype(np.uint8),cv2.COLOR_BGR2GRAY); gb=cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_BGR2GRAY)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0); dis.setPatchSize(12); dis.setGradientDescentIterations(30); dis.setVariationalRefinementIterations(5)
    F=dis.calc(ga,gb,None); return cv2.GaussianBlur(F,(0,0),2.5)
def tween(A,B,F,a):
    Aw=cv2.remap(A,xx-a*F[...,0],yy-a*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    Bw=cv2.remap(B,xx+(1-a)*F[...,0],yy+(1-a)*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return Aw*(1-a)+Bw*a
def ss(t): return t*t*(3-2*t)
if __name__=='__main__':
    L=lambda n: cv2.imread(f'/root/r21/f20/{n:04d}.png').astype(np.float32)
    # press-in: 399 painting -> 404 pull painting over 400..403
    A,B=L(399),L(404); F=flow(A,B)
    for i,n in enumerate(range(400,404)):
        a=ss((i+1)/5); cv2.imwrite(f'/root/r21/seq/{n:04d}.png',np.clip(tween(A,B,F,a),0,255).astype(np.uint8))
    # pinch-lift -> hold painting over 425..428 (moving frames)
    B=L(429)
    for i,n in enumerate(range(425,429)):
        a=ss((i+1)/5); A=L(n); F=flow(A,B)
        cv2.imwrite(f'/root/r21/seq/{n:04d}.png',np.clip(tween(A,B,F,a),0,255).astype(np.uint8))
    print('ok')
