import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, cv2, json
from common import warp_rgba, frame20
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from paths import DATA
N=17
def fit(P,D,lam=8.0):
    acc=np.zeros((N,N,N,3)); ws=np.zeros((N,N,N))
    X=P/16.0; i0=np.clip(np.floor(X).astype(int),0,N-2); f=X-i0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2])
                ii=i0+np.array([dx,dy,dz])
                np.add.at(ws,(ii[:,0],ii[:,1],ii[:,2]),w); np.add.at(acc,(ii[:,0],ii[:,1],ii[:,2]),(D-P)*w[:,None])
    # offsets, shrink to global mean offset where little data
    g=(D-P).mean(0)
    return (acc+lam*g)/(ws[...,None]+lam)
def apply(P,lut):
    sh=P.shape; P=P.reshape(-1,3)
    X=np.clip(P/16.0,0,N-1-1e-6); i0=np.minimum(np.floor(X).astype(int),N-2); f=X-i0; out=np.zeros_like(P)
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2])
                out+=lut[i0[:,0]+dx,i0[:,1]+dy,i0[:,2]+dz]*w[:,None]
    return np.clip(P+out,0,255).reshape(sh)
if __name__=='__main__':
    G=json.load(open('/root/r21/geom.json')); A=np.array(G['AH']['390'])
    SP=cv2.imread('/root/r21/hand-pick-open-arm.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
    Ws=[]; Ds=[]
    pm=np.load(DATA+'/plantmask.npy')|np.load(DATA+'/plantmask2.npy')
    pm=cv2.dilate(pm.astype(np.uint8),np.ones((9,9),np.uint8))>0
    for n in [386,390,394,398]:
        Aw=np.array(G['AH'][str(n)])
        Wp=warp_rgba(SP,Aw); I=frame20(n)
        m=(cv2.erode((Wp[...,3]>254).astype(np.uint8),np.ones((5,5),np.uint8))>0)&~pm
        Ws.append(Wp[...,:3][m]); Ds.append(I[m])
    P=np.concatenate(Ws); D=np.concatenate(Ds)
    lut=fit(P,D); np.save('/root/r21/lut_hand.npy',lut)
    R=apply(P,lut); print('err before',np.abs(P-D).mean(),'after',np.abs(R-D).mean())
