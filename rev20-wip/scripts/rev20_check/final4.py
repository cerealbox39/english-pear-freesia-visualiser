import sys, json; sys.path.insert(0,'/root/r20/py')
from masks import *
from PIL import ImageDraw
from hollows import box_blur
oldA=np.load('/root/r20/oldA.npy'); oldA_nh=np.load('/root/r20/oldA_nohead.npy'); oldF=np.load('/root/r20/oldF.npy')
newA=np.load('/root/r20/newA.npy'); newF=np.load('/root/r20/newF.npy'); BG=np.load('/root/r20/BG.npy')
OFF={int(k):v for k,v in json.load(open('/root/r20/plant2_offsets.json')).items()}
OFFT={int(k):v for k,v in json.load(open('/root/r20/plant2_offsets_top.json')).items()}
for n in range(409,470): P[n]=P[408]
FIRST, SWITCH, SETTLE, JUMP, LAST = 348, 410, 418, 429, 457
FADE0=446
TIP_R=55
_ys,_xs=np.nonzero(newA>0); _cy,_cx=_ys.mean(),_xs.mean()
YY,XX=np.mgrid[0:720,0:1280]
def place(A,F,s,dx,dy):
    k=1/s; c=(k,0,_cx-(_cx+dx)*k, 0,k,_cy-(_cy+dy)*k)
    Ai=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).transform((1280,720),Image.AFFINE,c,resample=Image.BILINEAR)
    Fi=Image.fromarray(np.clip(F,0,255).astype(np.uint8)).transform((1280,720),Image.AFFINE,c,resample=Image.BILINEAR)
    return np.asarray(Ai).astype(np.float32)/255, np.asarray(Fi).astype(np.float32)
def thumb_full(n):
    if n<=398: return thumb_region(n)
    return polymask(POL[min(n,449)])
def tip_of(n):
    if n<=398:
        ys,xs=EDG[n]; return (xs[0]+22, ys[0]+12)
    p=np.array(POL[min(n,449)]); return tuple(p[np.argmin(p[:,1])]+np.array([5,25]))
def front_region(n, I=None):
    # the whole thumb is in front of the plant; its edge is snapped to the painted outline, outline stroke included
    # open hand (reach): only the thumb and the palm beside it are in front; every finger goes behind the stem.
    # closed pinch (13.30s on): thumb plus the pale back of the hand are in front.
    from thumbedge import near_hand, thumb_snap
    if n<=398: return dilate(thumb_snap(n,I),1)
    return dilate(near_hand(n,I),1)
def _hull(pts):
    pts=sorted(set(map(tuple,pts)))
    if len(pts)<3: return pts
    def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[];up=[]
    for p in pts:
        while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up)>=2 and cross(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
def flower_mask(I, n, hm=None):
    """the held flower: convex hull of the white petals near the thumb tip, minus the hand"""
    tx,ty=tip_of(n)
    near=((XX-tx)**2+(YY-ty)**2)<130**2
    mn=I.min(-1); mx=I.max(-1); b,g=I[...,2],I[...,1]
    white=(mn>170)&((mx-mn)<70)&(b>0.88*g)&near
    lab,k=components(erode(white,1))
    if k==0: return np.zeros_like(white)
    sz=np.bincount(lab.ravel()); sz[0]=0
    keep=np.isin(lab,[i for i in range(1,k+1) if sz[i]>=max(40,0.15*sz.max())])
    ys,xs=np.nonzero(keep)
    h=_hull(np.stack([xs,ys],1))
    im=Image.new('L',(1280,720),0); ImageDraw.Draw(im).polygon([tuple(map(int,p)) for p in h],fill=255)
    m=np.asarray(im)>127
    m=dilate(m,5)
    if hm is not None: m&=~erode(hm,2)
    return m
def drop_slivers(a, fr, hm):
    """remove visible plant bits that only peek out along the edge of the thumb or hand: they read as growing out of it"""
    vis=a>0.25
    if not vis.any(): return a
    near=dilate(fr,6)&~fr
    lab,k=components(vis&hm)
    out=a.copy()
    for i in range(1,k+1):
        m=lab==i; sz=int(m.sum())
        if sz<40 or (near[m].mean()>0.6 and sz<900):
            out[dilate(m,1)&hm]=0
    return out
def settled(n):
    """leftover plant after the snap: lifted with the pull at 410, settles back into the ground by SETTLE"""
    s0,dx0,dy0=OFF[410][1:4]
    t=float(np.clip((n-SWITCH)/(SETTLE-SWITCH),0,1)); t=t*t*(3-2*t)
    return (s0+(1-s0)*t, dx0*(1-t), dy0*(1-t))
def plant_frame(n, I=None):
    if I is None: I=load(n)
    if n<FIRST or n>LAST: return I
    hm=dilate(erode(handmask(I),3),3)   # drop pinkish specks on buds and petals
    hm=erode(dilate(hm,2),2)
    fr=front_region(n,I)
    frs=box_blur(fr.astype(np.float32),3)
    if n<SWITCH:
        back=hm&~fr
        wgt=np.clip(box_blur(dilate(back,2).astype(np.float32),3)*(1-frs),0,1)
        src=oldA if n<399 else oldA_nh
        Aw=warp_ab(src[...,None].repeat(3,2)*255,390,n)[...,0]/255; Fw=warp_ab(oldF,390,n)
        a=drop_slivers(Aw*wgt,fr,hm)[...,None]; return a*Fw+(1-a)*I
    fl=flower_mask(I,n,hm); fls=box_blur(fl.astype(np.float32),3)
    out=I.copy()
    if SWITCH<n<JUMP:
        # remove rev19's copy of the plant that slides along with the hand
        Ad,_=place(newA,newF,*OFFT[n][1:4])
        ys_,xs_=np.nonzero(Ad>0.05)
        zone=np.zeros_like(hm); zone[max(0,ys_.min()-30):ys_.max()+30, max(0,xs_.min()-30):xs_.max()+30]=True
        differs=zone&(np.abs(I-BG).max(-1)>14)
        drag=(dilate(Ad>0.05,4)|dilate(differs,2))&zone&~dilate(hm,2)&~fl
        out[drag]=BG[drag]
    Ap,Fp=place(newA,newF,*settled(n))
    # after the snap the hand lifts toward the camera, so the plant left in the ground is behind the whole hand.
    # the part over the curled fingers fades out over 6 frames as the pull starts, then stays hidden.
    fade=float(np.clip(1-(n-SWITCH+1)/6.0,0,1))
    wgt=np.where(dilate(hm,1),fade,1.0)*(1-frs)*(1-fls)
    a=drop_slivers(Ap*wgt,fr,hm)[...,None]
    return a*Fp+(1-a)*out
