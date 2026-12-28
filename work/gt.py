# gt.py out.jpg look shot:frame... : graded test frames from tst/ stacked on one sheet
import sys,cv2,numpy as np,ad_grade as G
o,l=sys.argv[1:3]; R=[]
for a in sys.argv[3:]:
    s,f=a.split(':'); c=cv2.imread('tst/%s/f_%04d.png'%(s,int(f)),-1)[...,:3]; R.append(np.clip(G.grain(np.clip(G.finish(c,l,int(f)),0,1),4),0,1))
v=np.vstack(R); cv2.imwrite(o,cv2.resize((v*255).astype(np.uint8),(1440,int(603*len(R))),interpolation=3))
