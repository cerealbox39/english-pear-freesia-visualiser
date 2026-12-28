import sys, json; sys.path.insert(0,'/root/r20/py')
from masks import *
from hollows import box_blur
oldA=np.load('/root/r20/oldA.npy'); oldA_nh=np.load('/root/r20/oldA_nohead.npy'); oldF=np.load('/root/r20/oldF.npy')
newA=np.load('/root/r20/newA.npy'); newF=np.load('/root/r20/newF.npy')
OFF={int(k):v for k,v in json.load(open('/root/r20/plant2_offsets.json')).items()}
for n in range(409,460): P[n]=P[408]
FIRST, SWITCH, JUMP, LAST = 348, 410, 429, 457
FADE0=446  # hand has moved off the plant; the last bud-over-fingertip overlap fades out by LAST
_ys,_xs=np.nonzero(newA>0); _cy,_cx=_ys.mean(),_xs.mean()
def shift_layer(A,F,s,dx,dy):
    # place plate2 layer scaled by s about its centre and shifted (follows rev19's own plant motion)
    k=1/s; coeffs=(k,0,_cx-(_cx+dx)*k, 0,k,_cy-(_cy+dy)*k)
    Ai=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).transform((1280,720),Image.AFFINE,coeffs,resample=Image.BILINEAR)
    Fi=Image.fromarray(np.clip(F,0,255).astype(np.uint8)).transform((1280,720),Image.AFFINE,coeffs,resample=Image.BILINEAR)
    return np.asarray(Ai).astype(np.float32)/255, np.asarray(Fi).astype(np.float32)
def front_region(n):
    return thumb_region(n) if n<=398 else polymask(POL[n])
def plant_frame(n, I=None):
    if I is None: I=load(n)
    if n<FIRST or n>LAST: return I
    hm=erode(dilate(handmask(I),2),2)
    th=front_region(n) if n<=449 else polymask(POL[449]); back=hm&~th
    wgt=box_blur(dilate(back,2).astype(np.float32),3)
    wgt=np.clip(wgt*(1-box_blur(th.astype(np.float32),3)),0,1)
    if n<SWITCH:
        # from the pinch pose (399) the held flower head is left exactly as rev19 draws it, so nothing pops at the snap (410)
        src=oldA if n<399 else oldA_nh
        Aw=warp_ab(src[...,None].repeat(3,2)*255,390,n)[...,0]/255; Fw=warp_ab(oldF,390,n)
    elif n<JUMP:
        _,s,dx,dy,_=OFF[n]; Aw,Fw=shift_layer(newA,newF,s,dx,dy)
    else:
        Aw,Fw=newA,newF
    if n>=FADE0: wgt=wgt*float(np.clip((LAST+1-n)/(LAST+1-FADE0),0,1))
    a=(Aw*wgt)[...,None]
    return a*Fw+(1-a)*I
