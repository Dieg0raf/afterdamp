import sys; sys.argv=['x','none']
import ai_v2v as V,mlx.core as mx,time
from mlx_video.models.wan_2 import vae22 as Q
d=V.vae('dec'); z=mx.random.normal((1,1,34,80,48)).astype(V.DT)
V.ON[0]=True
def tm(n,f):
    mx.reset_peak_memory(); t=time.time(); y=f(); mx.eval(y); print(f'{n:12s} {y.shape} {time.time()-t:5.2f}s peak {mx.get_peak_memory()/1e9:.1f}'); return y
for k in range(2):
    x=tm('conv1',lambda:d.decoder.conv1(d.conv2(z)))
    for i,l in enumerate(d.decoder.middle): x=tm(f'mid{i}',lambda:l(x))
    for i,u in enumerate(d.decoder.upsamples):
        x0=x
        for j,m in enumerate(u.upsamples): x=tm(f'up{i}.{j} {type(m).__name__[:5]}',(lambda:m(x,k==0)) if isinstance(m,Q.Resample) else (lambda:m(x)))
        if u.avg_shortcut is not None: x=x+tm('short',lambda:u.avg_shortcut(x0,k==0))
    x=tm('head',lambda:d.decoder.head(x))
