import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leftover import *
def silh(I):
    hm=handmask(I); hm=dil(ero(hm,2),2); return ero(dil(hm,3),3)
def ecc_track(ref_n, rng, mode=cv2.MOTION_AFFINE):
    R=cv2.imread(f'/root/r21/all/{ref_n:04d}.png').astype(np.float32)
    T=cv2.GaussianBlur(gray(R),(0,0),1.5); m=ero(silh(R),4).astype(np.uint8)
    A=np.eye(2,3,dtype=np.float32); out={ref_n:A.tolist()}
    for n in rng:
        I=cv2.imread(f'/root/r21/all/{n:04d}.png').astype(np.float32)
        try:
            cc,A2=cv2.findTransformECC(T,cv2.GaussianBlur(gray(I),(0,0),1.5),A.copy(),mode,(3,300,1e-7),m,1)
        except cv2.error as e:
            print(n,'fail'); break
        A=A2; out[n]=A.tolist(); print(n,round(cc,3),np.round(A,3).tolist(),flush=True)
    return out
if __name__=='__main__':
    H=ecc_track(409,range(410,429))
    G=ecc_track(429,range(430,612))
    json.dump({'H':H,'G':G},open('/root/r21/handtrack.json','w'))
