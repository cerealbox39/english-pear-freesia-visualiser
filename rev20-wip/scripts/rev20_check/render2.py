import sys, os, shutil; sys.path.insert(0,'/root/r20/py')
from final4 import *
from hollows import hollow_frame
os.makedirs('/root/r20/out2',exist_ok=True)
H0,H1=339,599
for n in range(631):
    dst=f'/root/r20/out2/{n:04d}.png'
    if not (H0<=n<=H1): shutil.copyfile(f'/root/r20/f19/{n:04d}.png',dst); continue
    I=load(n); O=hollow_frame(I)
    if FIRST<=n<=LAST: O=plant_frame(n,O)
    Image.fromarray(np.clip(np.round(O),0,255).astype(np.uint8)).save(dst)
    if n%20==0: print(n,flush=True)
print('done')
