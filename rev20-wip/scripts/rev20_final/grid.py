import sys
from PIL import Image, ImageDraw
n=int(sys.argv[1]); x0,y0,x1,y1=map(int,sys.argv[2].split(',')); sc=float(sys.argv[3]); out=sys.argv[4]
im=Image.open(f'/root/r20/f19/{n:04d}.png').convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS)
d=ImageDraw.Draw(im)
for x in range((x0//20+1)*20,x1,20): d.line(((x-x0)*sc,0,(x-x0)*sc,im.height),fill=(255,0,0) if x%100 else (0,0,255)); d.text(((x-x0)*sc+2,2),str(x),fill=(255,255,255))
for y in range((y0//20+1)*20,y1,20): d.line((0,(y-y0)*sc,im.width,(y-y0)*sc),fill=(255,0,0) if y%100 else (0,0,255)); d.text((2,(y-y0)*sc+2),str(y),fill=(255,255,255))
d.text((im.width-40,im.height-14),str(n),fill=(255,255,0))
im.save(out)
