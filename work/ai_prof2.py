import sys; sys.argv=['x','none']
import ai_v2v as V,mlx.core as mx,mlx.nn as nn,time
d=V.vae('dec'); m=d.decoder.upsamples[3].upsamples[1]; r=m.residual; x=mx.random.normal((1,4,272,640,256)).astype(V.DT); mx.eval(x)
def tm(n,f,k=3):
    mx.eval(f()); mx.reset_peak_memory(); t=time.time(); [mx.eval(f()) for _ in range(k)]; print(f'{n:14s} {(time.time()-t)/k*1000:6.0f} ms peak {mx.get_peak_memory()/1e9:.1f}')
tm('norm',lambda:r.layer_0(x)); tm('silu',lambda:nn.silu(x)); tm('conv',lambda:r.layer_2(x))
w=r.layer_2.weight; print(w.shape,w.dtype,r.layer_2.bias.dtype)
q=mx.concatenate([x[:,0],x[:,1],x[:,2]],-1); mx.eval(q); wt=mx.contiguous(w.transpose(0,2,3,1,4).reshape(256,3,3,-1)); mx.eval(wt)
tm('concat',lambda:mx.concatenate([x[:,0],x[:,1],x[:,2]],-1)); tm('conv one',lambda:mx.conv_general(q,wt,padding=(1,1)))
tm('one per t',lambda:sum(mx.conv_general(x[:,k],w[:,k],padding=(1,1)) for k in range(3)))
pt=[mx.contiguous(w[:,k]) for k in range(3)]; mx.eval(pt); tm('all pairs',lambda:[mx.conv_general(x[:,0:1].reshape(1,272,640,256),pt[k],padding=(1,1)) for k in range(3)])
bn=mx.compile(lambda x,g:x*mx.rsqrt(mx.maximum(mx.sum(x*x,axis=-1,keepdims=True),1e-24))*16.*g); tm('norm comp',lambda:bn(x,r.layer_0.gamma))
tm('rms fast',lambda:mx.fast.rms_norm(x,r.layer_0.gamma,0.))
print(float(mx.abs(mx.fast.rms_norm(x,r.layer_0.gamma,0.)-r.layer_0(x)).max()))
