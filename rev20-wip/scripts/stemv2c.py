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
            if e-s+1 < 4:
                continue
            cx=(s+e)/2.0
            placed=False
            for t in tracks:
                if abs(t[-1][1]-cx)<7 and y-t[-1][0]<=6:
                    t.append((y,cx,s,e)); placed=True; break
            if not placed:
                tracks.append([(y,cx,s,e)])
    return [t for t in tracks if len(t)>=8]

def lum(row):
    return row.astype(np.float32).mean()

def center_on_row(a, skin, y, guess, rad=6):
    H,W=skin.shape
    if not (0<=y<H): return None
    L=a[y].astype(np.float32).mean(1)
    best=None
    for x in range(max(2,int(round(guess))-rad), min(W-3,int(round(guess))+rad)+1):
        if skin[y,x]:
            continue
        side=[]
        for k in list(range(x-8,x-4))+list(range(x+5,x+9)):
            if 0<=k<W and not skin[y,k]:
                side.append(L[k])
        if len(side)<3: continue
        contrast=float(L[x]-np.median(side))
        score=contrast-0.3*abs(x-guess)
        if best is None or score>best[0]:
            best=(score, float(x), contrast)
    if best is None or best[2]<8:
        return None
    x=int(best[1])
    xs=[]; ws=[]
    for k in range(x-3,x+4):
        if not (0<=k<W) or skin[y,k]: continue
        side=[]
        for q in list(range(k-8,k-4))+list(range(k+5,k+9)):
            if 0<=q<W and not skin[y,q]: side.append(L[q])
        if len(side)<3: continue
        c=float(L[k]-np.median(side))
        if c>5:
            xs.append(k); ws.append(c)
    if not ws: return best[1]
    return float(np.average(xs, weights=ws))

def collect(a, skin, y_edge, direction, guess, n=24):
    rows=[]; xg=guess; miss=0; y=y_edge
    for _ in range(n+8):
        y += direction
        if not (1<=y<a.shape[0]-1): break
        cx=center_on_row(a, skin, y, xg, rad=5)
        if cx is None:
            miss += 1
            if miss>=3: break
            continue
        miss=0
        rows.append((y,cx))
        xg=cx
        if len(rows)>=n: break
    return rows

def sample_profile(a, skin, y, cx, half=6):
    W=a.shape[1]
    cols=[]; ok=[]
    for dx in range(-half, half+1):
        # bilinear in x
        xf=cx+dx
        x0=int(np.floor(xf)); f=xf-x0
        if not (0<=x0<W-1):
            cols.append(np.zeros(3,np.float32)); ok.append(False); continue
        col=(1-f)*a[y,x0]+f*a[y,x0+1]
        cols.append(col.astype(np.float32))
        ok.append((not skin[y,x0]) and (not skin[y,min(W-1,x0+1)]))
    cols=np.stack(cols)
    ok=np.array(ok)
    bg=[]
    for dx in (-half,-half+1,half-1,half):
        i=dx+half
        if ok[i]: bg.append(cols[i])
    bgc=np.median(bg,axis=0) if bg else np.array([140,144,72],np.float32)
    dist=np.linalg.norm(cols-bgc, axis=1)
    # stem core is the lighter grey pixels near center
    core=float(np.max(dist[half-2:half+3])) if ok[half-2:half+3].any() else 30
    core=max(core, 18.0)
    alpha=np.clip((dist/core-0.28)/0.55, 0, 1)
    alpha[~ok]=0
    # suppress far sides so the halo doesn't become a rectangle
    for i,dx in enumerate(range(-half,half+1)):
        if abs(dx)>=5:
            alpha[i]=0
        elif abs(dx)==4:
            alpha[i]*=0.35
    return cols, alpha

def paint(out, src, skin, track):
    rows={p[0]: (p[1], p[3]-p[2]+1) for p in track}
    y0,y1=min(rows), max(rows)
    ys=np.array(sorted(rows), float)
    xs=np.array([rows[int(y)][0] for y in ys])
    m,c=np.polyfit(ys, xs, 1)
    above=collect(src, skin, y0, -1, float(m*y0+c), n=28)
    below=collect(src, skin, y1, +1, float(m*y1+c), n=28)
    if len(above)<3 and len(below)<3:
        return 'no donor'
    half=6
    W=src.shape[1]
    n=0
    span=max(1, y1-y0)
    for y in range(y0, y1+1):
        cx=float(m*y+c)
        parts=[]
        if above:
            # continue texture: row just above the gap maps to first donor row
            k=min(len(above)-1, y-y0)
            # if gap longer, walk further then wrap gently by reflecting
            if y-y0 >= len(above):
                k=len(above)-1-((y-y0-len(above)) % len(above))
            dy,dc=above[k]
            parts.append(('a',)+sample_profile(src, skin, dy, dc, half))
        if below:
            k=min(len(below)-1, y1-y)
            if y1-y >= len(below):
                k=len(below)-1-((y1-y-len(below)) % len(below))
            dy,dc=below[k]
            parts.append(('b',)+sample_profile(src, skin, dy, dc, half))
        if len(parts)==2:
            t=(y-y0)/span
            # favour the nearer end so joins keep that end's texture
            cols=(1-t)*parts[0][1]+t*parts[1][1]
            al=(1-t)*parts[0][2]+t*parts[1][2]
        else:
            cols, al = parts[0][1], parts[0][2]
        painted=[]
        for i,dx in enumerate(range(-half, half+1)):
            xf=cx+dx
            x=int(round(xf))
            if not (0<=x<W):
                continue
            alpha=float(al[i])
            if alpha<0.08:
                continue
            # paint the skin pixel and, at joins, allow a little overlap onto non-skin only if it's the finger edge? no
            if not skin[y,x]:
                continue
            out[y,x]=out[y,x]*(1-alpha)+cols[i]*alpha
            painted.append(x)
            n+=1
        if painted:
            L=min(painted); R=max(painted)
            for x,f in ((L-1,0.06),(L-2,0.025),(R+1,0.06),(R+2,0.025)):
                if 0<=x<W and skin[y,x]:
                    out[y,x]*=(1-f)
    return f'y{y0}-{y1} ab{len(above)} be{len(below)} n{n}'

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
