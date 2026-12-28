import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from render import *
# picked part: flower head + its short neck; the rest of the plant stays behind the whole hand
from leftover import head as HEAD
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from paths import DATA
pts=np.array([(708,240),(701,272),(694,292)],np.int32)
neck=np.zeros((720,1280),np.uint8); cv2.polylines(neck,[pts],False,1,thickness=20)
PICK=((HEAD|(neck>0))&PM.astype(bool)).astype(np.float32)
PICK=np.maximum(PICK,(HEAD).astype(np.float32)*PM)
# the whole picked stalk (neck down to the ground) is the stem the fingers slide behind
_cl=np.load(DATA+'/centerline.npy')
_stalk=np.zeros((720,1280),np.uint8)
cv2.polylines(_stalk,[np.stack([_cl[:,1],_cl[:,0]],1).astype(np.int32)],False,1,thickness=11)
PICK=np.maximum(PICK,((_stalk>0)&PM.astype(bool)).astype(np.float32))
FINAL={'F1':[15,30,14],'F2':[20,46,30],'F3':[18,50,35],'F4':[15,50,35],'T':[-26,8.7]}
FG=(6.8,20,-4.8,1.021)
TOG={'F1':[10,-8,-6],'F2':[2,-6,-4],'F3':[-6,-14,-16],'F4':[-6,-10,-12],'T':[0,0]}   # fingers straight and together, thumb below
KEYS=[ # frame, fingers, (dx,dy) frame offset, extra tilt
 (336,TOG,(-430,760),4),
 (352,TOG,(-330,200),16),
 (364,TOG,(-265,30),23),
 (378,TOG,(-130,-4),22),
 (386,{'F1':[8,-2,0],'F2':[2,-2,0],'F3':[-4,-8,-8],'F4':[-4,-6,-6],'T':[0,0]},(-50,-4),16),
 (392,{'F1':[12,24,14],'F2':[14,38,26],'F3':[14,42,30],'F4':[12,42,30],'T':[-14,0]},(-14,0),6),
 (398,FINAL,(0,0),0),
]
def ease(t): return t*t*t*(t*(6*t-15)+10)
def pose_at(n):
    fr=[k[0] for k in KEYS]
    if n<=fr[0]: a=b=KEYS[0]; t=0
    elif n>=fr[-1]: a=b=KEYS[-1]; t=0
    else:
        i=max(j for j in range(len(fr)) if fr[j]<=n); a,b=KEYS[i],KEYS[i+1]; t=ease((n-a[0])/(b[0]-a[0]))
    P={k:list(np.array(a[1][k])*(1-t)+np.array(b[1][k])*t) for k in a[1]}
    off=np.array(a[2])*(1-t)+np.array(b[2])*t; tilt=a[3]*(1-t)+b[3]*t
    T=np.array([[1,0,off[0]],[0,1,off[1]],[0,0,1]])
    S=h3(CAM[n])@np.linalg.inv(h3(CAM[398]))
    P['M']=S@T@h3(AH[398])@G_extra(FG[0]+tilt,FG[1],FG[2],FG[3])
    return P


# keep the fingertips just past the flower's neck while the fingers are straight and curling (no overshoot)
import rig2 as _rig2
_neck390=np.array([705,262.0])
_pose_raw=pose_at
def _f2tip_x(P):
    J,_,_=_rig2.posed('F2',P['F2']); t=J[-1]; return (P['M']@np.array([t[0],t[1],1]))[0]
def _smin(a,b,k=12.0):
    return -k*np.logaddexp(-a/k,-b/k)
def pose_at(n):
    P=_pose_raw(n)
    if n>=398: return P
    nk=(CAM[n][:,:2]@_neck390+CAM[n][:,2])[0]
    cur=_f2tip_x(P)-nk
    tgt=_smin(cur,20.0)
    w=1.0 if n<=392 else float(np.clip((398-n)/6,0,1))**1.0
    dx=(tgt-cur)*w
    P['M']=np.array([[1,0,dx],[0,1,0],[0,0,1]])@P['M']
    return P

# v6: full-length fingers (rig3). Finger angles for the straight canonical fingers.
_Z={'F1':[0,0,0],'F2':[0,0,0],'F3':[0,0,0],'F4':[0,0,0]}
KEYS3=[(336,_Z),(378,_Z),(386,{'F1':[4,4,2],'F2':[4,6,4],'F3':[4,8,6],'F4':[4,8,6]}),
 (392,{'F1':[8,22,16],'F2':[14,40,30],'F3':[18,50,36],'F4':[18,52,36]}),
 (398,{'F1':[12,30,20],'F2':[20,52,36],'F3':[24,60,42],'F4':[24,62,42]})]
_pose_v5=pose_at
def pose_at(n):
    P=_pose_v5(n)
    fr=[k[0] for k in KEYS3]
    if n<=fr[0]: a=b=KEYS3[0]; t=0
    elif n>=fr[-1]: a=b=KEYS3[-1]; t=0
    else:
        i=max(j for j in range(len(fr)) if fr[j]<=n); a,b=KEYS3[i],KEYS3[i+1]; t=ease((n-a[0])/(b[0]-a[0]))
    for k in ['F1','F2','F3','F4']: P[k]=list(np.array(a[1][k])*(1-t)+np.array(b[1][k])*t)
    P['rig3']=True
    return P


if __name__=='__main__':
    import os; os.makedirs('/root/r21/out2',exist_ok=True)
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
        out=render(n,pose_at(n),bg,front_mask=PICK)
        cv2.imwrite(f'/root/r21/out2/{n:04d}.png',np.clip(out,0,255).astype(np.uint8)); print(n,flush=True)
