import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from render import *
OPEN={'F1':[-14,-8,-6],'F2':[-8,-6,-4],'F3':[-4,-20,-24],'F4':[4,-14,-20],'T':[16,6],'global':(-6,0,0)}
CURL={'F1':[8,38,28],'F2':[10,45,35],'F3':[12,45,35],'F4':[10,40,35],'T':[-14,-10],'global':(0,0,0)}
n=390; bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
ims=[render(n,p,bg)[60:680,300:960] for p in (REST,OPEN,CURL)]
cv2.imwrite('/root/r21/poses.jpg',np.concatenate(ims,1).astype(np.uint8))
