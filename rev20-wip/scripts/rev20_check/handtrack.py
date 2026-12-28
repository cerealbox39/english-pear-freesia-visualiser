import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
def run(K, frames, box, out):
    R=load(K); p=(1,0,0); res={}
    for n in frames:
        I=load(n)
        valid=erode(handmask(I),3)
        r=fit(R,I,box,p,valid); p=r[1:]
        res[n]=[float(v) for v in r]; print(K,n,[round(float(v),3) for v in r],flush=True)
    return res
if __name__=='__main__':
    res={}
    box=(600,240,820,560)
    res.update(run(390, list(range(390,399)), box, res))
    res.update(run(390, list(range(389,365,-1)), box, res))
    json.dump(res,open('/root/r20/hand_open.json','w'))
