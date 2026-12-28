import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from leftover import handmask, dil, ero
from track_hand import silh
from postsnap import flower_hold
import numpy as np, cv2
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from paths import DATA
N=17
LUT=np.load(DATA+'/lut_s5.npy')*1.4
def apply_lut(P, lut):
    X=np.clip(P/16.0,0,N-1-1e-6); i0=np.floor(X).astype(int); i0=np.minimum(i0,N-2); f=X-i0
    out=np.zeros_like(P)
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                w=(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
                out+=lut[i0[...,0]+dx,i0[...,1]+dy,i0[...,2]+dz]*w[...,None]
    return out
def hollow(I):
    hm=handmask(I); hm=ero(dil(hm,2),2)
    w=cv2.blur(ero(hm,1).astype(np.float32),(3,3))[...,None]
    # rev20's colour table was fitted in RGB order
    rgb=I[...,::-1]
    return np.clip(I+apply_lut(rgb,LUT)[...,::-1]*w,0,255)
def comp(n):
    I20=cv2.imread(f'/root/r21/all/{n:04d}.png').astype(np.float32)
    I19=cv2.imread(f'/root/r21/f19/{n:04d}.png').astype(np.float32)
    h=dil(silh(I19),1)&~flower_hold(I19,handmask(I19))
    if n<=409:
        # rev20's own hand here is a frame ahead of rev19's; clear it to the clean background before laying rev19's hand on top
        hm20=dil(handmask(I20),3)&~h
        B=cv2.imread('/root/r21/bg/0398.png').astype(np.float32)
        I20=np.where(hm20[...,None],B,I20)
    a=cv2.GaussianBlur(h.astype(np.float32),(0,0),0.8)[...,None]
    return I20*(1-a)+hollow(I19)*a
if __name__=='__main__':
    import os; os.makedirs('/root/r21/p399',exist_ok=True)
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        cv2.imwrite(f'/root/r21/p399/{n:04d}.png',np.clip(comp(n),0,255).astype(np.uint8)); print(n,flush=True)
