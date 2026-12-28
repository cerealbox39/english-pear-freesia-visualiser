import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from render import *
KEYS=[ # frame, pose
 (340,{'F1':[-6,-4,-2],'F2':[-4,-3,-2],'F3':[0,-12,-14],'F4':[2,-8,-10],'T':[6,2],'g':[-10,0,0,1.0]}),
 (360,{'F1':[-10,-6,-4],'F2':[-8,-6,-4],'F3':[-4,-20,-24],'F4':[4,-14,-20],'T':[16,6],'g':[-8,0,0,1.0]}),
 (378,{'F1':[-10,-7,-4],'F2':[-9,-6,-4],'F3':[-4,-20,-24],'F4':[4,-14,-20],'T':[18,6],'g':[-5,0,0,1.0]}),
 (384,{'F1':[-10,-4,-2],'F2':[-6,-2,0],'F3':[-2,-12,-14],'F4':[4,-8,-10],'T':[14,4],'g':[-3,0,0,1.0]}),
 (392,{'F1':[8,30,20],'F2':[12,42,30],'F3':[12,44,32],'F4':[10,42,32],'T':[-14,-2],'g':[3,10,-2,1.01]}),
 (398,{'F1':[15,30,14],'F2':[20,46,30],'F3':[18,50,35],'F4':[15,50,35],'T':[-26,8.7],'g':[6.8,20,-4.8,1.021]}),
]
def ease(t): return t*t*t*(t*(6*t-15)+10)
def pose_at(n):
    fr=[k[0] for k in KEYS]
    if n<=fr[0]: a=b=KEYS[0]; t=0
    elif n>=fr[-1]: a=b=KEYS[-1]; t=0
    else:
        i=max(j for j in range(len(fr)) if fr[j]<=n); a,b=KEYS[i],KEYS[i+1]; t=ease((n-a[0])/(b[0]-a[0]))
    P={}
    for k in a[1]:
        P[k]=list(np.array(a[1][k])*(1-t)+np.array(b[1][k])*t)
    P['global']=tuple(P.pop('g'))
    return P
if __name__=='__main__':
    import os; os.makedirs('/root/r21/out',exist_ok=True)
    for n in range(int(sys.argv[1]),int(sys.argv[2])):
        bg=cv2.imread(f'/root/r21/bg/{n:04d}.png').astype(np.float32)
        out=render(n,pose_at(n),bg)
        cv2.imwrite(f'/root/r21/out/{n:04d}.png',np.clip(out,0,255).astype(np.uint8))
        print(n,flush=True)
