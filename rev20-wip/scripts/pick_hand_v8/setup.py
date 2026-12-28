import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import json
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from paths import DATA
At={int(k):np.array(v) for k,v in json.load(open('/root/r21/Atrack.json')).items()}
# extrapolate hand placement before 353: linear part fixed (mean of 353-362), translation linear fit
lin=np.mean([At[n][:,:2] for n in range(353,363)],0)
ns=np.arange(353,366); T=np.array([At[n][:,2] for n in ns])
cx=np.polyfit(ns,T[:,0],1); cy=np.polyfit(ns,T[:,1],1)
AH={}
for n in range(330,399):
    if n>=353: AH[n]=At[n]
    else: AH[n]=np.hstack([lin,[[np.polyval(cx,n)],[np.polyval(cy,n)]]])
# camera: frame390 coords -> frame n
P={int(k):v for k,v in json.load(open(DATA+'/params.json')).items()}
c=np.array([700.,250.])
def cam_from_P(n):
    s,tx,ty=P[n][1:]; s0,tx0,ty0=P[390][1:]
    k=s/s0; t=np.array([tx,ty]); t0=np.array([tx0,ty0])
    # p_n = k*(p - c - t0) + c + t
    return np.array([[k,0,-k*(c[0]+t0[0])+c[0]+t[0]],[0,k,-k*(c[1]+t0[1])+c[1]+t[1]]])
CAM={n:cam_from_P(n) for n in range(348,399)}
def gray(x): return cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
def oldmask(n, dil=6):
    if n not in AH: return np.zeros((720,1280),bool)
    m=warp_rgba(S[...,3],AH[n])>8
    return cv2.dilate(m.astype(np.uint8),np.ones((2*dil+1,2*dil+1),np.uint8))>0
if __name__=='__main__':
    for n in range(347,289,-1):
        Tm=frame20(n+1); Im=frame20(n)
        msk=(~oldmask(n+1,12)).astype(np.uint8)
        W=np.eye(2,3,dtype=np.float32)
        cc,W=cv2.findTransformECC(cv2.GaussianBlur(gray(Tm),(0,0),1.5),cv2.GaussianBlur(gray(Im),(0,0),1.5),W,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7),msk,1)
        CAM[n]=(np.vstack([W,[0,0,1]])@np.vstack([CAM[n+1],[0,0,1]]))[:2]
        print(n,round(cc,4),np.round(CAM[n],3).tolist())
    json.dump({'AH':{k:v.tolist() for k,v in AH.items()},'CAM':{k:v.tolist() for k,v in CAM.items()}},open('/root/r21/geom.json','w'))
