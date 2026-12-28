import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from held import *
import os; os.makedirs('/root/r21/hd',exist_ok=True)
for n in range(int(sys.argv[1]),int(sys.argv[2])):
    out=compose(n); cv2.imwrite(f'/root/r21/hd/{n:04d}.png',np.clip(out,0,255).astype(np.uint8)); print(n,flush=True)
