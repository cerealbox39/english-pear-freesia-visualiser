import sys; sys.path.insert(0,'/root/r20/py')
import numpy as np
from PIL import Image
from track import handmask, erode, dilate
def box_blur(a,k):
    p=k//2; ap=np.pad(a,((p,p),(p,p)),mode='edge')
    c=ap.cumsum(0).cumsum(1); c=np.pad(c,((1,0),(1,0)))
    return (c[k:,k:]-c[:-k,k:]-c[k:,:-k]+c[:-k,:-k])/(k*k)
def skin_ref(I, hm, k=41):
    w=hm.astype(np.float32)
    den=box_blur(w,k)+1e-6
    return np.stack([box_blur(I[...,c]*w,k)/den for c in range(3)],-1), box_blur(w,k)
def coolness(I,S):
    d=I-S
    # cooler & darker than local skin: blue up relative to red
    return (d[...,2]-d[...,0])  # b - r relative

N=17  # grid points 0..256 step 16
def fit_lut(P, D, m):
    acc=np.zeros((N,N,N,3)); wsum=np.zeros((N,N,N))
    X=P[m]/16.0; Y=D[m]
    i0=np.floor(X).astype(int); f=X-i0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2])
                ii=np.clip(i0+np.array([dx,dy,dz]),0,N-1)
                np.add.at(wsum,(ii[:,0],ii[:,1],ii[:,2]),w)
                np.add.at(acc,(ii[:,0],ii[:,1],ii[:,2]),Y*w[:,None])
    # shrink toward 0 where little data
    lut=acc/(wsum[...,None]+20.0)
    return lut, wsum
def apply_lut(P, lut):
    X=np.clip(P/16.0,0,N-1-1e-6); i0=np.floor(X).astype(int); f=X-i0
    out=np.zeros_like(P)
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
                out+=lut[i0[...,0]+dx,i0[...,1]+dy,i0[...,2]+dz]*w[...,None]
    return out

HOLLOW_LUT=None
def hollow_frame(I, scale=1.4):
    global HOLLOW_LUT
    if HOLLOW_LUT is None: HOLLOW_LUT=np.load('/root/r20/lut_s5.npy')
    hm=handmask(I)
    hm=erode(dilate(hm,2),2)
    w=box_blur(erode(hm,1).astype(np.float32),3)[...,None]
    return np.clip(I+apply_lut(I,HOLLOW_LUT*scale)*w,0,255)
