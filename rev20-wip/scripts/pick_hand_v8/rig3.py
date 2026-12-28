# full-length fingers painted from the sprite's middle finger (one crisp donor strip), plus a clean palm cut at the knuckles
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, cv2
import rig2
from rig2 import SP, SPm, REG, CH, project, arcs, rot, sample
D=np.array(CH['F2'],float); DL=arcs(D)[-1]; DW=46.0
# straight canonical rest chains (base, direction deg, length, half width)
FIN={
 'F1':((1186,204),-24,268,44),
 'F2':((1236,254),-13,296,42),
 'F3':((1240,342),-3,272,39),
 'F4':((1262,436),7,222,34),
}
FR=[0.42,0.31,0.27]
def rest_chain(k):
    b,a,L,_=FIN[k]; u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
    pts=[np.array(b,float)]
    for f in FR: pts.append(pts[-1]+u*L*f)
    return np.array(pts)
def posed(k,ang):
    pts=rest_chain(k); Th=np.cumsum(np.radians(np.asarray(ang[:3],float)))
    J=[pts[0]]
    for i in range(3): J.append(J[i]+rot(Th[i])@(pts[i+1]-pts[i]))
    return np.array(J),Th
def strip_coords(k,h,ang):
    """posed hand-space points -> (s along finger 0..L, signed lateral l)"""
    pts=rest_chain(k); J,Th=posed(k,ang); acc=arcs(J); hw=FIN[k][3]
    S,_,_,_=project(h,J,extend_first=True,extend_last=True)
    b=0.5*hw
    def ss(e0,e1,x):
        t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
    a=[np.ones(S.shape)]+[ss(acc[i]-b,acc[i]+b,S) for i in range(1,3)]
    w=[a[i]-(a[i+1] if i+1<3 else 0) for i in range(3)]
    sl=np.zeros(h.shape)
    for i in range(3):
        ur=pts[i+1]-pts[i]; ur=ur/np.linalg.norm(ur); nr=np.array([-ur[1],ur[0]])
        v=(h-J[i])@rot(Th[i])
        r=pts[i]+v
        s_i=(r-pts[0])@ur; l_i=(r-pts[0])@nr
        sl=sl+w[i][...,None]*np.stack([s_i,l_i],-1)
    return sl
def donor_xy(s,l):
    """point on the middle-finger chain at arc s (scaled) and lateral l"""
    acc=arcs(D); seg=np.clip(np.searchsorted(acc,s)-1,0,len(D)-2)
    a=D[seg]; b=D[seg+1]; L=(acc[seg+1]-acc[seg])[...,None]; u=(b-a)/L; nr=np.stack([-u[...,1],u[...,0]],-1)
    return a+(s-acc[seg])[...,None]*u+l[...,None]*nr
DONOR=SPm*REG['F2'][...,None]
def finger_layer(k,h,ang):
    sl=strip_coords(k,h,ang); L=FIN[k][2]; hw=FIN[k][3]
    s=np.maximum(sl[...,0]*DL/L,6.0); l=sl[...,1]*DW/hw*0.92
    q=donor_xy(s,l)
    c=sample(DONOR,q)
    c[(sl[...,0]<-2.5*hw)]=0
    back=(sl[...,0]<0)
    c[back]=c[back]*sample(SP[...,3]/255.0,h)[back][...,None]
    return c
# palm: sprite minus fingers beyond a smooth knuckle line, minus thumb
H,W=SP.shape[:2]
KN=np.array([(1140,40),(1196,190),(1250,246),(1262,336),(1282,430),(1320,505),(1350,540)],float)
yy=np.arange(H)
xk=np.interp(yy,KN[:,1],KN[:,0],left=KN[0,0],right=1e9)
xx=np.arange(W)[None,:]
PALM=((xx<xk[:,None])|(yy[:,None]>470)).astype(np.float32)*(SP[...,3]/255.0)
PALM=PALM*(1-REG['T'])
PALM=cv2.GaussianBlur(PALM,(0,0),1.5)
def palm_layer(h):
    return sample(SPm,h)*sample(PALM,h)[...,None]
