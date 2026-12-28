import numpy as np, cv2
SP=cv2.imread('/root/r21/hand-pick-open-arm.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
SPb=cv2.GaussianBlur(SP,(0,0),0.7)
SPm=SPb.copy(); SPm[...,:3]*=SPm[...,3:4]/255.0   # premultiplied
H,W=SP.shape[:2]
CH={
 'F1':[(1186,204),(1286,147),(1379,111),(1441,86)],
 'F2':[(1236,254),(1350,226),(1450,215),(1528,215)],
 'F3':[(1236,345),(1318,342),(1398,378),(1452,404)],
 'F4':[(1262,440),(1318,446),(1372,452),(1418,448)],
 'T': [(1361,519),(1464,426),(1580,348)],
}
RAD={'F1':44,'F2':42,'F3':38,'F4':38,'T':56}
SVIS={'F3':None,'F4':None}   # filled below (arc where thumb starts hiding the finger)
FING=['F1','F2','F3','F4']
def arcs(pts):
    pts=np.array(pts,float); L=np.hypot(*np.diff(pts,axis=0).T); return np.concatenate([[0],np.cumsum(L)])
def project(P, pts, extend_first=True, extend_last=True):
    """nearest point on polyline. returns s (arc), seg index, signed lateral l, dist"""
    pts=np.array(pts,float); n=len(pts)-1; acc=arcs(pts)
    best=np.full(P.shape[:-1],1e18); S=np.zeros(P.shape[:-1]); I=np.zeros(P.shape[:-1],int); Lat=np.zeros(P.shape[:-1])
    for i in range(n):
        a=pts[i]; d=pts[i+1]-a; L=np.hypot(*d); u=d/L; nrm=np.array([-u[1],u[0]])
        v=P-a; t=v@u
        lo=-1e9 if (i==0 and extend_first) else 0; hi=1e9 if (i==n-1 and extend_last) else L
        tc=np.clip(t,lo,hi); q=a+tc[...,None]*u; dd=np.linalg.norm(P-q,axis=-1)
        m=dd<best-1e-9
        best=np.where(m,dd,best); S=np.where(m,acc[i]+tc,S); I=np.where(m,i,I); Lat=np.where(m,v@nrm,Lat)
    return S,I,Lat,best
# ---------------- region labels (rest sprite space) ----------------
Y0,Y1,X0,X1=30,780,1000,1636
yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); Pg=np.stack([xx,yy],-1)
alpha=SP[Y0:Y1,X0:X1,3]>3
pr={k:project(Pg,CH[k],extend_first=True,extend_last=False) for k in CH}
LAB=np.zeros(alpha.shape,np.int8)
D=np.stack([pr[k][3] for k in FING+['T']]); near=D.argmin(0)
thumb=alpha&(pr['T'][0]>=-5)&((pr['T'][3]<RAD['T'])|((near==4)&(pr['T'][3]<RAD['T']+28)))
LAB[thumb]=5
for i,k in enumerate(FING):
    m=alpha&~thumb&(near==i)&(pr[k][3]<RAD[k]+30)&(pr[k][0]>=0)
    LAB[m]=i+1

# smooth label boundaries (removes stair steps between neighbouring fingers)
_oh=np.stack([(LAB==v).astype(np.float32) for v in range(6)],-1)
_oh=np.stack([cv2.GaussianBlur(_oh[...,v],(0,0),2.5) for v in range(6)],-1)
_lab2=_oh.argmax(-1).astype(np.int8); _lab2[~alpha]=0
LAB=_lab2
def fullmask(v):
    M=np.zeros((H,W),np.float32); M[Y0:Y1,X0:X1]=(LAB==v); return M
REG={k:fullmask(i+1) for i,k in enumerate(FING)}; REG['T']=fullmask(5)
REG['P']=np.clip(1-sum(REG[k] for k in ['F1','F2','F3','F4','T']),0,1)
# soften region edges a touch (sub-pixel)
pass
# visible arc for fingers that run under the thumb: max s of own labelled pixels near the axis
for k in ['F3','F4']:
    i=FING.index(k)+1
    s,_,lat,_=pr[k]; m=(LAB==i)&(np.abs(lat)<8)
    SVIS[k]=float(np.percentile(s[m],99.5))
def rot(a):
    c,s=np.cos(a),np.sin(a); return np.array([[c,-s],[s,c]])
def posed(k, ang, lens=None):
    pts=np.array(CH[k],float); n=len(pts)-1; lens=lens or [1.0]*n
    Th=np.cumsum(np.radians(np.asarray(ang[:n],float)))
    J=[pts[0]]
    for i in range(n): J.append(J[i]+rot(Th[i])@((pts[i+1]-pts[i])*lens[i]))
    return np.array(J),Th,lens
def rest_from_posed(k, h, ang, lens=None):
    """posed hand-space points -> rest sprite coords. Inverse bone maps blended by arc position on the posed
    chain (palm = identity before the first joint), so bends stay continuous with no wedges or gaps."""
    pts=np.array(CH[k],float); n=len(pts)-1
    J,Th,lens=posed(k,ang,lens)
    S,I,Lat,dist=project(h,J,extend_first=True,extend_last=True)
    acc=arcs(J); b=0.45*RAD[k]
    def ss(e0,e1,x):
        t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
    a=[ss(0.0,2.2*b,S)]+[ss(acc[i]-b,acc[i]+b,S) for i in range(1,n)]
    w=[1-a[0]]+[a[i]-a[i+1] for i in range(n-1)]+[a[-1]]
    out=w[0][...,None]*h
    for i in range(n):
        ur=(pts[i+1]-pts[i]); ur=ur/np.linalg.norm(ur)
        v=(h-J[i])@rot(Th[i])
        al=v@ur; across=v-al[...,None]*ur
        r=pts[i]+across+(al/lens[i])[...,None]*ur
        out=out+w[i+1][...,None]*r
    return out
def sample(img,q):
    return cv2.remap(img,q[...,0].astype(np.float32),q[...,1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def finger_layer(k, h, ang, lens=None):
    """returns premultiplied RGBA (…,4) for finger k at posed hand-space points h"""
    r=rest_from_posed(k,h,ang,lens)
    c=sample(SPm,r); m=sample(REG[k],r)[...,None]
    own=c*m
    if k in SVIS:
        # donor tip from F2, aligned at the fingertip
        pts=np.array(CH[k],float); s,i,lat,_=project(r,pts,extend_first=True,extend_last=True)
        send=arcs(pts)[-1]; d2=np.array(CH['F2'],float); s2end=arcs(d2)[-1]
        k_l=RAD['F2']/RAD[k]*0.92
        sd=s-send+s2end
        # point on donor chain at arc sd with lateral lat*k_l
        acc=arcs(d2); dpt=np.zeros(r.shape)
        for j in range(len(d2)-1):
            a=d2[j]; b=d2[j+1]; L=acc[j+1]-acc[j]; u=(b-a)/L; nrm=np.array([-u[1],u[0]])
            msk=(sd>=acc[j]-(1e9 if j==0 else 0))&(sd<acc[j+1]+(1e9 if j==len(d2)-2 else 0)) if False else None
        # piecewise: choose segment by sd
        seg=np.clip(np.searchsorted(acc,sd)-1,0,len(d2)-2)
        a=d2[seg]; b=d2[seg+1]; L=(acc[seg+1]-acc[seg])[...,None]; u=(b-a)/L; nrm=np.stack([-u[...,1],u[...,0]],-1)
        dpt=a+(sd-acc[seg])[...,None]*u+(lat*k_l)[...,None]*nrm
        dc=sample(SPm,dpt)*sample(REG['F2'],dpt)[...,None]
        sv=SVIS[k]; w=np.clip((s-(sv-14))/14,0,1); w=(w*w*(3-2*w))[...,None]
        own=own*(1-w)+dc*w
    return own
def thumb_layer(h, ang, lens=None):
    r=rest_from_posed('T',h,ang,lens); return sample(SPm,r)*sample(REG['T'],r)[...,None]
def palm_layer(h):
    return sample(SPm,h)*sample(REG['P'],h)[...,None]
