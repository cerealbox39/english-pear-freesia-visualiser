import numpy as np
from PIL import Image
ROOT='/workspace/perfume-handoff/rev20-work'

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
            if e-s+1 < 4: continue
            cx=(s+e)/2.0
            placed=False
            for t in tracks:
                if abs(t[-1][1]-cx)<7 and y-t[-1][0]<=6:
                    t.append((y,cx,s,e)); placed=True; break
            if not placed:
                tracks.append([(y,cx,s,e)])
    return [t for t in tracks if len(t)>=8]

def is_finger(p):
    r,g,b=int(p[0]),int(p[1]),int(p[2])
    return r>g+12 and r>b+28 and r>150

def sample(a, y, xf):
    W=a.shape[1]
    x0=int(np.floor(xf)); f=xf-x0
    x0=min(max(x0,0), W-2)
    return (1-f)*a[y,x0]+f*a[y,x0+1]

def row_center(a, y, guess, rad=5):
    W=a.shape[1]
    L=a[y].astype(np.float32).mean(1)
    best=None
    for x in range(max(3,int(round(guess))-rad), min(W-4,int(round(guess))+rad)+1):
        if is_finger(a[y,x]):
            continue
        side=[]
        for k in list(range(x-8,x-4))+list(range(x+5,x+9)):
            if 0<=k<W and not is_finger(a[y,k]):
                side.append(L[k])
        if len(side)<3: continue
        contrast=float(L[x]-np.median(side))
        score=contrast-0.45*abs(x-guess)
        if best is None or score>best[0]:
            best=(score, float(x), contrast)
    if best is None or best[2]<6:
        return None
    x=int(best[1]); xs=[]; ws=[]
    for k in range(x-3,x+4):
        if is_finger(a[y,k]): continue
        side=[]
        for q in list(range(k-8,k-4))+list(range(k+5,k+9)):
            if 0<=q<W and not is_finger(a[y,q]): side.append(L[q])
        if len(side)<3: continue
        c=float(L[k]-np.median(side))
        if c>4:
            xs.append(k); ws.append(c)
    if not ws: return best[1]
    return float(np.average(xs, weights=ws))

def collect(a, y_edge, direction, guess, slope, n=18):
    rows=[]; xg=guess; miss=0; y=y_edge
    for _ in range(n+6):
        y += direction
        if not (1<=y<a.shape[0]-1): break
        xg = xg + direction*slope
        cx=row_center(a, y, xg, rad=4)
        if cx is None or abs(cx-xg)>4.5:
            miss += 1
            if miss>=3: break
            continue
        miss=0
        rows.append((y,cx))
        xg=0.65*cx+0.35*xg
        if len(rows)>=n: break
    return rows

HALF=6

def profile(a, y, cx):
    cols=np.stack([sample(a,y,cx+dx) for dx in range(-HALF,HALF+1)]).astype(np.float32)
    return cols

def donor_model(a, rows):
    if len(rows)<2:
        return None
    profs=np.stack([profile(a,y,cx) for y,cx in rows])
    med=np.median(profs, axis=0)
    # residual per donor row, clamped
    res=np.clip(profs-med, -10, 10)
    return med, res, rows

def alpha_from(med):
    bg=np.median(np.vstack([med[0],med[1],med[-2],med[-1]]), axis=0)
    dist=np.linalg.norm(med-bg, axis=1)
    core=max(float(dist[HALF-2:HALF+3].max()), 12.0)
    al=np.clip((dist/core-0.22)/0.55, 0, 1)
    # soft watercolour edge: blur alpha a little across the profile
    k=np.array([0.15,0.7,0.15])
    sm=al.copy()
    sm[1:-1]=k[0]*al[:-2]+k[1]*al[1:-1]+k[2]*al[2:]
    for i,dx in enumerate(range(-HALF,HALF+1)):
        if abs(dx)>=5: sm[i]=0
        elif abs(dx)==4: sm[i]*=0.45
    return sm

def paint(out, src, track):
    pts=sorted(track)
    y0,y1=pts[0][0], pts[-1][0]
    ys=np.array([p[0] for p in pts], float)
    xs=np.array([p[1] for p in pts], float)
    m,c=np.polyfit(ys, xs, 1)
    slope=float(m)
    above=collect(src, y0, -1, float(m*y0+c), slope, n=16)
    below=collect(src, y1, +1, float(m*y1+c), slope, n=16)
    A=donor_model(src, above)
    B=donor_model(src, below)
    if A is None and B is None:
        return 'no donor'
    # shift line so ends meet visible stem
    top_shift=0.0; bot_shift=0.0
    if above:
        top_shift=above[0][1] - float(m*above[0][0]+c)
        top_shift=float(np.clip(top_shift, -3, 3))
    if below:
        bot_shift=below[0][1] - float(m*below[0][0]+c)
        bot_shift=float(np.clip(bot_shift, -3, 3))
    if not above: top_shift=bot_shift
    if not below: bot_shift=top_shift
    W=src.shape[1]
    span=max(1,y1-y0)
    n=0
    for y in range(y0-1, y1+2):
        if not (0<=y<src.shape[0]): continue
        t=np.clip((y-y0)/span, 0, 1)
        cx=float(m*y+c) + (1-t)*top_shift + t*bot_shift
        parts=[]
        if A is not None:
            med,res,rows=A
            k=min(len(rows)-1, max(0, y-y0))
            parts.append((med, res[k]))
        if B is not None:
            med,res,rows=B
            k=min(len(rows)-1, max(0, y1-y))
            parts.append((med, res[k]))
        if len(parts)==2:
            med=(1-t)*parts[0][0]+t*parts[1][0]
            res=(1-t)*parts[0][1]+t*parts[1][1]
        else:
            med,res=parts[0]
        cols=med+0.55*res
        al=alpha_from(med)
        painted=[]
        for i,dx in enumerate(range(-HALF,HALF+1)):
            alpha=float(al[i])
            if alpha<0.06: continue
            xf=cx+dx
            x=int(np.floor(xf)); f=xf-x
            for xx,w in ((x,1-f),(x+1,f)):
                if w<0.05 or not (0<=xx<W): continue
                if not is_finger(src[y,xx]):
                    continue
                aa=alpha*w
                if aa<0.04: continue
                out[y,xx]=out[y,xx]*(1-aa)+cols[i]*aa
                painted.append(xx)
                n+=1
        if painted:
            L=min(painted); R=max(painted)
            for xx,fsh in ((L-1,0.055),(L-2,0.02),(R+1,0.055),(R+2,0.02)):
                if 0<=xx<W and is_finger(out[y,xx]) and xx not in painted:
                    out[y,xx]=out[y,xx]*(1-fsh)
    return f'y{y0}-{y1} ab{len(above)} be{len(below)} sh{top_shift:.1f}/{bot_shift:.1f} n{n}'

def process(i, dest='fixed3'):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=src.copy()
    info=[]
    for t in tracks_from_diff(d):
        info.append(paint(out, src, t))
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/{dest}/{i:04d}.png')
    return ' | '.join(info) if info else 'same'

if __name__=='__main__':
    for i in (378,396):
        print(i, process(i))
