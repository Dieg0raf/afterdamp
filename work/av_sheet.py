# contact sheet of the figure library: av_sheet.py out.jpg Male|Female
import cv2,glob,numpy as np,os,sys
o=[]
for d in sorted(glob.glob('dl/rb/Avatars/*/*')):
    n=os.path.basename(d); f='Female' in n
    if (sys.argv[2]=='Female')!=f or n.startswith(('Police','Military','Fire','Medical','Sports','Pilot','Security')): continue
    p=[x for x in glob.glob(d+'/*.png')+glob.glob(d+'/*/*.png') if 'exture' not in x]
    if not p: continue
    x=cv2.imread(p[0],-1); x=x.astype(np.float32)/(257 if x.dtype==np.uint16 else 1)
    if x.shape[2]==4: a=x[...,3:]/255; ys,xs=np.where(a[...,0]>.1); x=x[...,:3]*a+110*(1-a); x=x[ys.min():ys.max(),max(0,xs.min()):xs.max()]
    x=cv2.resize(x,(int(x.shape[1]*320/x.shape[0]),320),interpolation=3); w=x.shape[1]; x=x[:,max(0,w//2-72):w//2+72]; q=np.full((330,150,3),110,np.uint8); q[5:325,:x.shape[1]]=np.clip(x,0,255); cv2.putText(q,n.replace('Construction','Con').replace('Business','Bus'),(2,12),0,.36,(0,0,255),1); o.append(q)
c=13
while len(o)%c: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]))
