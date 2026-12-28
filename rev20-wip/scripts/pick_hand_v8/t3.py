import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim2 import *
def P3(n,ang):
    P=pose_at(n); P.update(ang); P['rig3']=True; return P
TOG3={'F1':[0,0,0],'F2':[0,0,0],'F3':[0,0,0],'F4':[0,0,0]}
ims=[]
for n in [360,376]:
    bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
    P=P3(n,TOG3); o=render(n,P,bg,front_mask=PICK)
    ims.append(np.clip(o[100:500,250:850],0,255).astype(np.uint8))
cv2.imwrite('/root/r21/t3.jpg',np.concatenate(ims,1))
