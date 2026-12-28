import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim2 import *
import rig2
neck390=np.array([705,262.0])
def tips(n,P):
    M=P['M']; out={}
    for k in ['F1','F2','F3']:
        J,_,_=rig2.posed(k,P[k]); t=J[-1]; d=J[-2]
        p=M@np.array([t[0],t[1],1]); out[k]=p[:2]
    return out
def neck(n):
    c=CAM[n]; return c[:,:2]@neck390+c[:,2]
for n in range(364,400,2):
    P=pose_at(n); t=tips(n,P); nk=neck(n)
    print(n,'neck',np.round(nk),' F1',np.round(t['F1']),' F2',np.round(t['F2']),' F2tip-neck x',round(t['F2'][0]-nk[0]))
