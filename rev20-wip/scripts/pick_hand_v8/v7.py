import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim2 import *          # pose_at (path M), PICK, render helpers, CAM
import rig2
from common import warp_rgba, over
from leftover import handmask, dil, ero
OPEN=cv2.imread('/root/r21/hand-pick-open-arm.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
HALF=cv2.imread('/root/r21/hand-pick-half-arm.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
LUT=np.load('/root/r21/lut_hand.npy')
from lut import apply as lut_apply
# masks in sprite space: which painted pixels are fingers (behind the stalk)
FING_OPEN=np.clip(rig2.REG['F1']+rig2.REG['F2']+rig2.REG['F3']+rig2.REG['F4'],0,1)
FING_HALF=np.zeros(HALF.shape[:2],np.uint8)
cv2.fillPoly(FING_HALF,[np.array([(1200,300),(1380,288),(1425,330),(1405,400),(1335,470),(1270,462),(1208,420)],np.int32)],1)
cv2.fillPoly(FING_HALF,[np.array([(1478,372),(1545,372),(1560,450),(1530,525),(1478,520)],np.int32)],1)
FING_HALF=cv2.GaussianBlur(FING_HALF.astype(np.float32),(0,0),2)
THUMB_HALF=np.zeros(HALF.shape[:2],np.uint8)
cv2.fillPoly(THUMB_HALF,[np.array([(1290,545),(1365,565),(1470,525),(1548,335),(1542,280),(1505,262),(1468,300),(1400,400),(1325,480)],np.int32)],1)
THUMB_HALF=cv2.GaussianBlur(THUMB_HALF.astype(np.float32),(0,0),2)
from leftover import head as HEADM
HEADF=(HEADM.astype(np.float32)*PICK)
def colour(rgb): return lut_apply(rgb,LUT)
def compose(n, spr, fmask, M, bg, thumb=None):
    W=cv2.warpAffine(spr,M[:2],(1280,720),flags=cv2.INTER_CUBIC,borderValue=0)
    W[...,:3]=np.where(W[...,3:4]>1,colour(np.clip(W[...,:3],0,255)),0)
    fm=cv2.warpAffine(fmask,M[:2],(1280,720),flags=cv2.INTER_LINEAR)
    a=np.clip(W[...,3:4]/255,0,1)
    out=bg*(1-a)+W[...,:3]*a
    # picked stalk in front of the fingers only
    pa=cv2.warpAffine(PICK,CAM[n],(1280,720),flags=cv2.INTER_LINEAR)
    pa=cv2.GaussianBlur(pa,(0,0),0.6)*np.clip(fm,0,1)
    pa=np.maximum(pa,cv2.warpAffine(PICK,CAM[n],(1280,720))*(1-a[...,0]))  # outside the hand
    out=out*(1-pa[...,None])+bg*pa[...,None]
    if thumb is not None:
        tm=cv2.warpAffine(thumb,M[:2],(1280,720),flags=cv2.INTER_LINEAR)
        ha=cv2.warpAffine(HEADF,CAM[n],(1280,720),flags=cv2.INTER_LINEAR)*(1-np.clip(tm,0,1))
        out=out*(1-ha[...,None])+bg*ha[...,None]
    return out
def M_open(n):
    P=pose_at(n)
    return P['M']
