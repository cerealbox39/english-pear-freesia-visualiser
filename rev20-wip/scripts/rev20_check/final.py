import sys; sys.path.insert(0,'/root/r20/py')
from masks import *
from hollows import box_blur
A=np.load('/root/r20/A.npy'); F=np.load('/root/r20/F.npy')
_yy=np.arange(720,dtype=np.float32)[:,None]
TAPER=(430.0,465.0)

STEM_FIRST, STEM_LAST = 366, 409
def stem_frame(n, I=None, debug=False):
    if I is None: I=load(n)
    if not (STEM_FIRST<=n<=STEM_LAST): return I
    Aw=warp_ab(A[...,None].repeat(3,2)*255,390,n)[...,0]/255
    Fw=warp_ab(F,390,n)
    hm=erode(dilate(handmask(I),2),2)
    th=thumb_region(n)
    back=hm&~th
    wgt=dilate(back,2).astype(np.float32)
    wgt=box_blur(wgt,3)
    # crisp, smooth cut along the thumb outline (1px soft)
    thsoft=box_blur(th.astype(np.float32),3)
    wgt=np.clip(wgt*(1-thsoft)*1.0,0,1)
    a=(Aw*wgt)[...,None]
    out=a*Fw+(1-a)*I
    if debug: return out,back,th,Aw
    return out
