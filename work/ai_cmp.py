# before and after, graded: ai_cmp.py out.jpg look clip outclip frame [clip outclip frame ...]
import cv2,numpy as np,sys
from ad_grade import finish,grain
o=[]; a=sys.argv[3:]
for i in range(0,len(a),3):
    s,t,f=a[i:i+3]
    for d in('src/'+s,'out/'+t): x=cv2.imread(f'ai/{d}/f_{int(f):04d}.png',-1)[...,:3]; o.append((np.clip(grain(finish(x,sys.argv[2])),0,1)*255).astype(np.uint8))
cv2.imwrite(sys.argv[1],cv2.resize(np.vstack(o),None,fx=.75,fy=.75,interpolation=3),[1,92])
