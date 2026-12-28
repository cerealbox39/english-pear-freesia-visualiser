import numpy as np
def ncc(img, tpl):
    H,W=img.shape; h,w=tpl.shape
    t=tpl-tpl.mean(); tn=np.sqrt((t*t).sum())
    F=np.fft.rfft2(img, s=(H+h,W+w)); T=np.fft.rfft2(t[::-1,::-1], s=(H+h,W+w))
    num=np.fft.irfft2(F*T, s=(H+h,W+w))[h-1:H, w-1:W]
    c=np.cumsum(np.cumsum(np.pad(img,((1,0),(1,0))),0),1)
    c2=np.cumsum(np.cumsum(np.pad(img*img,((1,0),(1,0))),0),1)
    S=c[h:,w:]-c[:-h,w:]-c[h:,:-w]+c[:-h,:-w]
    S2=c2[h:,w:]-c2[:-h,w:]-c2[h:,:-w]+c2[:-h,:-w]
    var=S2-S*S/(h*w)
    return num/(np.sqrt(np.maximum(var,1e-6))*tn)
