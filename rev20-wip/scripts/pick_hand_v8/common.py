import cv2, numpy as np
S=cv2.imread('/root/r21/hand-pick-open-arm.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
def frame19(n): return cv2.imread(f'/root/r21/f19/{n:04d}.png').astype(np.float32)
def frame20(n): return cv2.imread(f'/root/r21/f20/{n:04d}.png').astype(np.float32)
def full_A(Ahalf, sc=0.5):
    A=Ahalf.copy(); A[:,:2]*=sc; return A
def warp_rgba(R, A, size=(1280,720)):
    return cv2.warpAffine(R, A, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
def over(dst, src):
    a=src[...,3:4]/255.0
    return dst*(1-a)+src[...,:3]*a
