# contact sheet of a film: sheet.py film.mp4 out.jpg start end step cols width
import cv2,sys,numpy as np
f,o,a,b,s,c,w=sys.argv[1:8]; a,b,s,c,w=float(a),float(b),float(s),int(c),int(w); v=cv2.VideoCapture(f); fps=v.get(5); g=[]; t=a
while t<b:
    v.set(1,int(t*fps)); ok,x=v.read()
    if not ok: break
    h=round(x.shape[0]*w/x.shape[1]); x=cv2.resize(x,(w,h),interpolation=3); cv2.putText(x,f'{t:.1f}',(6,h-8),0,.5,(0,230,255),1); g.append(x); t+=s
while len(g)%c: g.append(g[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(g[i:i+c]) for i in range(0,len(g),c)]),[1,88]); print(len(g),fps,v.get(7)/fps)
