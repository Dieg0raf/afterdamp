# strip.py shot first last step out.jpg : consecutive graded frames on one sheet
import sys; sys.path.insert(0,'.')
import cv2,numpy as np,v_edl as E,v_edit as V
s,f0,f1,st,o=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]; a=E.F(s); I=[]
for i in range(f0,f1,st):
    f=cv2.resize(V.frame(a+i,False),(640,268),interpolation=3); cv2.putText(f,f'{i} {f.mean():.0f}',(8,24),0,.7,(255,255,255),2); I.append(f)
while len(I)%3: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+3]) for k in range(0,len(I),3)]))
