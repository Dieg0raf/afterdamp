# contact sheet: cs.py out.jpg img img ... (2 across)
import sys; from PIL import Image,ImageDraw
o,*L=sys.argv[1:]; n=2; w=960; h=402; S=Image.new('RGB',(n*w,((len(L)+1)//2)*h))
for i,f in enumerate(L): im=Image.open(f).convert('RGB').resize((w,h)); ImageDraw.Draw(im).text((8,6),f.split('/')[-1][:-4],fill=(255,255,0)); S.paste(im,((i%n)*w,(i//n)*h))
S.save(o,quality=90)
