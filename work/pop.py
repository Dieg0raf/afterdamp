# pop.py shot frame out.jpg : where the pop is, three frames in a row, cropped
import sys;sys.path.insert(0,'.')
import cv2,numpy as np,v_edl as E,v_edit as V
s,i,o=sys.argv[1],int(sys.argv[2]),sys.argv[3];a=E.F(s);f=[V.frame(a+i+k) for k in(-1,0,1)]
g=[cv2.cvtColor(x,6).astype(np.float32) for x in f];d=np.abs(cv2.GaussianBlur(g[1]-(g[0]+g[2])/2,(0,0),12));y,x=np.unravel_index(d.argmax(),d.shape);print('at',x,y,d.max())
y0=min(max(y-150,0),504);x0=min(max(x-200,0),1520);cv2.imwrite(o,np.hstack([q[y0:y0+300,x0:x0+400] for q in f]))
