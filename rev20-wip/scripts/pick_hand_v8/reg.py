import cv2, numpy as np, json, sys
S=cv2.imread('/root/r21/hand-pick-open-arm.png',cv2.IMREAD_UNCHANGED)
# work at half res of sprite
sc=0.5
Ss=cv2.resize(S,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
Sg=cv2.cvtColor(Ss[...,:3],cv2.COLOR_BGR2GRAY); Sa=Ss[...,3]
# restrict to hand+wrist (top part)
Sa2=Sa.copy(); Sa2[int(1500*sc):]=0
sift=cv2.SIFT_create(4000)
k1,d1=sift.detectAndCompute(Sg,(Sa2>200).astype(np.uint8)*255)
def frame(n): return cv2.imread(f'/root/r21/f19/{n:04d}.png')
I=frame(390); Ig=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY)
k2,d2=sift.detectAndCompute(Ig,None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2)
good=[a for a,b in m if a.distance<0.75*b.distance]
src=np.float32([k1[a.queryIdx].pt for a in good]); dst=np.float32([k2[a.trainIdx].pt for a in good])
A,inl=cv2.estimateAffinePartial2D(src,dst,ransacReprojThreshold=4)
print(len(good),inl.sum(),A)
np.save('/root/r21/A390.npy',A)
