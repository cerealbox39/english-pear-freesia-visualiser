import numpy as np, cv2
from PIL import Image
import stemv2e as s
ROOT=s.ROOT

def process(i):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=src.copy()
    H,W=src.shape[:2]
    notes=[]
    for t in s.tracks_from_diff(d):
        pts=sorted(t)
        y0,y1=pts[0][0], pts[-1][0]
        ys=np.array([p[0] for p in pts], float)
        xs=np.array([p[1] for p in pts], float)
        m,c=np.polyfit(ys, xs, 1)
        above=s.collect(src, y0, -1, m, c, n=12)
        below=s.collect(src, y1, +1, m, c, n=12)
        if len(above)<3 and len(below)<3:
            notes.append('nodonor'); continue
        # donor centers
        def shift_for(rows, y):
            # map painted row y to a donor row, ping-pong
            if not rows:
                return None
            n=len(rows)
            period=max(1, 2*n-2)
            return rows
        n=0
        for y in range(y0, y1+1):
            cx=float(m*y+c)
            samples=[]
            weights=[]
            if len(above)>=3:
                dist=y-y0
                nA=len(above)
                period=max(1, 2*nA-2)
                k=dist % period
                if k>=nA: k=period-k
                dy,dcx=above[min(k,nA-1)]
                samples.append(('a', dy, dcx))
                weights.append(1.0 - (y-y0)/max(1,y1-y0))
            if len(below)>=3:
                dist=y1-y
                nB=len(below)
                period=max(1, 2*nB-2)
                k=dist % period
                if k>=nB: k=period-k
                dy,dcx=below[min(k,nB-1)]
                samples.append(('b', dy, dcx))
                weights.append((y-y0)/max(1,y1-y0))
            if not samples:
                continue
            w=np.array(weights, float)
            if w.sum()<=0: w=np.ones_like(w)
            w=w/w.sum()
            for x in range(int(cx)-6, int(cx)+7):
                if not (0<=x<W):
                    continue
                if not s.is_finger(src[y,x]):
                    continue
                col=np.zeros(3, np.float32)
                for wi,(side,dy,dcx) in zip(w, samples):
                    sx=dcx + (x-cx)
                    col += wi*s.sample(src, dy, sx)
                # stem alpha: how different is this donor pixel from local grass? use luminance vs finger? 
                # compare with donor background
                bg=[]
                for wi,(side,dy,dcx) in zip(w, samples):
                    bg.append(s.sample(src, dy, dcx+6))
                    bg.append(s.sample(src, dy, dcx-6))
                bgc=np.median(bg, axis=0)
                distc=float(np.linalg.norm(col-bgc))
                # core distance
                corecol=np.zeros(3,np.float32)
                for wi,(side,dy,dcx) in zip(w, samples):
                    corecol += wi*s.sample(src, dy, dcx)
                core=max(float(np.linalg.norm(corecol-bgc)), 16)
                alpha=float(np.clip((distc/core-0.18)/0.45, 0, 1))
                if abs(x-cx)>4.2:
                    alpha=0
                elif abs(x-cx)>3.3:
                    alpha*=0.35
                if alpha<0.05:
                    continue
                out[y,x]=out[y,x]*(1-alpha)+col*alpha
                n+=1
            # faint contact shadow
            painted=[x for x in range(int(cx)-5, int(cx)+6) if 0<=x<W and np.abs(out[y,x]-src[y,x]).sum()>10]
            if painted:
                for x,f in ((min(painted)-1,0.04),(max(painted)+1,0.04)):
                    if 0<=x<W and s.is_finger(src[y,x]):
                        out[y,x]*=(1-f)
        notes.append(f'y{y0}-{y1} ab{len(above)} be{len(below)} n{n}')
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
    return ' | '.join(notes)

if __name__=='__main__':
    for i in (378,396):
        print(i, process(i))
