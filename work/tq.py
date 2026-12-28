# graded contact sheet of the full-quality timing frames: tq.py out.jpg cols shot shot ...
import cv2,numpy as np,sys,glob,ad_edl as E
from ad_grade import finish,grain
c=int(sys.argv[2]); o=[]
for s in sys.argv[3:]:
    p=sorted(glob.glob(f'stills/{s}T_*.png'))[1]; x=(np.clip(grain(finish(cv2.imread(p,-1),E.LK[s] if s in E.LK else 'dawn')),0,1)*255).astype(np.uint8); x=cv2.resize(x,(1920//c,804//c),interpolation=cv2.INTER_AREA); cv2.putText(x,s,(8,18),0,.5,(0,230,255),1,cv2.LINE_AA); o.append(x)
while len(o)%c: o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,90])
