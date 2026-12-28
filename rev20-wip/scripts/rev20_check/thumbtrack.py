import sys, json; sys.path.insert(0,'/root/r20/py')
from track import *
from PIL import ImageDraw
poly404=[(722,236),(745,234),(760,245),(767,262),(760,290),(752,310),(740,340),(722,380),(708,420),(700,460),(695,500),(690,560),(560,560),(560,420),(605,410),(620,400),(635,385),(645,370),(655,350),(665,330),(672,315),(680,300),(690,280),(700,262),(712,248)]
def polymask(poly):
    im=Image.new('L',(1280,720),0); ImageDraw.Draw(im).polygon([tuple(p) for p in poly],fill=255)
    return np.asarray(im)>127
def xform(poly,s,tx,ty,c=(700,250)):
    return [(s*(x-c[0])+c[0]+tx, s*(y-c[1])+c[1]+ty) for x,y in poly]
if __name__=='__main__':
  polys={404:poly404}
  for rng in (range(405,446), range(403,398,-1)):
      cur=poly404; prev=404
      for n in rng:
          R=load(prev); I=load(n)
          m=polymask(cur); ys,xs=np.nonzero(m)
          box=(max(0,xs.min()-20),max(0,ys.min()-20),min(1280,xs.max()+20),min(720,ys.max()+20))
          valid=erode(handmask(I),2)
          r=fit(R,I,box,(1,0,0),valid)
          cur=xform(cur,*r[1:]); polys[n]=cur; prev=n
          print(n,[round(float(v),3) for v in r],flush=True)
  json.dump({int(k):v for k,v in polys.items()},open('/root/r20/thumb_polys.json','w'))
