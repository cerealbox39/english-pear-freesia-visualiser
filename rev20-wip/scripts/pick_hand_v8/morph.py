import cv2, numpy as np, sys
def load(p): return cv2.imread(p).astype(np.float32)
A=load('/root/r21/out/0398.png'); B=load('/root/r21/f20/0399.png')
ga=cv2.cvtColor(A.astype(np.uint8),cv2.COLOR_BGR2GRAY); gb=cv2.cvtColor(B.astype(np.uint8),cv2.COLOR_BGR2GRAY)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_ULTRAFAST+2)
dis.setFinestScale(0); dis.setPatchSize(12); dis.setGradientDescentIterations(25)
F=dis.calc(ga,gb,None)   # A(x) ~ B(x+F(x))
F=cv2.GaussianBlur(F,(0,0),3)
np.save('/root/r21/flow398_399.npy',F)
yy,xx=np.mgrid[0:720,0:1280].astype(np.float32)
N0,N1=392,399
for n in range(N0+1,N1):
    a=(n-N0)/(N1-N0); a=a*a*(3-2*a)
    An=load(f'/root/r21/out/{n:04d}.png')
    Aw=cv2.remap(An,xx-a*F[...,0],yy-a*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    Bw=cv2.remap(B,xx+(1-a)*F[...,0],yy+(1-a)*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    out=Aw*(1-a)+Bw*a
    cv2.imwrite(f'/root/r21/out/m{n:04d}.png',np.clip(out,0,255).astype(np.uint8)); print(n,a)
