import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, cv2, json
from PIL import Image, ImageDraw
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from paths import DATA
SV=DATA
PM=(np.load(f'{SV}/plantmask.npy')|np.load(f'{SV}/plantmask2.npy'))
POL={int(k):v for k,v in json.load(open(f'{SV}/thumb_polys.json')).items()}
poly399=[(735,244),(752,242),(770,250),(780,270),(780,300),(770,320),(760,340),(745,370),(735,400),(728,430),(722,460),(715,500),(710,560),(560,560),(560,432),(600,430),(620,420),(640,410),(655,395),(665,380),(675,360),(683,340),(690,320),(697,300),(705,285),(712,268),(720,256)]
for n in range(399,403): POL[n]=poly399
K=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def dil(m,r): return cv2.dilate(m.astype(np.uint8),K(r))>0 if r>0 else m
def ero(m,r): return cv2.erode(m.astype(np.uint8),K(r))>0 if r>0 else m
def bblur(a,k): return cv2.blur(a.astype(np.float32),(k,k))
def handmask(I):
    b,g,r=I[...,0],I[...,1],I[...,2]; return (r>g+10)&(r>b+22)&(r>120)
def polymask(poly):
    im=Image.new('L',(1280,720),0); ImageDraw.Draw(im).polygon([tuple(p) for p in poly],fill=255); return np.asarray(im)>127
def thumb_snap(n,I,band=7):
    R0=polymask(POL[min(n,449)]); hm=handmask(I); G=bblur(I[...,1],3)
    core=ero(R0,band)&hm; behind=hm&~dil(R0,band)
    if core.sum()<50 or behind.sum()<50: return R0
    T=0.5*(np.median(G[core])+np.median(G[behind]))
    ring=dil(R0,band)&~ero(R0,band); cand=(ring&(G>=T)&hm)|ero(R0,band)
    cur=ero(R0,band)
    for _ in range(band*2+2):
        nx=dil(cur,1)&cand
        if (nx==cur).all(): break
        cur=nx
    cur=ero(dil(cur,2),2); cur=dil(ero(cur,1),1)
    return cur|ero(R0,band)
def near_hand(n,I,R=7):
    th=thumb_snap(n,I); hm=handmask(I); hm=ero(dil(hm,2),2); G=bblur(I[...,1],9)
    core=ero(th,7)&hm; t_in=np.median(G[core]) if core.sum()>50 else 190
    behind=hm&~dil(th,7); t_out=np.percentile(G[behind],30) if behind.sum()>50 else 160
    T=0.55*t_in+0.45*t_out; light=hm&(G>=T); big=dil(ero(light,R),R)
    k,lab,st,_=cv2.connectedComponentsWithStats(big.astype(np.uint8)); keep=np.zeros_like(big)
    for i in range(1,k):
        if st[i,4]>3000 or (st[i,4]>300 and (lab==i)[th].any()): keep|=lab==i
    keep=ero(dil(keep,6),6)
    return (th|keep)&dil(hm,2)
# leftover plant layer in frame-390 coords: whole plant minus the picked flower head
B390=cv2.imread('/root/r21/bg/0390.png').astype(np.float32)
mn=B390.min(-1); mx=B390.max(-1)
white=PM&(mn>165)&((mx-mn)<70)
k,lab,st,cen=cv2.connectedComponentsWithStats(ero(white,1).astype(np.uint8))
big=1+np.argmax(st[1:,4]); head=dil(lab==big,10)
LA=cv2.GaussianBlur((PM&~head).astype(np.float32),(0,0),0.7); LC=B390
def place(n_prev_A, I, hm):
    pass
def gray(x): return cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
LG=gray(LC)
def fit_place(I, A0):
    hm=dil(handmask(I),5)
    best=None
    T0=cv2.warpAffine(LG,A0,(1280,720)); M0=cv2.warpAffine(LA,A0,(1280,720))
    D=np.eye(2,3,dtype=np.float32)
    m=((M0>0.6)&~hm).astype(np.uint8)
    if m.sum()<400: return A0,0.0,int(m.sum())
    try:
        cc,D=cv2.findTransformECC(cv2.GaussianBlur(T0,(0,0),1.2),cv2.GaussianBlur(gray(I),(0,0),1.2),D,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7),m,1)
    except cv2.error: return A0,0.0,int(m.sum())
    A=(np.vstack([D,[0,0,1]])@np.vstack([A0,[0,0,1]]))[:2]
    return A,cc,int(m.sum())
def coarse(I, A0):
    hm=dil(handmask(I),5); g=gray(I); best=(-9,A0)
    for dy in range(-70,21,3):
        for dx in range(-12,13,3):
            A=A0.copy(); A[0,2]+=dx; A[1,2]+=dy
            T=cv2.warpAffine(LG,A,(1280,720)); M=(cv2.warpAffine(LA,A,(1280,720))>0.6)&~hm
            if M.sum()<300: continue
            a=T[M]-T[M].mean(); b=g[M]-g[M].mean(); c=(a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6)
            if c>best[0]: best=(c,A)
    return best
if __name__=='__main__':
    F='/root/r21/all'
    A=np.eye(2,3); res={}
    for n in range(404,476):
        I=cv2.imread(f'{F}/{n:04d}.png').astype(np.float32)
        if n in (404,410): c0,A=coarse(I,A)
        A,cc,np_=fit_place(I,A)
        res[n]=A.tolist(); print(n,round(cc,3),np_,np.round(A,3).tolist(),flush=True)
    json.dump(res,open('/root/r21/leftover_place.json','w'))
