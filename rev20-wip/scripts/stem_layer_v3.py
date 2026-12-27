from PIL import Image
import numpy as np, cv2, os
ROOT='/workspace/perfume-handoff/rev20-work'

def load17(n):
    if n<=345:
        return np.asarray(Image.open(f'{ROOT}/hist/e17_{n-250:04d}.png').convert('RGB'))
    return np.asarray(Image.open(f'{ROOT}/hist/rev17_{n-340:04d}.png').convert('RGB'))

def skin(a):
    r,g,b=a[:,:,0].astype(int), a[:,:,1].astype(int), a[:,:,2].astype(int)
    return (r>g+12)&(r>b+28)&(r>140)

def align_to(B):
    gb=cv2.cvtColor(B, cv2.COLOR_RGB2GRAY).astype(np.float32)
    best=None
    for a in range(312,336):
        A=load17(a)
        ga=cv2.cvtColor(A, cv2.COLOR_RGB2GRAY).astype(np.float32)
        win=np.zeros_like(ga); win[50:230, 760:1040]=1
        (dx,dy), resp=cv2.phaseCorrelate(ga*win, gb*win)
        M=np.float32([[1,0,dx],[0,1,dy]])
        As=cv2.warpAffine(A, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_LINEAR)
        diff=float(np.abs(As[50:230,760:1040].astype(int)-B[50:230,760:1040].astype(int)).mean())
        if best is None or diff<best[0]:
            best=(diff, a, float(dx), float(dy), As)
    return best

def centerline(As, y0=220, y1=520, x_start=None):
    L=As.astype(np.float32).mean(2)
    sk=skin(As)
    # seed
    if x_start is None:
        best=None
        for x in range(660, 730):
            side=np.median([L[y0,x-8],L[y0,x-7],L[y0,x+7],L[y0,x+8]])
            sc=side-L[y0,x]
            if best is None or sc>best[0]:
                best=(sc,x)
        x_start=best[1]
    xs={}
    prev=float(x_start)
    for y in range(y0, y1):
        best=None
        for x in range(int(round(prev))-5, int(round(prev))+6):
            if not (8<=x<1272):
                continue
            side=np.median([L[y,x-8],L[y,x-7],L[y,x-6],L[y,x+6],L[y,x+7],L[y,x+8]])
            sc=float(side-L[y,x]) - 1.2*abs(x-prev)
            if best is None or sc>best[0]:
                best=(sc,x)
        if best is None:
            xs[y]=prev
            continue
        # if weak, keep prediction
        if best[0] < 4:
            xs[y]=prev
        else:
            xs[y]=float(best[1])
            prev=0.65*prev+0.35*float(best[1])
    # smooth
    ys=np.array(sorted(xs))
    vals=np.array([xs[y] for y in ys])
    k=7
    sm=vals.copy()
    for i in range(len(vals)):
        sm[i]=np.median(vals[max(0,i-k):i+k+1])
    return {int(y): float(v) for y,v in zip(ys, sm)}

def compose(b, As=None, meta=None):
    B=np.asarray(Image.open(f'{ROOT}/src/{b:04d}.png').convert('RGB')).astype(np.float32)
    if As is None:
        diff,a,dx,dy,As=align_to(B.astype(np.uint8))
        meta=(round(diff,2), a, round(dx,2), round(dy,2))
    As=As.astype(np.float32)
    line=centerline(As.astype(np.uint8))
    skB=skin(B)
    skA=skin(As)
    out=B.copy()
    H,W=B.shape[:2]
    changed=0
    for y,cx in line.items():
        for x in range(int(cx)-6, int(cx)+7):
            if not (0<=x<W):
                continue
            if abs(x-cx)>5.5:
                continue
            if not skB[y,x]:
                continue
            if skA[y,x]:
                continue
            # donor should look like stem, not grass: green excess not high
            p=As[y,x]
            ge=p[1]-(p[0]+p[2])/2
            if ge>22:
                continue
            # and differ from current
            if np.abs(p-B[y,x]).sum()<18:
                continue
            out[y,x]=p
            changed+=1
    return out, changed, meta, line

if __name__=='__main__':
    os.makedirs(f'{ROOT}/v3', exist_ok=True)
    for b in (378,396):
        out,ch,meta,line=compose(b)
        Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(f'{ROOT}/v3/{b:04d}.png')
        print(b, 'changed', ch, 'meta', meta, 'line', {y:round(line[y],1) for y in range(240,460,10) if y in line})
