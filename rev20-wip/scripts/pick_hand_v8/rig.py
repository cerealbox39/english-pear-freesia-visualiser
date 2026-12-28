import numpy as np, cv2
SP=cv2.imread('/root/r21/hand-pick-open-arm.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
SPb=cv2.GaussianBlur(SP,(0,0),0.6)
# premultiply
SPm=SPb.copy(); SPm[...,:3]*=SPm[...,3:4]/255.0
CH={
 'F1':[(1186,204),(1286,147),(1379,111),(1441,86)],
 'F2':[(1236,254),(1350,226),(1450,215),(1528,215)],
 'F3':[(1236,349),(1310,334),(1404,354),(1455,373)],
 'F4':[(1262,440),(1312,458),(1366,452),(1404,440)],
 'T': [(1361,519),(1464,426),(1580,348)],
}
RAD={'F1':42,'F2':40,'F3':38,'F4':34,'T':55}
ORDER=['F1','F2','F3','F4','T']
def seg_proj(P, a, b):
    d=b-a; L=np.hypot(*d); u=d/L
    t=((P-a)@u); tc=np.clip(t,0,L)
    q=a+tc[...,None]*u; dist=np.hypot(*(P-q).T) if P.ndim==2 else np.linalg.norm(P-q,axis=-1)
    return t, tc, dist, L
def chain_param(P, pts):
    """arc parameter s (can be <0 before first joint / > end), distance to chain"""
    pts=np.array(pts,float); best=np.full(P.shape[:-1],1e9); s=np.zeros(P.shape[:-1]); acc=0
    n=len(pts)-1
    for i in range(n):
        t,tc,dist,L=seg_proj(P,pts[i],pts[i+1])
        tt=t.copy()
        if i>0: tt=np.maximum(tt,0)
        if i<n-1: tt=np.minimum(tt,L)
        # distance with extension for first/last segment
        u=(pts[i+1]-pts[i])/L; q=pts[i]+tt[...,None]*u; dd=np.linalg.norm(P-q,axis=-1)
        m=dd<best; best=np.where(m,dd,best); s=np.where(m,acc+tt,s); acc+=L
    return s,best
def arcs(pts):
    pts=np.array(pts,float); L=np.hypot(*np.diff(pts,axis=0).T); return np.concatenate([[0],np.cumsum(L)])
# region labels in sprite space (only for the hand area)
H,W=SP.shape[:2]
Y0,Y1,X0,X1=40,760,1000,1636
yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32)
Pgrid=np.stack([xx,yy],-1)
al=SP[Y0:Y1,X0:X1,3]>4
dists={}; sparam={}
for k in ORDER:
    s,d=chain_param(Pgrid,CH[k]); dists[k]=d; sparam[k]=s
D=np.stack([dists[k] for k in ORDER]); nearest=D.argmin(0)
LAB=np.zeros(al.shape,np.int8)  # 0 palm, 1..5
for i,k in enumerate(ORDER):
    m=al&(nearest==i)&(dists[k]<RAD[k])&(sparam[k]>=0)
    LAB[m]=i+1
def region_mask_full(k):
    i=ORDER.index(k)+1
    M=np.zeros((H,W),np.float32); M[Y0:Y1,X0:X1]=(LAB==i)
    return M
REG={k:region_mask_full(k) for k in ORDER}
REG['P']=np.clip(1-sum(REG[k] for k in ORDER),0,1)
def rot(a):
    c,s=np.cos(a),np.sin(a); return np.array([[c,-s],[s,c]])
class Bones:
    def __init__(self,k,angles,lens=None):
        pts=np.array(CH[k],float); n=len(pts)-1
        self.k=k; self.pts=pts; self.s=arcs(pts); self.b=0.35*RAD[k]
        lens=lens or [1]*n
        Th=np.cumsum(np.radians(angles[:n]))
        self.R=[rot(t) for t in Th]; self.J=[pts[0]]; self.u=[]; self.L=lens
        for i in range(n):
            d=pts[i+1]-pts[i]; u=d/np.linalg.norm(d); self.u.append(u)
            self.J.append(self.J[i]+self.R[i]@(d*lens[i]))
    def T(self,i,q):  # q (...,2)
        u=self.u[i]; v=q-self.pts[i]; a=v@u; across=v-a[...,None]*u
        vs=across+(a*self.L[i])[...,None]*u
        return self.J[i]+vs@self.R[i].T
    def weights(self,q):
        s,_=chain_param(q,self.pts); b=self.b
        def ss(e0,e1,x):
            t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
        a=[ss(0,2*b,s)]+[ss(self.s[i]-b,self.s[i]+b,s) for i in range(1,len(self.pts)-1)]
        w=[1-a[0]]+[a[i]-a[i+1] for i in range(len(a)-1)]+[a[-1]]
        return w  # palm, bone0..
    def F(self,q):
        w=self.weights(q); out=w[0][...,None]*q
        for i in range(len(self.pts)-1): out=out+w[i+1][...,None]*self.T(i,q)
        return out,w
    def inverse(self,qp,iters=8):
        """qp: target points (N,2) in rest-hand space; returns best rest coords and validity"""
        best=np.full(qp.shape,np.nan); err_best=np.full(qp.shape[0],1e9)
        n=len(self.pts)-1
        inits=[qp]+[ (qp-self.J[i])@self.R[i] /1.0 + self.pts[i] for i in range(n)]
        for q in inits:
            q=q.copy()
            for it in range(iters):
                f,w=self.F(q); r=qp-f
                # dominant bone rotation
                W=np.stack(w,0); dom=W.argmax(0)
                Rs=np.stack([np.eye(2)]+self.R,0)[dom]
                q=q+np.einsum('nji,nj->ni',Rs,r)
            f,_=self.F(q); e=np.linalg.norm(qp-f,axis=-1)
            # prefer valid inside region
            m=e<err_best-1e-3
            best[m]=q[m]; err_best[m]=e[m]
        return best,err_best
def sample(img,q):
    mx=q[...,0].astype(np.float32); my=q[...,1].astype(np.float32)
    return cv2.remap(img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
