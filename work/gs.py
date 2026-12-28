# grid of graded test stills: gs.py out.jpg cols look file file ...
import cv2,numpy as np,sys
from ad_grade import finish,grain
c=int(sys.argv[2]); o=[]
for p in sys.argv[4:]:
    x=(np.clip(grain(finish(cv2.imread(f'stills/{p}.png',-1),sys.argv[3])),0,1)*255).astype(np.uint8); x=cv2.resize(x,(1920//c,804//c),interpolation=cv2.INTER_AREA); cv2.putText(x,p,(8,18),0,.5,(0,230,255),1,cv2.LINE_AA); o.append(x)
while len(o)%c: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,90])
