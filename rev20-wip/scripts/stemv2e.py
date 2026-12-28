import numpy as np
from PIL import Image
ROOT='/workspace/perfume-handoff/rev20-work'
HALF=6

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
    r,g,b=float(p[0]),float(p[1]),float(p[2])
    return r>g+12 and r>b+28 and r>150

def sample(a, y, xf):
    W=a.shape[1]
    x0=int(np.floor(xf)); f=float(xf-x0)
    x0=min(max(x0,0), W-2)
    return (1-f)*a[y,x0]+f*a[y,x0+1]

def profile(a, y, cx):
    return np.stack([sample(a,y,cx+dx) for dx in range(-HALF,HALF+1)]).astype(np.float32)

def center_near(a, y, guess, rad=4):
    W=a.shape[1]
    L=a[y].astype(np.float32).mean(1)
    best=None
    for x in range(max(3,int(round(guess))-rad), min(W-4,int(round(guess))+rad)+1):
        if is_finger(a[y,x]):
            continue
        side=[]
        for k in list(range(x-7,x-3))+list(range(x+4,x+8)):
            if 0<=k<W and not is_finger(a[y,k]):
                side.append(float(L[k]))
        if len(side)<3:
            continue
        contrast=float(L[x]-np.median(side))
        score=contrast-0.8*abs(x-guess)
        if best is None or score>best[0]:
            best=(score, float(x), contrast)
    if best is None or best[2]<7:
        return None
    x=int(round(best[1]))
    xs=[]; ws=[]
    for k in range(x-2,x+3):
        if not (0<=k<W) or is_finger(a[y,k]):
            continue
        side=[]
        for q in list(range(k-7,k-3))+list(range(k+4,k+8)):
            if 0<=q<W and not is_finger(a[y,q]):
                side.append(float(L[q]))
        if len(side)<3:
            continue
        c=float(L[k]-np.median(side))
        if c>5:
            xs.append(k); ws.append(c)
    if not ws:
        return best[1]
    return float(np.average(xs, weights=ws))

def collect(a, y_edge, direction, m, c, n=14):
    rows=[]
    miss=0
    y=y_edge
    for _ in range(n+8):
        y += direction
        if not (2<=y<a.shape[0]-2):
            break
        guess=float(m*y+c)
        # if this row is finger, skip until we leave the finger
        gx=int(round(guess))
        if 0<=gx<a.shape[1] and is_finger(a[y,gx]):
            miss += 1
            if rows and miss>=2:
                break
            if miss>=6:
                break
            continue
        cx=center_near(a, y, guess, rad=4)
        if cx is None:
            miss += 1
            if rows and miss>=3:
                break
            if miss>=6:
                break
            continue
        prof=profile(a, y, cx)
        core=prof[HALF]
        side=np.median(np.vstack([prof[0],prof[1],prof[-1],prof[-2]]),axis=0)
        if float(np.linalg.norm(core-side)) < 40:
            miss += 1
            if rows and miss>=2:
                break
            if miss>=5:
                break
            continue
        if rows and abs(cx-rows[-1][1])>3.2:
            break
        # centre on the pale highlight, not the darker side of the stroke
        Lrow=a[y].astype(np.float32).mean(1)
        bestx=cx; bestL=-1
        for k in range(int(round(cx))-2, int(round(cx))+3):
            if 0<=k<a.shape[1] and not is_finger(a[y,k]) and Lrow[k]>bestL:
                bestL=float(Lrow[k]); bestx=float(k)
        cx=bestx
        if abs(cx-guess)>6.0:
            miss += 1
            if rows and miss>=2:
                break
            continue
        miss=0
        rows.append((y, cx))
        if len(rows)>=n:
            break
    return rows

def model(a, rows):
    if len(rows)<2:
        return None
    use=rows[:7]
    profs=np.stack([profile(a,y,cx) for y,cx in use])
    med=np.median(profs, axis=0)
    res=np.clip(profs-med, -8, 8)
    return med, res

def alpha_from(med):
    bg=np.median(np.vstack([med[0], med[1], med[-2], med[-1]]), axis=0)
    dist=np.linalg.norm(med-bg, axis=1)
    core=max(float(np.max(dist[HALF-1:HALF+2])), 14.0)
    al=np.clip((dist/core-0.18)/0.42, 0, 1)
    # feather
    sm=al.copy()
    sm[1:-1]=0.18*al[:-2]+0.64*al[1:-1]+0.18*al[2:]
    for i,dx in enumerate(range(-HALF, HALF+1)):
        if abs(dx)>=4:
            sm[i]=0
        elif abs(dx)==3:
            sm[i]*=0.30
    # core should be opaque so skin doesn't tint it
    if sm[HALF] > 0.4:
        sm[HALF]=max(sm[HALF], 0.92)
    if sm[HALF-1] > 0.35:
        sm[HALF-1]=max(sm[HALF-1], 0.8)
    if sm[HALF+1] > 0.35:
        sm[HALF+1]=max(sm[HALF+1], 0.8)
    return sm

def paint(out, src, track):
    pts=sorted(track)
    y0,y1=pts[0][0], pts[-1][0]
    ys=np.array([p[0] for p in pts], float)
    xs=np.array([p[1] for p in pts], float)
    m,c=np.polyfit(ys, xs, 1)
    above=collect(src, y0, -1, m, c, n=14)
    below=collect(src, y1, +1, m, c, n=14)
    A=model(src, above)
    B=model(src, below)
    def match_near(M, rows):
        if M is None or not rows:
            return M
        med,res=M
        picks=[]
        for yy,cc in rows[:3]:
            pr=profile(src, yy, cc)
            picks.append(pr[HALF-1:HALF+2].max(axis=0))
        target=np.median(picks, axis=0)
        delta=target-med[HALF]
        # match the value of the stem right beside the finger, keep profile shape
        med=np.clip(med+delta*0.85, 0, 255)
        return med, res
    A=match_near(A, above)
    B=match_near(B, below)
    if A is None and B is None:
        return 'no donor'
    W=src.shape[1]
    span=max(1, y1-y0)
    n=0
    for y in range(y0, y1+1):
        t=(y-y0)/span
        cx=float(m*y+c)
        parts=[]
        if A is not None:
            med,res=A
            k=min(len(res)-1, y-y0)
            parts.append((med, res[k]))
        if B is not None:
            med,res=B
            k=min(len(res)-1, y1-y)
            parts.append((med, res[k]))
        if len(parts)==2:
            med=(1-t)*parts[0][0]+t*parts[1][0]
            res=(1-t)*parts[0][1]+t*parts[1][1]
        else:
            med,res=parts[0]
        cols=np.clip(med+0.45*res, 0, 255)
        al=alpha_from(med)
        painted=[]
        for i,dx in enumerate(range(-HALF, HALF+1)):
            alpha=float(al[i])
            if alpha<0.05:
                continue
            xf=cx+dx
            x=int(np.floor(xf)); f=float(xf-x)
            for xx,w in ((x, 1-f), (x+1, f)):
                if w<0.08 or not (0<=xx<W):
                    continue
                if not is_finger(src[y,xx]):
                    continue
                aa=min(1.0, alpha*w if w>0.5 else alpha*w*1.15)
                # keep partial coverage only on edges; interior uses alpha
                aa=alpha if w>=0.55 else alpha*w/0.55*0.85
                if aa<0.04:
                    continue
                out[y,xx]=out[y,xx]*(1-aa)+cols[i]*aa
                painted.append(xx)
                n+=1
        if painted:
            Lp,Rp=min(painted), max(painted)
            for xx,fsh in ((Lp-1,0.05),(Lp-2,0.018),(Rp+1,0.05),(Rp+2,0.018)):
                if 0<=xx<W and is_finger(src[y,xx]) and xx not in painted:
                    out[y,xx]=out[y,xx]*(1-fsh)
    return f'y{y0}-{y1} ab{[(yy,round(cx,1)) for yy,cx in above[:4]]} be{[(yy,round(cx,1)) for yy,cx in below[:4]]} n{n}'

def process(i):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=src.copy()
    info=[]
    for t in tracks_from_diff(d):
        info.append(paint(out, src, t))
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
    return ' | '.join(info) if info else 'same'

if __name__=='__main__':
    for i in (378,396):
        print(i, process(i))
