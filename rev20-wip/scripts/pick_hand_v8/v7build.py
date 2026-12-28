import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from v7 import *
import shutil, os
xx_,yy_=np.meshgrid(np.arange(1280,dtype=np.float32),np.arange(720,dtype=np.float32))
def ctween(A,B,F,a):
    if a<0.5: return cv2.remap(A,xx_-a*F[...,0],yy_-a*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(B,xx_+(1-a)*F[...,0],yy_+(1-a)*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
MH=np.load('/root/r21/M_half399.npy')
OUT='/root/r21/seq7'; os.makedirs(OUT,exist_ok=True)
def bg(n): return cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
SW=int(sys.argv[1]) if len(sys.argv)>1 else 392
frames={}
for n in range(336,399):
    if n<SW: frames[n]=compose(n,OPEN,FING_OPEN,M_open(n),bg(n))
    else: frames[n]=compose(n,HALF,FING_HALF*0,MH,bg(n),thumb=THUMB_HALF)
for n in range(631):
    if n in frames: cv2.imwrite(f'{OUT}/{n:04d}.png',np.clip(frames[n],0,255).astype(np.uint8)); continue
    if 399<=n<=449: s=f'/root/r21/p399b/{n:04d}.png'
    elif 450<=n<=461: s=f'/root/r21/p399/{n:04d}.png'
    else: s=f'/root/r21/all/{n:04d}.png'
    shutil.copy(s,f'{OUT}/{n:04d}.png')
print('done')
