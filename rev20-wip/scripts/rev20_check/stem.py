import sys; sys.path.insert(0,'/root/r20/py')
from track import *
plate=np.load('/root/r20/plate.npy')
r,g,b=[plate[...,i] for i in range(3)]
stemness=b-0.62*g   # grey/cream stem high, olive ground low
ctrl=[(701,262),(700,280),(693,300),(690,320),(687,340),(684.5,360),(683,380),(682,400),(682,420),(683,440),(685,460),(687,480),(688,494)]
ys=np.arange(258,495)
guess=np.interp(ys,[p[1] for p in ctrl],[p[0] for p in ctrl])
cl={}
for y,gx in zip(ys,guess):
    xs=np.arange(int(round(gx))-3,int(round(gx))+4)
    v=stemness[y,xs]
    # subpixel centroid of positive part
    w=np.clip(v-np.median(stemness[y,int(gx)-12:int(gx)+13]),0,None)
    cl[y]=float((xs*w).sum()/w.sum()) if w.sum()>0 else float(gx)
cv=np.array([cl[y] for y in ys])
sm=np.convolve(np.pad(cv,5,mode='edge'),np.ones(11)/11,mode='valid')
np.save('/root/r20/centerline.npy',np.stack([ys,sm],1))
# width profile
for y in range(260,481,20):
    x=int(round(sm[y-258])); print(y, round(sm[y-258],1), np.round(stemness[y,x-6:x+7]).astype(int).tolist())
