import os,random
R='.'
def phone_imgs():
    from PIL import Image,ImageDraw
    os.makedirs(f'{R}/cache/ph',exist_ok=True); o=[]
    for k in range(8):
        r=random.Random(k+3); W,H=540,1120; im=Image.new('RGB',(W,H),(4,5,7)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,96),fill=(18,20,24)); d.ellipse((W/2-26,22,W/2+26,74),fill=(70,74,82)); d.rounded_rectangle((W/2-60,80,W/2+60,90),4,fill=(60,63,70)); y=130
        while y<H-120:
            me=r.random()<.45; w=r.uniform(.42,.76)*W; n=r.choice((1,2,2,3,4)); h=34+n*38; x0=W-w-22 if me else 22; d.rounded_rectangle((x0,y,x0+w,y+h),26,fill=(44,86,140) if me else (52,55,62))
            for j in range(n): L=(w-44)*(1 if j<n-1 else r.uniform(.35,.95)); d.rectangle((x0+22,y+20+j*38,x0+22+L,y+20+j*38+25),fill=(2,2,3))
            y+=h+r.choice((10,14,30))
        d.rounded_rectangle((22,H-84,W-22,H-34),24,outline=(70,74,82),width=3); f=f'{R}/cache/ph/p{k}.png'; im.save(f); o.append(f)
    return o

phone_imgs()
