import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from ecc import *
import json
A0=np.load('/root/r21/A390f.npy'); res={390:A0.tolist()}
for rng in (range(391,399), range(389,335,-1)):
    A=A0.copy()
    for n in rng:
        I=frame19(n)
        try:
            cc,A2=ecc(I,A,iters=200)
            cc,A2=ecc(I,A2,iters=200,blur=0.8)
        except cv2.error as e:
            print(n,'fail'); break
        W=warp_rgba(SA,A2); vis=(W[...,3]>250).sum()
        print(n, round(cc,4), vis, np.round(A2,3).tolist())
        if cc<0.6: print('low'); 
        A=A2; res[n]=A.tolist()
json.dump(res,open('/root/r21/Atrack.json','w'))
