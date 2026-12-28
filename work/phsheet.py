import cv2,glob,numpy as np
g=[]
for f in sorted(glob.glob('ref/th/*.*g')):
    x=cv2.imread(f,-1)
    if x is None: print('bad',f); continue
    if x.ndim==3 and x.shape[2]==4: a=x[...,3:]/255.; x=(x[...,:3]*a+60*(1-a)).astype(np.uint8)
    h,w=x.shape[:2]; s=230/max(h,w); x=cv2.resize(x,(int(w*s),int(h*s)),interpolation=3); c=np.zeros((250,232,3),np.uint8); c[:x.shape[0],:x.shape[1]]=x; cv2.putText(c,f.split('/')[-1][:24],(2,244),0,.4,(0,230,255),1); g.append(c)
while len(g)%8: g.append(g[0]*0)
cv2.imwrite('ref/th.jpg',np.vstack([np.hstack(g[i:i+8]) for i in range(0,len(g),8)]),[1,88]); print(len(g))
