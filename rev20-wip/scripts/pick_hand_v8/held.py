import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from postsnap import *   # G (ground), LA, LC, head, near_hand, flower_hold, handmask, C600, REG
from track_hand import silh
HT=json.load(open('/root/r21/handtrack.json'))
H={int(k):np.array(v) for k,v in HT['H'].items()}; GT={int(k):np.array(v) for k,v in HT['G'].items()}
def h3(A): return np.vstack([A,[0,0,1]])
I409=cv2.imread('/root/r21/all/0409.png').astype(np.float32)
S409=dil(silh(I409),3)
# held piece: everything of the plant (minus flower head) that overlaps the hand at the snap
cut=cv2.GaussianBlur(S409.astype(np.float32),(0,0),1.0)
_rest=(LA>0.3)&(cut<0.5)
_k,_lab,_st,_=cv2.connectedComponentsWithStats(_rest.astype(np.uint8),connectivity=8)
_stub=np.zeros_like(_rest)
for _i in range(1,_k):
    if _st[_i,1]+_st[_i,3]>=440: _stub|=_lab==_i
_stubs=cv2.GaussianBlur(dil(_stub,1).astype(np.float32),(0,0),0.7)*(1-cut)
SA=LA*_stubs; PA=LA*(1-_stubs)        # stub left in the ground / everything else comes up with the hand
Fm=np.load('/root/r21/F428_429.npy'); J=(h3(Fm)@h3(H[428]))[:2]
F19=cv2.imread('/root/r21/f19/0409.png').astype(np.float32)
_sh=silh(I409)
_shown=(np.abs(I409-F19).max(-1)>22)&_sh&(LA>0.3)
_shown=ero(dil(_shown,2),1)
VIS409=cv2.GaussianBlur((_shown|~dil(_sh,1)).astype(np.float32),(0,0),0.8)
I429=cv2.imread('/root/r21/all/0429.png').astype(np.float32)
_s429=silh(I429)
_poly=np.array([[781,190],[682,414],[700,470],[800,470],[815,300],[800,230]],np.int32)
_pm=np.zeros((720,1280),np.uint8); cv2.fillPoly(_pm,[_poly],1)
_curl=(_pm>0)&_s429&~dil(near_hand(429,I429),2)
VIS429=np.zeros((720,1280),np.float32)  # option: stems stay inside the closed hand after the pose change
def piece_T(n):
    if n<=428: return H[n]
    return (h3(GT[n])@h3(J))[:2]
def warpA(A,M): return cv2.warpAffine(A,M,(1280,720),flags=cv2.INTER_LINEAR,borderValue=0)
def compose(n):
    I=cv2.imread(f'/root/r21/all/{n:04d}.png').astype(np.float32)
    hm=dil(ero(handmask(I),2),2); hm=ero(dil(hm,3),3)
    fl=flower_hold(I,hm)
    if n>=452:
        mn_=I.min(-1); mx_=I.max(-1); wb=(mn_>150)&((mx_-mn_)<80)
        k_,lab_,st_,_=cv2.connectedComponentsWithStats(wb.astype(np.uint8))
        fl=fl|dil(np.isin(lab_,[i for i in range(1,k_) if st_[i,4]>350]),5)
    # remove rev19's redrawn leftover plant
    diff=np.abs(I-G).max(-1)>18
    erase=dil(REG&diff&~dil(hm,2)&~fl,2)&REG&~hm&~fl
    out=I.copy(); out[erase]=G[erase]
    # stub left in the ground: behind the whole hand and the held flower
    a=SA*(~dil(hm,1))*(~fl)
    out=out*(1-a[...,None])+LC*a[...,None]
    # held piece is glued to the hand painting (same pixels of the hand stay in front of it)
    if n<=428:
        M=H[n]; Pa=warpA(PA,M); Pc=warpA(LC,M); vis=warpA(VIS409,M)
    else:
        M=(h3(GT[n])@h3(J))[:2]; Pa=warpA(PA,M); Pc=warpA(LC,M); vis=warpA(VIS429,GT[n])
    a=Pa*vis*(~fl)
    out=out*(1-a[...,None])+Pc*a[...,None]
    keep=np.ones((720,1280),np.float32)
    if n>=516: keep[149-8:572+8,498-8:777+8]=0
    if n>=556: keep*=(np.abs(I-C600).max(-1)>28)
    keep=cv2.GaussianBlur(keep,(0,0),2)[...,None]
    return I+(out-I)*keep
