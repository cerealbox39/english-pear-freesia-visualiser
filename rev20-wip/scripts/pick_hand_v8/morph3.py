import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from morph2 import flow, ss, xx, yy
import cv2 as _c
def tween(A,B,F,a):
    # crisp: warp one painting only (no double image); switch at the midpoint
    if a<0.5: return _c.remap(A,xx-a*F[...,0],yy-a*F[...,1],_c.INTER_LINEAR,borderMode=_c.BORDER_REPLICATE)
    return _c.remap(B,xx+(1-a)*F[...,0],yy+(1-a)*F[...,1],_c.INTER_LINEAR,borderMode=_c.BORDER_REPLICATE)
import cv2, numpy as np, shutil, os
L=lambda p: cv2.imread(p).astype(np.float32)
os.makedirs('/root/r21/seq3',exist_ok=True)
B=L('/root/r21/p399b/0399.png'); A=L('/root/r21/out2/0398.png'); F=flow(A,B)
for n in range(393,399):
    a=ss((n-392)/7); An=L(f'/root/r21/out2/{n:04d}.png')
    cv2.imwrite(f'/root/r21/seq3/{n:04d}.png',np.clip(tween(An,B,F,a),0,255).astype(np.uint8))
A,B=L('/root/r21/p399b/0399.png'),L('/root/r21/p399b/0404.png'); F=flow(A,B)
for i,n in enumerate(range(400,404)):
    cv2.imwrite(f'/root/r21/seq3/{n:04d}.png',np.clip(tween(A,B,F,ss((i+1)/5)),0,255).astype(np.uint8))
for n in range(631):
    d=f'/root/r21/seq3/{n:04d}.png'
    if os.path.exists(d) and (393<=n<=398 or 400<=n<=403): continue
    if 336<=n<=392: s=f'/root/r21/out2/{n:04d}.png'
    elif n==399 or 404<=n<=449: s=f'/root/r21/p399b/{n:04d}.png'
    elif 450<=n<=461: s=f'/root/r21/p399/{n:04d}.png'
    else: s=f'/root/r21/all/{n:04d}.png'
    shutil.copy(s,d)
print('ok')
