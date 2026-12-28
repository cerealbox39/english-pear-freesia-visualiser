import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim import *
from scipy.optimize import minimize
n=398; bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
B=cv2.imread('/root/r21/f20/0399.png').astype(np.float32)
crop=(100,640,400,900); y0,y1,x0,x1=crop
Bc=B[y0:y1,x0:x1]
def skin(I):
    b,g,r=I[...,0],I[...,1],I[...,2]; return ((r>g+10)&(r>b+22)&(r>120)).astype(np.float32)
mB=skin(Bc)
P0=pose_at(398)
keys=['F1','F2','F3','F4','T']
def vec2pose(v):
    P={}; i=0
    for k in keys:
        L=len(P0[k]); P[k]=list(np.array(P0[k])+v[i:i+L]*10); i+=L
    g=np.array(P0['global']+(1.0,) if len(P0['global'])==3 else P0['global'])
    P['global']=(g[0]+v[i]*5, g[1]+v[i+1]*20, g[2]+v[i+2]*20, 1.0+v[i+3]*0.1)
    return P
def blur(x): return cv2.GaussianBlur(x,(0,0),3)
it=[0]
def obj(v):
    P=vec2pose(v)
    out,back,front=render(n,P,bg,True,crop)
    al=np.maximum(back[...,3],front[...,3])/255
    m=np.maximum(al,mB)
    d=np.abs(blur(out)-blur(Bc)).mean(-1)
    e=(d*m).sum()/m.sum()+ 30*np.abs(al-mB).mean()
    it[0]+=1
    if it[0]%25==0: print(it[0],round(e,3),flush=True)
    return e
nv=sum(len(P0[k]) for k in keys)+4
r=minimize(obj,np.zeros(nv),method='Powell',options={'maxfev':900,'xtol':1e-2,'ftol':1e-3})
print(r.fun,r.x)
P=vec2pose(r.x); print(P)
import json; json.dump({k:(list(map(float,v)) if not isinstance(v,tuple) else list(map(float,v))) for k,v in P.items()},open('/root/r21/pinch_fit.json','w'))
out=render(n,P,bg)
cv2.imwrite('/root/r21/fit.jpg',np.concatenate([render(n,P0,bg)[y0:y1,x0:x1],out[y0:y1,x0:x1],Bc],1).astype(np.uint8))
