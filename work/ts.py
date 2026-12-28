# graded edit frames for a quick look: ts.py out.jpg cols [shot:k | n] ...
import os,sys; os.environ.setdefault('DRAFT','1')
import ad_edit as E,cv2,numpy as np,ad_edl as d
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[3:]; c=int(sys.argv[2]); ix=[int(d.at(a.split(':')[0])*24)+int(a.split(':')[1]) if ':' in a else int(a) for a in A]; w=1920//c; h=int(w*804/1920)
with ThreadPoolExecutor(3) as ex: I=list(ex.map(E.frame,ix))
rows=[]; I=[cv2.putText(cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA),a,(6,14),0,.42,(0,230,255),1,cv2.LINE_AA) for q,a in zip(I,A)]
while len(I)%c: I.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]),[1,90])
