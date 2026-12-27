import numpy as np
from PIL import Image
import stemv2e as s
ROOT=s.ROOT

def clone(out, src, track):
    pts=sorted(track)
    y0,y1=pts[0][0], pts[-1][0]
    ys=np.array([p[0] for p in pts], float)
    xs=np.array([p[1] for p in pts], float)
    m,c=np.polyfit(ys, xs, 1)
    above=s.collect(src, y0, -1, m, c, n=10)
    below=s.collect(src, y1, +1, m, c, n=10)
    if len(above)<2 and len(below)<2:
        return 'no donor'
    W=src.shape[1]
    span=max(1,y1-y0)
    n=0
    for y in range(y0, y1+1):
        cx=float(m*y+c)
        cands=[]
        if len(above)>=2:
            k=(y-y0) % len(above)
            # ping-pong so texture doesn't jump at wrap
            period=max(1, 2*len(above)-2)
            kk=(y-y0) % period
            if kk>=len(above):
                kk=period-kk
            cands.append((0, above[kk]))
        if len(below)>=2:
            period=max(1, 2*len(below)-2)
            kk=(y1-y) % period
            if kk>=len(below):
                kk=period-kk
            cands.append((1, below[kk]))
        t=(y-y0)/span
        # build blended donor profile by copying pixels
        profs=[]
        weights=[]
        for side, (dy, dcx) in cands:
            cols=[]
            for dx in np.linspace(-5, 5, 21):
                cols.append(s.sample(src, dy, dcx+dx))
            profs.append(np.stack(cols).astype(np.float32))
            weights.append((1-t) if side==0 else t)
        if len(profs)==2 and sum(weights)>0:
            w=np.array(weights); w=w/w.sum()
            prof=w[0]*profs[0]+w[1]*profs[1]
        else:
            prof=profs[0]
        # alpha from distance to background at ends
        bg=np.median(np.vstack([prof[0], prof[1], prof[-1], prof[-2]]), axis=0)
        dist=np.linalg.norm(prof-bg, axis=1)
        core=max(float(dist[8:13].max()), 16.0)
        al=np.clip((dist/core-0.16)/0.40, 0, 1)
        dxs=np.linspace(-5,5,21)
        al[np.abs(dxs)>=4.2]=0
        al[(np.abs(dxs)>=3.4)&(np.abs(dxs)<4.2)]*=0.4
        painted=[]
        for i,dx in enumerate(dxs):
            alpha=float(al[i])
            if alpha<0.05: continue
            xf=cx+dx
            x=int(np.floor(xf)); f=float(xf-x)
            for xx,ww in ((x,1-f),(x+1,f)):
                if ww<0.12 or not (0<=xx<W): continue
                if not s.is_finger(src[y,xx]): continue
                aa=alpha if ww>=0.5 else alpha*ww/0.5
                if aa<0.05: continue
                out[y,xx]=out[y,xx]*(1-aa)+prof[i]*aa
                painted.append(xx); n+=1
        if painted:
            Lp,Rp=min(painted), max(painted)
            for xx,fsh in ((Lp-1,0.045),(Rp+1,0.045)):
                if 0<=xx<W and s.is_finger(src[y,xx]) and xx not in painted:
                    out[y,xx]*=(1-fsh)
    return f'y{y0}-{y1} ab{len(above)} be{len(below)} n{n}'

def process(i):
    src=np.asarray(Image.open(f'{ROOT}/src/{i:04d}.png').convert('RGB')).astype(np.float32)
    v1=np.asarray(Image.open(f'{ROOT}/fixed2/{i:04d}.png').convert('RGB')).astype(np.float32)
    d=np.abs(src-v1).sum(2)>8
    out=src.copy()
    info=[clone(out, src, t) for t in s.tracks_from_diff(d)]
    Image.fromarray(np.clip(np.round(out),0,255).astype(np.uint8)).save(f'{ROOT}/fixed3/{i:04d}.png')
    return ' | '.join(info) if info else 'same'

if __name__=='__main__':
    for i in (378,396):
        print(i, process(i))
