import numpy as np
from PIL import Image
import stemv2e as s
ROOT=s.ROOT

def highlight(a, rows):
    vals=[]
    for y,cx in rows[:4]:
        best=None
        for k in range(int(round(cx))-2, int(round(cx))+3):
            if 0<=k<a.shape[1] and not s.is_finger(a[y,k]):
                p=a[y,k]
                if best is None or p.mean()>best.mean():
                    best=p
        if best is not None:
            vals.append(best)
    if not vals:
        return None
    return np.median(vals, axis=0)

def process(i):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    cur=np.asarray(Image.open(f'{ROOT}/fixed3/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=cur.copy()
    notes=[]
    for t in s.tracks_from_diff(d):
        pts=sorted(t)
        y0,y1=pts[0][0], pts[-1][0]
        ys=np.array([p[0] for p in pts], float)
        xs=np.array([p[1] for p in pts], float)
        m,c=np.polyfit(ys, xs, 1)
        above=s.collect(src, y0, -1, m, c, n=8)
        below=s.collect(src, y1, +1, m, c, n=8)
        refs=[]
        if above: refs.append(highlight(src, above))
        if below: refs.append(highlight(src, below))
        refs=[r for r in refs if r is not None]
        if not refs:
            notes.append('noref'); continue
        target=np.mean(refs, axis=0)
        # painted highlight
        vals=[]
        for y in range(y0+2, y1-1):
            cx=int(round(m*y+c))
            best=None
            for x in range(cx-4, cx+5):
                if 0<=x<src.shape[1] and np.abs(src[y,x]-cur[y,x]).sum()>18 and not s.is_finger(cur[y,x]):
                    p=cur[y,x]
                    if best is None or p.mean()>best.mean():
                        best=p
            if best is not None:
                vals.append(best)
        if len(vals)<3:
            notes.append('nopaint'); continue
        painted=np.median(vals, axis=0)
        delta=np.clip(target-painted, -18, 18)
        n=0
        for y in range(y0, y1+1):
            for x in range(src.shape[1]):
                diff=float(np.abs(src[y,x]-cur[y,x]).sum())
                if diff<8:
                    continue
                # only adjust pixels that became stem-like, not slight contact shadow
                if s.is_finger(cur[y,x]):
                    continue
                w=min(1.0, diff/40.0)
                out[y,x]=np.clip(cur[y,x]+delta*w, 0, 255)
                n+=1
        notes.append(f'delta {np.round(delta,1).tolist()} target {np.round(target,1).tolist()} painted {np.round(painted,1).tolist()} n{n}')
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
    return ' | '.join(notes)

if __name__=='__main__':
    for i in (378,396):
        print(i, process(i))
