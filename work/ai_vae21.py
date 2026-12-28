# Wan 2.1 video encoder/decoder (Apache 2.0 weights), written to stream a few frames at a time so it fits beside everything else on this Mac.
# encode(frames T H W 3 in -1..1) -> latent 16 F H/8 W/8 (normalised). decode does the reverse.
import mlx.core as mx, numpy as np, os
R=os.path.dirname(os.path.abspath(__file__)); W={}; C={}; DT=mx.float16
ME=mx.array([-.7571,-.7089,-.9113,.1075,-.1745,.9653,-.1517,1.5508,.4134,-.0715,.5517,-.3632,-.1922,-.9497,.2503,-.2921]); SD=mx.array([2.8184,1.4541,2.3275,2.6558,1.2196,1.7708,2.6052,2.0743,3.2687,2.1526,2.8652,1.5579,1.6382,1.1253,2.8251,1.9160])
def load(pre):
    W.clear(); C.clear()
    for k,v in mx.load(f'{R}/dl/ai/kijai/vae21.safetensors').items():
        if k.startswith(pre):
            v=v.astype(DT)
            if k.endswith('gamma'): v=v.reshape(-1)
            elif v.ndim==5: v=mx.contiguous(v.transpose(0,3,4,2,1).reshape(v.shape[0],v.shape[3],v.shape[4],-1))
            elif v.ndim==4: v=mx.contiguous(v.transpose(0,2,3,1))
            W[k]=v
    mx.eval(list(W.values()))
def c2(k,x,s=1,p=1):
    o=[]
    for i in range(x.shape[0]): y=mx.conv_general(x[i:i+1],W[k+'.weight'],stride=s,padding=p)+W[k+'.bias']; mx.eval(y); o.append(y)
    return mx.concatenate(o)
def c3(k,x,kd=3,sp=1,st=1,keep=2):
    "x: T H W C. every filter looks back only; the last frames are kept for the next piece"
    if kd==1: return mx.conv_general(x,W[k+'.weight'])+W[k+'.bias']
    pr=C.get(k); 
    if pr is None: pr=mx.zeros((keep,)+x.shape[1:],x.dtype)
    x=mx.concatenate([pr,x]); C[k]=mx.contiguous(x[-keep:]); mx.eval(C[k],x); o=[]
    for i in range((x.shape[0]-3)//st+1): y=mx.conv_general(mx.concatenate([x[i*st+d:i*st+d+1] for d in range(3)],-1),W[k+'.weight'],padding=sp)+W[k+'.bias']; mx.eval(y); o.append(y)
    return mx.concatenate(o)
def nm(k,x): return mx.fast.rms_norm(x,W[k+'.gamma'],1e-12)
def si(x): return x*mx.sigmoid(x)
def rb(k,x):
    h=c3(k+'.shortcut',x,1) if k+'.shortcut.weight' in W else x
    y=c3(k+'.residual.2',si(nm(k+'.residual.0',x))); y=c3(k+'.residual.6',si(nm(k+'.residual.3',y)))+h; mx.eval(y); return y
def at(k,x):
    T,H,Q,c=x.shape; q=(mx.conv_general(nm(k+'.norm',x),W[k+'.to_qkv.weight'])+W[k+'.to_qkv.bias']).reshape(T,H*Q,3,c); q,kk,v=[q[:,None,:,i] for i in range(3)]
    y=mx.fast.scaled_dot_product_attention(q,kk,v,scale=c**-.5).reshape(T,H,Q,c); return x+mx.conv_general(y,W[k+'.proj.weight'])+W[k+'.proj.bias']
def mid(k,x): return rb(k+'.middle.2',at(k+'.middle.1',rb(k+'.middle.0',x)))
def enc_piece(x,first):
    x=c3('encoder.conv1',x)
    for i in range(11):
        k=f'encoder.downsamples.{i}'
        if i in (2,5,8):
            x=c2(k+'.resample.1',mx.pad(x,[(0,0),(0,1),(0,1),(0,0)]),2,0)
            if i>2:
                if first: C[k+'.time_conv']=mx.contiguous(x[-1:]); mx.eval(C[k+'.time_conv'])
                else: x=c3(k+'.time_conv',x,3,0,2,1)
        else: x=rb(k,x)
    x=c3('encoder.head.2',si(nm('encoder.head.0',mid('encoder',x)))); return c3('conv1',x,1)[...,:16]
def encode(f):
    load(('encoder.','conv1.')); o=[]
    for i in range(0,(len(f)-1)//4+1): a=0 if i==0 else 1+4*(i-1); x=enc_piece(mx.array(f[a:a+(1 if i==0 else 4)]).astype(DT),i==0); mx.eval(x); o.append(x.astype(mx.float32))
    z=(mx.concatenate(o)-ME)/SD; z=z.transpose(3,0,1,2); mx.eval(z); W.clear(); C.clear(); mx.clear_cache(); return z
def dec_piece(x,first):
    x=mid('decoder',c3('decoder.conv1',c3('conv2',x,1)))
    for i in range(15):
        k=f'decoder.upsamples.{i}'
        if i in (3,7,11):
            if i<11 and not first: T,H,Q,c=x.shape; y=c3(k+'.time_conv',x,3,0).reshape(T,H,Q,2,c); x=y.transpose(0,3,1,2,4).reshape(T*2,H,Q,c)
            x=c2(k+'.resample.1',mx.repeat(mx.repeat(x,2,1),2,2))
        else: x=rb(k,x)
    return c3('decoder.head.2',si(nm('decoder.head.0',x)))
def decode(z,upto=None):
    load(('decoder.','conv2.')); z=(z.transpose(1,2,3,0)*SD+ME).astype(DT); o=[]
    for i in range(z.shape[0] if upto is None else upto): x=dec_piece(z[i:i+1],i==0); mx.eval(x); o.append(np.array(mx.clip(x,-1,1).astype(mx.float32)))
    W.clear(); C.clear(); mx.clear_cache(); return np.concatenate(o)
if __name__=='__main__':
    import glob,cv2,time,sys; mx.set_cache_limit(int(.7e9))
    f=np.stack([cv2.resize(cv2.imread(q)[...,::-1],(1280,544),interpolation=3) for q in sorted(glob.glob(f'{R}/ai/src/k4/f_*.png'))[:9]]).astype(np.float32)/127.5-1
    t=time.time(); z=encode(f); t1=time.time(); y=decode(z); t2=time.time(); print(z.shape,'std',float(z.std()),'enc',round(t1-t,1),'dec',round(t2-t1,1),'err',float(np.abs(y-f).mean())/2,'per frame',[round(float(np.abs(a-b).mean())/2,4) for a,b in zip(y,f)],'peak',mx.get_peak_memory()/1e9)
