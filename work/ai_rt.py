# round trip through the video encoder only, to check colour, size, memory and speed
import sys; sys.argv=['x','none']+sys.argv[1:]
import ai_v2v as V,mlx.core as mx,numpy as np,cv2,time
from mlx_video.models.wan_2.vae22 import denormalize_latents
c=sys.argv[2]; n=int(sys.argv[3]); p,x,t,h=V.frames(c,1280,544,0,n); t0=time.time(); e=V.vae('enc'); z=e.encode(mx.array(x[None,...,::-1].copy()*2-1).astype(V.DT)).astype(mx.float32); mx.eval(z); print('enc',z.shape,round(time.time()-t0,1),'s std',float(z.std()),'mean',float(z.mean()),'peak',round(mx.get_peak_memory()/1e9,1)); del e; mx.clear_cache(); mx.reset_peak_memory(); t0=time.time()
d=V.vae('dec'); o=V.sdecode(d,denormalize_latents(z).astype(V.DT)); print('dec',o.shape,round(time.time()-t0,1),'s peak',round(mx.get_peak_memory()/1e9,1)); y=np.clip(o[...,::-1]/2+.5,0,1); print('error',[round(float(np.abs(y[i]-x[i]).mean()),4) for i in (0,n//2,n-1)])
cv2.imwrite(sys.argv[4],np.vstack([x[n//2],y[n//2]])*255)
