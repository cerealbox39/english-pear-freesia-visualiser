import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from render import *
from poses_test import CURL
n=390; bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
out,back,front=render(n,CURL,bg,True)
gb=np.full_like(bg,(40,80,40))
b=gb*(1-back[...,3:4]/255)+back[...,:3]; f=gb*(1-front[...,3:4]/255)+front[...,:3]
cv2.imwrite('/root/r21/dbg.jpg',np.concatenate([b[60:500,450:900],f[60:500,450:900],out[60:500,450:900]],1).astype(np.uint8))
