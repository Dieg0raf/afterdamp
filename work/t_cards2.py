import bpy,numpy as np,os
SP='/private/tmp/claude-501/-Users-diegorafael-Desktop-learning/807fc06a-d5df-49f0-ada7-dee23d78f78f/scratchpad'
out=[]
for k,q in (('boom',12),('boom',25),('boom',35),('boom',45),('boom',55),('fire',60)):
    i=bpy.data.images.load(f'cards/{k}/f_{q:04d}.exr'); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1]; v=a[...,0]; m=v>.3; print('C',k,q,'pct10-99',np.percentile(v[m],[10,25,50,75,90,99]).round(1),'g',np.percentile(a[...,1][m],[10,50,90]).round(2),'b',np.percentile(a[...,2][m],[10,50,90]).round(2))
    x=np.log1p(v)/np.log(1+np.percentile(v[m],99)); yy=np.linspace(0,h-1,300).astype(int); xx=np.linspace(0,w-1,300).astype(int); out.append(x[yy][:,xx])
np.save(SP+'/cards.npy',np.hstack(out))
