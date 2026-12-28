import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from anim2 import *
import rig2
def iso(n,fn,box=(100,500,380,900)):
    P=pose_at(n); M=P['M']; Mi=np.linalg.inv(M)
    y0,y1,x0,x1=box
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float64)
    h=np.stack([Mi[0,0]*xx+Mi[0,1]*yy+Mi[0,2], Mi[1,0]*xx+Mi[1,1]*yy+Mi[1,2]],-1)
    gb=np.full(yy.shape+(3,),(90,90,90),np.float32)
    outs=[]
    for k in ['F1','F2','F3','F4']:
        L=rig2.finger_layer(k,h,P[k],P.get(k+'_len')); o=np.clip(gb*(1-L[...,3:4]/255)+L[...,:3],0,255).astype(np.uint8).copy()
        cv2.putText(o,k,(5,25),0,0.8,(255,255,255),2); outs.append(o)
    T=rig2.thumb_layer(h,P['T']); Pl=rig2.palm_layer(h)
    o=gb*(1-Pl[...,3:4]/255)+Pl[...,:3]; o=o*(1-T[...,3:4]/255)+T[...,:3]; outs.append(np.clip(o,0,255).astype(np.uint8))
    outs.append(gb.astype(np.uint8))
    cv2.imwrite(fn,cv2.resize(np.concatenate([np.concatenate(outs[:3],1),np.concatenate(outs[3:],1)],0),None,fx=0.6,fy=0.6))
if __name__=='__main__': iso(int(sys.argv[1]),'/root/r21/iso.jpg')
