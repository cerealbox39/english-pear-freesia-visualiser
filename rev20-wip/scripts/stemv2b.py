import numpy as np
from PIL import Image
ROOT='/workspace/perfume-handoff/rev20-work'

def skin_mask(a):
    r,g,b=a[...,0].astype(int),a[...,1].astype(int),a[...,2].astype(int)
    return (r>g+18)&(r>b+35)&(r>140)

def runs_of(xs, gap=3):
    xs=list(map(int,xs))
    if not xs: return []
    runs=[]; s=p=xs[0]
    for x in xs[1:]:
        if x<=p+gap: p=x
        else:
            runs.append((s,p)); s=p=x
    runs.append((s,p))
    return runs

def tracks_from_diff(d):
    tracks=[]
    for y in range(d.shape[0]):
        for s,e in runs_of(np.where(d[y])[0], 3):
            if e-s+1 < 2:
                continue
            cx=(s+e)/2.0
            placed=False
            for t in tracks:
                if abs(t[-1][1]-cx)<7 and y-t[-1][0]<=6:
                    t.append((y,cx,s,e)); placed=True; break
            if not placed:
                tracks.append([(y,cx,s,e)])
    return [t for t in tracks if len(t)>=5]

def lum(a):
    return a.astype(np.float32).mean(2)

def center_on_row(a, skin, y, guess, rad=7):
    H,W=skin.shape
    if not (0<=y<H): return None
    L=lum(a)[y]
    best=None
    for x in range(max(2,int(round(guess))-rad), min(W-2,int(round(guess))+rad)+1):
        if skin[y,x]:
            continue
        side=[]
        for k in range(x-9,x-5):
            if 0<=k<W and not skin[y,k]: side.append(L[k])
        for k in range(x+6,x+10):
            if 0<=k<W and not skin[y,k]: side.append(L[k])
        if len(side)<2: continue
        contrast=L[x]-float(np.median(side))
        score=contrast-0.25*abs(x-guess)
        if best is None or score>best[0]:
            best=(score,x,contrast)
    if best is None or best[2]<10:
        return None
    x=best[1]
    xs=[]; ws=[]
    for k in range(x-4,x+5):
        if not (0<=k<W) or skin[y,k]: continue
        side=[]
        for q in range(k-9,k-5):
            if 0<=q<W and not skin[y,q]: side.append(L[q])
        for q in range(k+6,k+10):
            if 0<=q<W and not skin[y,q]: side.append(L[q])
        if len(side)<2: continue
        c=L[k]-float(np.median(side))
        if c>6:
            xs.append(k); ws.append(c)
    if not ws: return float(x)
    return float(np.average(xs, weights=ws))

def collect(a, skin, y_edge, direction, guess, n=14):
    rows=[]
    xg=guess
    miss=0
    y=y_edge
    for _ in range(n+6):
        y += direction
        if not (1<=y<a.shape[0]-1): break
        cx=center_on_row(a, skin, y, xg, rad=6)
        if cx is None:
            miss += 1
            if miss>=2 and rows: break
            if miss>=4: break
            continue
        miss=0
        rows.append((y,cx))
        xg=cx
        if len(rows)>=n: break
    return rows

def profile(a, skin, y, cx, half=7):
    W=a.shape[1]
    cols=np.zeros((2*half+1,3), np.float32)
    valid=np.zeros(2*half+1, bool)
    for i,dx in enumerate(range(-half,half+1)):
        x=int(round(cx))+dx
        if 0<=x<W:
            cols[i]=a[y,x]
            valid[i]=not skin[y,x]
    bg=[]
    for dx in (-half,-half+1,half-1,half):
        x=int(round(cx))+dx
        if 0<=x<W and not skin[y,x]:
            bg.append(a[y,x].astype(np.float32))
    bgc=np.median(bg,axis=0) if bg else np.array([138,142,70],np.float32)
    dist=np.linalg.norm(cols-bgc, axis=1)
    core=float(np.max(dist[half-2:half+3]))
    core=max(core, 22.0)
    alpha=np.clip((dist/core - 0.12)/0.72, 0, 1)
    alpha[~valid]=0
    # keep edges soft but don't let distant grass count
    return cols, alpha

def paint(out, src, skin, track):
    # centers from v1 paint, smoothed
    rows={p[0]:p[1] for p in track}
    y0,y1=min(rows), max(rows)
    ys=np.array(sorted(rows), float)
    xs=np.array([rows[int(y)] for y in ys], float)
    if len(ys)>=3:
        m,c=np.polyfit(ys, xs, 1)
    else:
        m,c=0.0, float(xs.mean())
    above=collect(src, skin, y0, -1, m*y0+c, n=16)
    below=collect(src, skin, y1, +1, m*y1+c, n=16)
    if len(above)<2 and len(below)<2:
        return 'no donor'
    half=7
    H,W=src.shape[:2]
    n=0
    for y in range(y0, y1+1):
        cx=m*y+c
        samples=[]
        if above:
            k=min(len(above)-1, y-y0)
            dy,dc=above[k]
            samples.append(profile(src, skin, dy, dc, half))
        if below:
            k=min(len(below)-1, y1-y)
            dy,dc=below[k]
            samples.append(profile(src, skin, dy, dc, half))
        if len(samples)==2:
            t=(y-y0)/max(1, y1-y0)
            cols=(1-t)*samples[0][0]+t*samples[1][0]
            al=(1-t)*samples[0][1]+t*samples[1][1]
        else:
            cols,al=samples[0]
        for i,dx in enumerate(range(-half,half+1)):
            x=int(round(cx))+dx
            if not (0<=x<W) or not skin[y,x]:
                continue
            alpha=float(al[i])
            if alpha<=0.04: continue
            out[y,x]=out[y,x]*(1-alpha)+cols[i]*alpha
            n+=1
        on=np.where(al>0.35)[0]
        if len(on):
            left=int(on.min())-half
            right=int(on.max())-half
            for dx,f in ((left-1,0.07),(left-2,0.035),(right+1,0.07),(right+2,0.03)):
                x=int(round(cx))+dx
                if 0<=x<W and skin[y,x]:
                    out[y,x]*=(1-f)
    return f'y{y0}-{y1} above{len(above)} below{len(below)} n{n} slope{m:.2f}'

def process(i):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=src.copy()
    skin=skin_mask(src.astype(np.uint8))
    info=[]
    for t in tracks_from_diff(d):
        info.append(paint(out, src, skin, t))
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
    return ' | '.join(info) if info else 'same'

if __name__=='__main__':
    for i in (378,396):
        print(i, process(i))
