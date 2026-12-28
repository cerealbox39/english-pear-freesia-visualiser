import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leftover import *
from track_hand import silh
sc=0.5
def ld(n): return cv2.imread(f'/root/r21/all/{n:04d}.png').astype(np.float32)
R=ld(429); T=cv2.GaussianBlur(cv2.resize(gray(R),None,fx=sc,fy=sc),(0,0),1.0)
m=cv2.resize(ero(silh(R),4).astype(np.uint8),None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST)
A=np.eye(2,3,dtype=np.float32); out={429:A.tolist()}; ccs={}
for n in range(430,612):
    I=cv2.resize(gray(ld(n)),None,fx=sc,fy=sc)
    try: cc,A2=cv2.findTransformECC(T,cv2.GaussianBlur(I,(0,0),1.0),A.copy(),cv2.MOTION_AFFINE,(3,200,1e-6),m,1)
    except cv2.error: cc,A2=0,A
    if cc>0.6: A=A2
    Af=A.copy(); Af[:,2]/=sc
    out[n]=Af.tolist(); ccs[n]=float(cc)
    print(n,round(cc,3),flush=True)
HT=json.load(open('/root/r21/handtrack.json')); HT['G']=out; HT['ccG']=ccs
json.dump(HT,open('/root/r21/handtrack.json','w'))
