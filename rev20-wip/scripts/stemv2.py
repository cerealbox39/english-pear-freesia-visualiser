import numpy as np, cv2
from PIL import Image

ROOT='/workspace/perfume-handoff/rev20-work'

def skin_mask(a):
    r,g,b=a[...,0].astype(int),a[...,1].astype(int),a[...,2].astype(int)
    return (r>g+18)&(r>b+35)&(r>140)

def runs_of(xs, gap=2):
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
    H=d.shape[0]
    for y in range(H):
        xx=np.where(d[y])[0]
        for s,e in runs_of(xx,3):
            cx=(s+e)/2
            placed=False
            for t in tracks:
                if abs(t[-1][1]-cx)<7 and y-t[-1][0]<=6:
                    t.append((y,cx,s,e)); placed=True; break
            if not placed:
                tracks.append([(y,cx,s,e)])
    return [t for t in tracks if len(t)>=4]

def stem_score(a, skin):
    # pale grey-sage: brighter than lawn, low saturation-ish, not skin
    f=a.astype(np.float32)
    lum=f.mean(2)
    # local lawn darkness
    return lum, skin

def find_center(a, skin, y, xguess, rad=10):
    H,W=skin.shape
    if not (0<=y<H): return None
    lum=a[y].astype(np.float32).mean(1)
    x0=max(1,int(round(xguess))-rad); x1=min(W-2,int(round(xguess))+rad)
    best=None
    for x in range(x0,x1+1):
        if skin[y,x]: continue
        # stem is lighter than local sides
        left=lum[max(0,x-8):max(0,x-4)]
        right=lum[min(W,x+5):min(W,x+9)]
        side=np.concatenate([left,right]) if len(left)+len(right) else np.array([lum[x]])
        contrast=lum[x]-np.median(side)
        # prefer pale
        score=contrast - 0.15*abs(x-xguess)
        if best is None or score>best[0]:
            best=(score,x,contrast)
    if best is None or best[2]<8:
        return None
    # refine center as weighted
    x=best[1]
    xs=[]; ws=[]
    for k in range(x-5,x+6):
        if 0<=k<W and not skin[y,k]:
            left=lum[max(0,k-8):max(0,k-4)]; right=lum[min(W,k+5):min(W,k+9)]
            side=np.concatenate([left,right])
            c=lum[k]-np.median(side)
            if c>4:
                xs.append(k); ws.append(c)
    if ws:
        cx=float(np.average(xs,weights=ws))
    else:
        cx=float(x)
    return cx

def visible_rows(a, skin, y_start, direction, xguess, slope, limit=28):
    rows=[]
    miss=0
    y=y_start
    xg=xguess
    for _ in range(limit):
        y += direction
        xg += direction*slope
        if not (0<=y<a.shape[0]): break
        cx=find_center(a, skin, y, xg, rad=8)
        if cx is None:
            miss+=1
            if miss>=3: break
            continue
        miss=0
        rows.append((y,cx))
        xg=cx
    return rows

def profile_at(a, skin, y, cx, half=8):
    W=a.shape[1]
    cols=[]
    for dx in range(-half, half+1):
        x=int(round(cx))+dx
        if 0<=x<W:
            cols.append(a[y,x].astype(np.float32))
        else:
            cols.append(np.array([140,145,70],np.float32))
    cols=np.stack(cols)
    # background from outer offsets if not skin
    bg=[]
    for dx in list(range(-half,-half+3))+list(range(half-2,half+1)):
        x=int(round(cx))+dx
        if 0<=x<W and not skin[y,x]:
            bg.append(a[y,x].astype(np.float32))
    if len(bg)<2:
        bgc=np.array([140,145,72],np.float32)
    else:
        bgc=np.median(bg,axis=0)
    dist=np.linalg.norm(cols-bgc,axis=1)
    core=np.percentile(dist[half-2:half+3], 80)
    core=max(core, 18)
    alpha=np.clip(dist/core, 0, 1)
    # suppress if the sample itself is skin
    for i,dx in enumerate(range(-half,half+1)):
        x=int(round(cx))+dx
        if 0<=x<W and skin[y,x]:
            alpha[i]=0
    alpha=np.clip((alpha-0.08)/0.75, 0, 1)
    return cols, alpha

def paint_track(out, src, skin, track):
    ys=[p[0] for p in track]
    y0,y1=min(ys),max(ys)
    # slope from painted centers
    ty=np.array([p[0] for p in track],float)
    tx=np.array([p[1] for p in track],float)
    if len(ty)>=2:
        slope=float(np.polyfit(ty, tx, 1)[0])
    else:
        slope=0
    top_x=float(np.mean([p[1] for p in track if p[0]<=y0+2]))
    bot_x=float(np.mean([p[1] for p in track if p[0]>=y1-2]))
    above=visible_rows(src, skin, y0, -1, top_x, slope, limit=26)
    below=visible_rows(src, skin, y1, +1, bot_x, slope, limit=26)
    if len(above)<3 and len(below)<3:
        return 0, 'no donor'
    # centers at joins
    if above:
        ay=np.array([p[0] for p in above[:8]],float)
        ax=np.array([p[1] for p in above[:8]],float)
        if len(ay)>=2:
            ma,ca=np.polyfit(ay,ax,1)
        else:
            ma,ca=slope, above[0][1]-slope*above[0][0]
    if below:
        by=np.array([p[0] for p in below[:8]],float)
        bx=np.array([p[1] for p in below[:8]],float)
        if len(by)>=2:
            mb,cb=np.polyfit(by,bx,1)
        else:
            mb,cb=slope, below[0][1]-slope*below[0][0]

    half=8
    n=0
    H,W=src.shape[:2]
    for y in range(y0, y1+1):
        # target center
        if above and below:
            t=(y-y0)/max(1,(y1-y0))
            cx=(1-t)*(ma*y+ca)+t*(mb*y+cb)
        elif above:
            cx=ma*y+ca
        else:
            cx=mb*y+cb
        # donor profiles
        profs=[]
        if above:
            # continue texture: mirror distance from join
            dist=y0-y  # negative or 0? y>=y0 so dist<=0
            idx=min(len(above)-1, max(0, y-y0))
            # walk into above rows
            dy, dcx = above[min(len(above)-1, (y-y0) % len(above))]
            # better: sequential
            dy, dcx = above[min(len(above)-1, y-y0)]
            cols,al=profile_at(src, skin, dy, dcx, half)
            profs.append((cols,al, 1.0))
        if below:
            dy, dcx = below[min(len(below)-1, y1-y)]
            cols,al=profile_at(src, skin, dy, dcx, half)
            profs.append((cols,al, 1.0))
        if above and below:
            t=(y-y0)/max(1,(y1-y0))
            cols=(1-t)*profs[0][0]+t*profs[1][0]
            al=(1-t)*profs[0][1]+t*profs[1][1]
        else:
            cols,al=profs[0][0], profs[0][1]
        for i,dx in enumerate(range(-half,half+1)):
            x=int(round(cx))+dx
            if not (0<=x<W): continue
            if not skin[y,x]:
                continue
            alpha=float(al[i])
            if alpha<=0.03: continue
            out[y,x]=out[y,x]*(1-alpha)+cols[i]*alpha
            n+=1
        # contact shadow just outside stem on skin
        # find span where alpha>0.25
        on=np.where(al>0.25)[0]
        if len(on):
            left=on.min()-half
            right=on.max()-half
            for dx,fall in [(left-1,0.10),(left-2,0.05),(right+1,0.10),(right+2,0.05)]:
                x=int(round(cx))+dx
                if 0<=x<W and skin[y,x]:
                    out[y,x]=out[y,x]*(1-fall)
    return n, f'above {len(above)} below {len(below)} y {y0}-{y1}'

def process(i):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=src.copy()
    skin=skin_mask(src.astype(np.uint8))
    info=[]
    if d.sum()==0:
        Image.fromarray(src.astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
        return 'same'
    tracks=tracks_from_diff(d)
    for t in tracks:
        n,msg=paint_track(out, src, skin, t)
        info.append(f'{msg} n={n}')
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
    return '; '.join(info)

if __name__=='__main__':
    for i in [378,396]:
        print(i, process(i))
