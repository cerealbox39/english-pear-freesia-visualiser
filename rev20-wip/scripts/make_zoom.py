from PIL import Image, ImageDraw
rows=[]
for i,box in [(396,(662,268,728,362)), (378,(628,258,718,356))]:
    ims=[]
    for folder,lab in [('src','rev19'),('fixed2','v1'),('fixed3','v2')]:
        im=Image.open(f'{folder}/{i:04d}.png').convert('RGB').crop(box)
        sc=5
        im=im.resize((im.width*sc, im.height*sc), Image.Resampling.LANCZOS)
        canvas=Image.new('RGB',(im.width, im.height+22),(18,18,18))
        canvas.paste(im,(0,22))
        ImageDraw.Draw(canvas).text((6,4), f'frame {i}  {lab}', fill=(255,230,80))
        ims.append(canvas)
    W=ims[0].width
    row=Image.new('RGB',(W*3+16, ims[0].height),(18,18,18))
    for j,im in enumerate(ims):
        row.paste(im,(j*(W+8),0))
    rows.append(row)
W=max(r.width for r in rows)
H=sum(r.height for r in rows)+10
out=Image.new('RGB',(W,H),(18,18,18))
y=0
for r in rows:
    out.paste(r,(0,y)); y+=r.height+10
out.save('stem_fix_v2_zoom.jpg', quality=92)
print(out.size)
