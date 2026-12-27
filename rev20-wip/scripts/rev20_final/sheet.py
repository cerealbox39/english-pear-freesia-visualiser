import sys
from PIL import Image, ImageDraw
src,out,box,frames,cols,scale=sys.argv[1],sys.argv[2],tuple(map(int,sys.argv[3].split(','))),[int(x) for x in sys.argv[4].split(',')],int(sys.argv[5]),float(sys.argv[6])
ims=[]
for n in frames:
    im=Image.open(f'{src}/{n:04d}.png').convert('RGB').crop(box)
    im=im.resize((int(im.width*scale),int(im.height*scale)),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im); d.rectangle((0,0,44,14),fill=(0,0,0)); d.text((2,1),str(n),fill=(255,255,0)); ims.append(im)
w,h=ims[0].size; rows=(len(ims)+cols-1)//cols
o=Image.new('RGB',(w*cols+4*(cols-1),h*rows+4*(rows-1)),(20,20,20))
for i,im in enumerate(ims): o.paste(im,((i%cols)*(w+4),(i//cols)*(h+4)))
o.save(out,quality=88)
