import bpy,numpy as np,glob,os
SP='/private/tmp/claude-501/-Users-diegorafael-Desktop-learning/807fc06a-d5df-49f0-ada7-dee23d78f78f/scratchpad'
out=[]
def rd(p):
    i=bpy.data.images.load(p); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h,w,4)[...,0]
for k,ix in (('fire',(10,40,70,95)),('boom',(10,25,40,60,90,130)),('big',(35,60,100,140))):
    fs=sorted(glob.glob(f'cards/{k}/f_*.exr')); D={int(os.path.basename(p)[2:6]):p for p in fs}
    print('C',k,len(fs),rd(fs[0]).shape,' '.join(f'{q}:{(rd(D[q])>.6).mean()*100:.0f}' for q in sorted(D)[::10]))
    for q in ix:
        q=min(D,key=lambda z:abs(z-q)); a=rd(D[q])[::-1]; a=1-np.exp(-a*.5); yy=np.linspace(0,a.shape[0]-1,220).astype(int); xx=np.linspace(0,a.shape[1]-1,140).astype(int); out.append(a[yy][:,xx])
np.save(SP+'/cards.npy',np.hstack(out))
