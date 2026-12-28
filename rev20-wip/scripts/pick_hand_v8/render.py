import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, cv2, json
import rig2
import rig3
from lut import apply as lut_apply
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from paths import DATA
G=json.load(open('/root/r21/geom.json'))
AH={int(k):np.array(v) for k,v in G['AH'].items()}; CAM={int(k):np.array(v) for k,v in G['CAM'].items()}
LUT=np.load('/root/r21/lut_hand.npy')
PM=(np.load(DATA+'/plantmask.npy')|np.load(DATA+'/plantmask2.npy')).astype(np.float32)
def h3(A): return np.vstack([A,[0,0,1]])
def G_extra(tilt_deg, dx=0, dy=0, sc=1.0, pivot=(1250,600)):
    a=np.radians(tilt_deg); c,s=np.cos(a)*sc,np.sin(a)*sc; px,py=pivot
    return np.array([[c,-s,px-c*px+s*py+dx],[s,c,py-s*px-c*py+dy],[0,0,1]])
def over_pm(dst,src):  # premultiplied src over premultiplied dst (rgba)
    a=src[...,3:4]/255.0
    return src+dst*(1-a)
def colour(layer):
    a=layer[...,3:4]; rgb=np.where(a>0.5,layer[...,:3]/np.maximum(a,1e-3)*255.0,0)
    rgb=lut_apply(rgb,LUT)
    return np.concatenate([rgb*a/255.0,a],-1)
def render(n, pose, bg, return_layers=False, crop=None, front_mask=None):
    M=pose['M'] if 'M' in pose else h3(AH[n])@G_extra(*pose.get('global',(0,0,0)))
    Mi=np.linalg.inv(M)
    if crop is None: crop=(0,720,0,1280)
    y0,y1,x0,x1=crop
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float64)
    h=np.stack([Mi[0,0]*xx+Mi[0,1]*yy+Mi[0,2], Mi[1,0]*xx+Mi[1,1]*yy+Mi[1,2]],-1)
    back=np.zeros(yy.shape+(4,),np.float32)
    for k in pose.get('order',['F1','F2','F3','F4']):
        L=rig3.finger_layer(k,h,pose[k]) if pose.get('rig3') else rig2.finger_layer(k,h,pose[k],pose.get(k+'_len'))
        back=over_pm(back,L)
    front=rig3.palm_layer(h) if pose.get('rig3') else rig2.palm_layer(h)
    front=over_pm(front,rig2.thumb_layer(h,pose['T'],pose.get('T_len')))
    back=colour(back); front=colour(front)
    bg=bg[y0:y1,x0:x1]; out=bg.astype(np.float32).copy()
    out=out*(1-back[...,3:4]/255)+back[...,:3]
    # plant in front of the back fingers (original painted pixels from the background)
    pa=cv2.warpAffine(front_mask if front_mask is not None else PM,CAM[n],(1280,720),flags=cv2.INTER_LINEAR)
    pa=cv2.GaussianBlur(pa,(0,0),0.7)[y0:y1,x0:x1,None]*pose.get('plant_front',1.0)
    out=out*(1-pa)+bg*pa
    out=out*(1-front[...,3:4]/255)+front[...,:3]
    if return_layers: return out,back,front
    return out
REST={'F1':[0,0,0],'F2':[0,0,0],'F3':[0,0,0],'F4':[0,0,0],'T':[0,0]}
if __name__=='__main__':
    n=390; bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
    out=render(n,REST,bg)
    ref=cv2.imread(f'/root/r21/f20/{n:04d}.png')
    cv2.imwrite('/root/r21/rest_test.jpg',np.concatenate([out,ref],1)[80:680,300:2260 if False else 1000].astype(np.uint8) if False else np.concatenate([out[80:680,350:950],ref[80:680,350:950]],1).astype(np.uint8))
