import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
from PIL import ImageDraw
H,W=720,1280
EDG={int(k):v for k,v in json.load(open('/root/r20/edges_open.json')).items()}
POL={int(k):v for k,v in json.load(open('/root/r20/thumb_polys.json')).items()}
poly399=[(735,244),(752,242),(770,250),(780,270),(780,300),(770,320),(760,340),(745,370),(735,400),(728,430),(722,460),(715,500),(710,560),(560,560),(560,432),(600,430),(620,420),(640,410),(655,395),(665,380),(675,360),(683,340),(690,320),(697,300),(705,285),(712,268),(720,256)]
for n in range(399,403): POL[n]=poly399
def polymask(poly):
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([tuple(p) for p in poly],fill=255)
    return np.asarray(im)>127
def thumb_region(n):
    """region (not yet intersected with hand) that is thumb/palm, i.e. in front of the stem"""
    if n<=398:
        ys,xs=EDG[n]; ys=np.array(ys); xs=np.array(xs)
        reg=np.zeros((H,W),bool)
        yy=np.arange(H)
        for y in range(H):
            if y<ys.min(): continue
            if y>ys.max(): reg[y,:]=True; continue
            x=np.interp(y,ys,xs); reg[y,int(np.floor(x)):]=True
        # nothing right of thumb matters in open pose; keep
        return reg
    return polymask(POL[n])
