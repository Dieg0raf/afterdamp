# redraw a rendered clip photo-real with an open video model on this Mac (Wan 2.2 TI2V 5B Turbo, Apache 2.0, through mlx-video, MIT)
# ai_v2v.py text                                  encode every prompt in ai_prompts.py once
# ai_v2v.py run clip look strength [k=v ...]      clip = folder of frames in ai/src
import sys,os,glob,json,time,math
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,f'{R}/dl/ai/mlxvideo/mlx-video-main'); sys.path.insert(0,R)
import types
# the package's own start-up file pulls in audio and vision libraries this job does not need
for n in ('mlx_video','mlx_video.models','mlx_video.models.wan_2','mlx_video.models.ltx_2'):
    m=types.ModuleType(n); m.__path__=[f'{R}/dl/ai/mlxvideo/mlx-video-main/'+n.replace('.','/')]; sys.modules[n]=m
import numpy as np, cv2, mlx.core as mx, mlx.nn as nn
from mlx.utils import tree_flatten
from mlx_video.models.wan_2.config import WanModelConfig
K=f'{R}/dl/ai/kijai'; CFG=WanModelConfig.wan22_ti2v_5b()
def text():
    from mlx_video.models.wan_2.text_encoder import T5Encoder
    from mlx_video.models.wan_2.utils import encode_text
    from mlx_video.models.wan_2.convert import sanitize_wan_t5_weights
    from transformers import PreTrainedTokenizerFast
    import ai_prompts as A, hashlib
    todo={k:v for k,v in A.P.items() if not os.path.exists(f'{R}/ai/emb/{k}.npz') or str(np.load(f'{R}/ai/emb/{k}.npz')['p'])!=v}
    if not todo: print('prompts up to date'); return
    tok=PreTrainedTokenizerFast(tokenizer_file=f'{K}/tokenizer.json',pad_token='<pad>',eos_token='</s>',unk_token='<unk>',padding_side='right')
    c=CFG; enc=T5Encoder(vocab_size=c.t5_vocab_size,dim=c.t5_dim,dim_attn=c.t5_dim_attn,dim_ffn=c.t5_dim_ffn,num_heads=c.t5_num_heads,num_layers=c.t5_num_layers,num_buckets=c.t5_num_buckets,shared_pos=False)
    w=sanitize_wan_t5_weights(mx.load(f'{K}/umt5.safetensors')); w={k:v for k,v in w.items() if 'scaled' not in k}; enc.load_weights(list(w.items())); mx.eval(enc.parameters())
    for k,v in todo.items(): e=encode_text(enc,tok,v); mx.eval(e); np.savez(f'{R}/ai/emb/{k}.npz',e=np.array(e.astype(mx.float32)),p=v); print('text',k,e.shape,float(mx.abs(e).mean()))
mx.set_cache_limit(int(.7e9)); STREAM={}; ON=[False]; WT={}
def _patch():
    "run the video encoder and decoder a few frames at a time with the same maths: each 3D filter keeps the two frames before"
    import mlx_video.models.wan_2.vae22 as Q
    def conv(self,x,cache_x=None):
        B,T,H,W,C=x.shape; kd,kh,kw=self.kernel_size
        if kd==kh==kw==1: y=mx.conv_general(x.reshape(B*T,H,W,C),self.weight[:,0])+self.bias; return y.reshape(B,T,H,W,-1)
        n=self._causal_pad_t
        if ON[0] and n>0: pr=STREAM.get(id(self)); x=mx.concatenate([pr if pr is not None else mx.zeros((B,n,H,W,C),x.dtype),x],1); STREAM[id(self)]=mx.contiguous(x[:,-n:]); mx.eval(STREAM[id(self)]); n=0
        elif cache_x is not None and n>0: x=mx.concatenate([cache_x,x],1); n-=cache_x.shape[1]
        if n>0: x=mx.concatenate([mx.zeros((B,n,H,W,C),x.dtype),x],1)
        s=self.stride[0]; To=(x.shape[1]-kd)//s+1; w=WT.get(id(self))
        if w is None: w=WT[id(self)]=mx.contiguous(self.weight.transpose(0,2,3,1,4).reshape(self.weight.shape[0],kh,kw,-1))
        mx.eval(x,w); o=[]
        for i in range(To): y=mx.conv_general(mx.concatenate([x[:,i*s+d] for d in range(kd)],-1),w,stride=self.stride[1:],padding=(self._pad_h,self._pad_w))+self.bias; mx.eval(y); o.append(y)
        y=mx.stack(o,1); mx.eval(y); return y
    def c2(self,x):
        o=[]
        for i in range(x.shape[0]): y=mx.conv_general(x[i:i+1],self.resample_weight,padding=(1,1))+self.resample_bias; mx.eval(y); o.append(y)
        return mx.concatenate(o,0)
    Q.Resample._conv2d=c2
    Q.RMS_norm.__call__=lambda self,x: mx.fast.rms_norm(x,self.gamma,1e-12)
    Q.CausalConv3d.__call__=conv; old=Q.Resample.__call__
    def res(self,x,first_chunk=False,feat_cache=None,feat_idx=None):
        if ON[0] and self.mode=='upsample3d' and first_chunk: m=self.mode; self.mode='upsample2d'; y=old(self,x); self.mode=m; return y
        return old(self,x,False,feat_cache,feat_idx)
    Q.Resample.__call__=res
def sdecode(d,z):
    "z: 1 T H W 48. yields the finished frames latent by latent"
    from mlx_video.models.wan_2.vae22 import _unpatchify
    STREAM.clear(); ON[0]=True; o=[]
    for i in range(z.shape[1]): x=_unpatchify(d.decoder(d.conv2(z[:,i:i+1]),first_chunk=i==0),2); mx.eval(x); o.append(np.array(mx.clip(x[0],-1,1).astype(mx.float32)))
    ON[0]=False; STREAM.clear(); WT.clear(); mx.clear_cache(); return np.concatenate(o)
DT=mx.float16
def vae(kind):
    WT.clear(); STREAM.clear()
    if not ON[1:]: ON.append(1); _patch()
    from mlx_video.models.wan_2.vae22 import Wan22VAEEncoder,Wan22VAEDecoder,sanitize_wan22_vae_weights
    m=(Wan22VAEEncoder if kind=='enc' else Wan22VAEDecoder)(z_dim=48); w=sanitize_wan22_vae_weights({k:v.astype(DT) for k,v in mx.load(f'{K}/vae22.safetensors').items()},include_encoder=True)
    pre=('encoder.','conv1.') if kind=='enc' else ('decoder.','conv2.'); w={k:v for k,v in w.items() if k.startswith(pre)}; have={k for k,_ in tree_flatten(m.parameters())}
    miss=have-set(w); assert not miss,('missing',sorted(miss)[:5]); m.load_weights([(k,v) for k,v in w.items() if k in have]); mx.eval(m.parameters()); return m
QP=('q','k','v','o','fc1','fc2')
def pred(b): return lambda path,m: isinstance(m,nn.Linear) and path.startswith('blocks.') and path.split('.')[-1] in QP
def cfg(name): return WanModelConfig.wan22_t2v_14b() if '14' in name else CFG
def prep(name,bits=8,lora=None,st=1.):
    "pack a downloaded model for this Mac: weights in 8 or 4 bits, saved once"
    from mlx_video.models.wan_2.convert import sanitize_wan_transformer_weights
    w=mx.load(f'{K}/{name}.safetensors'); w={k.replace('model.diffusion_model.',''):v for k,v in w.items()}; o={}
    if lora:
        L=mx.load(f'{K}/{lora}.safetensors'); g={}; n=0
        for k,v in L.items(): q=k.replace('diffusion_model.','').replace('.default',''); q,t=(q.split('.lora_')+[''])[:2] if '.lora_' in q else (q.rsplit('.',1)[0],q.rsplit('.',1)[1]); g.setdefault(q,{})[t.split('.')[0] if t else t]=v
        print('lora layers',len(g),list(g)[:2],{k:tuple(v.shape) for k,v in list(g.values())[0].items()})
    for k,v in w.items():
        if lora and k.endswith('.weight') and k[:-7] in g:
            q=g[k[:-7]]; dn=q.get('down',q.get('A')); up=q.get('up',q.get('B')); al=float(q['alpha'].item())/dn.shape[0] if 'alpha' in q else 1.; v=v.astype(mx.float32)+st*al*(up.astype(mx.float32)@dn.astype(mx.float32)); n+=1
        for a,b in sanitize_wan_transformer_weights({k:v}).items():
            if bits and a.startswith('blocks.') and a.endswith('.weight') and a.split('.')[-2] in QP: qw,sc,bi=mx.quantize(b.astype(mx.float32),64,bits); mx.eval(qw,sc,bi); o[a]=qw; o[a[:-6]+'scales']=sc.astype(mx.bfloat16); o[a[:-6]+'biases']=bi.astype(mx.bfloat16)
            else: b=b.astype(mx.float32 if 'modulation' in a else mx.bfloat16); mx.eval(b); o[a]=b
    if lora: print('merged',n)
    mx.save_safetensors(f'{K}/{name}_q{bits}.safetensors',o); print('packed',name,bits,round(os.path.getsize(f'{K}/{name}_q{bits}.safetensors')/1e9,1),'GB')
def dit(name,bits=8):
    from mlx_video.models.wan_2.wan_2 import WanModel
    m=WanModel(cfg(name)); 
    if bits: nn.quantize(m,64,bits,class_predicate=pred(bits))
    w=mx.load(f'{K}/{name}_q{bits}.safetensors'); have={k for k,_ in tree_flatten(m.parameters())}; miss=have-set(w)-{'freqs'}; assert not miss and not set(w)-have,(sorted(miss)[:4],sorted(set(w)-have)[:4]); m.load_weights(list(w.items()),strict=False); mx.eval(m.parameters()); return m
def frames(clip,W,H,a=None,b=None):
    p=sorted(glob.glob(f'{R}/ai/src/{clip}/f_*.png'))[a:b]; o=[]
    for q in p:
        x=cv2.imread(q,-1)[...,:3].astype(np.float32); x/=65535 if x.max()>256 else 255; h=round(x.shape[0]*W/x.shape[1]); x=cv2.resize(x,(W,h),interpolation=cv2.INTER_AREA if W<x.shape[1] else cv2.INTER_LANCZOS4); t=(H-h)//2; x=cv2.copyMakeBorder(x,t,H-h-t,0,0,cv2.BORDER_REFLECT_101); o.append(x)
    return p,np.stack(o),t,h
def big(k): return '14' in k.get('model','turbo')
def size(k):
    W=int(k.get('w',1280)); g=16 if big(k) else 32; return W,int(k.get('h',math.ceil(W*604/1440/g)*g))
def lat(x,k):
    "frames T H W 3 BGR 0..1 -> C F H W"
    v=x[...,::-1].copy()*2-1
    if big(k): import ai_vae21 as V; return V.encode(v)
    e=vae('enc'); z=e.encode(mx.array(v[None]).astype(DT)).astype(mx.float32); mx.eval(z); del e; mx.clear_cache(); return z[0].transpose(3,0,1,2)
def pic(y,k,upto=None):
    if big(k): import ai_vae21 as V; return V.decode(y,upto)
    from mlx_video.models.wan_2.vae22 import denormalize_latents
    return sdecode(vae('dec'),denormalize_latents((y if upto is None else y[:,:upto]).transpose(1,2,3,0)[None]).astype(DT))
def run(clip,look,s,**k):
    from ad_grade import finish
    W,H=size(k); steps=int(k.get('steps',3)); seed=int(k.get('seed',7)); tag=k.get('tag',''); out=f'{R}/ai/out/{clip}{tag}'; os.makedirs(out,exist_ok=True); t0=time.time()
    a=int(k.get('a',0)); n=int(k.get('n',49)); p,x,top,h=frames(clip,W,H,a,a+n); n=(len(x)-1)//4*4+1; p,x=p[:n],x[:n]; g=float(k.get('gain',1)); x=np.clip(x*g,0,1); print(clip,x.shape,'mean',x.mean())
    z=lat(x,k); print('encoded',z.shape,'std',float(z.std()),round(time.time()-t0,1),'s')
    m=dit(k.get("model","turbo"),int(k.get("bits",8))); em=np.load(f'{R}/ai/emb/{k.get("p",clip)}.npz')['e']; ctx=m.embed_text([mx.array(em)]); kv=m.prepare_cross_kv(ctx); C,F,HH,WW=z.shape; gs=[(F,HH//2,WW//2)]; rp=m.prepare_rope(gs); L=F*HH*WW//4; mx.eval(ctx,kv,rp)
    y=denoise(m,z,s,steps,ctx,kv,rp,k)
    del m,kv,ctx; mx.clear_cache(); t1=time.time(); o=pic(y,k); print('decoded',o.shape,round(time.time()-t1,1),'s, peak memory',round(mx.get_peak_memory()/1e9,1),'GB')
    for q,f in zip(p,o): cv2.imwrite(f'{out}/{os.path.basename(q)}',(np.clip(f[top:top+h,:,::-1]/2+.5,0,1)*65535+.5).astype(np.uint16))
    print('DONE',clip,round(time.time()-t0,1),'s for',len(o),'frames')
def sweep(clip,out,look,S,frame=8,**k):
    "one source, several strengths, one picture: sweep clip out.jpg look .6,.75 [k=v]"
    from ad_grade import finish,grain
    W,H=size(k); n=int(k.get('n',17)); p,x,top,h=frames(clip,W,H,int(k.get('a',0)),int(k.get('a',0))+n); z=lat(x,k)
    m=dit(k.get('model','turbo'),int(k.get('bits',8))); ctx=m.embed_text([mx.array(np.load(f'{R}/ai/emb/{k.get("p",clip)}.npz')['e'])]); kv=m.prepare_cross_kv(ctx); C,F,HH,WW=z.shape; rp=m.prepare_rope([(F,HH//2,WW//2)]); mx.eval(ctx,kv,rp); Y=[]
    for s in S:
        q=s.split('/'); y=denoise(m,z,float(q[0]),int(q[1]) if len(q)>1 else int(k.get('steps',3)),ctx,kv,rp,k); Y.append(y)
    del m,kv,ctx,rp; mx.clear_cache(); o=[x[frame]]
    for y in Y: f=pic(y,k,(frame+3)//4+1); o.append(np.clip(f[frame][...,::-1]/2+.5,0,1))
    c=int(k.get('cols',1)); g=[cv2.resize((np.clip(grain(finish((np.clip(q[top:top+h],0,1)*65535).astype(np.uint16),look)),0,1)*255).astype(np.uint8),(1920//c if c>1 else 1440,804//c if c>1 else 603),interpolation=3) for q in o]
    [cv2.putText(q,t,(10,24),0,.7,(0,230,255),2) for q,t in zip(g,['source']+list(S))]
    while len(g)%c: g.append(g[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(g[i:i+c]) for i in range(0,len(g),c)]),[1,92])
def denoise(m,z,s,steps,ctx,kv,rp,k):
    C,F,HH,WW=z.shape; L=F*HH*WW//4; sh=float(k.get('shift',5)); s0=s/(sh-(sh-1)*s); u=np.linspace(1,0,steps+1)[:-1]; sig=[float(sh*q*s0/(1+(sh-1)*q*s0)) for q in u]+[0.]; mx.random.seed(int(k.get('seed',7))); no=mx.random.normal(z.shape); y=(1-sig[0])*z+sig[0]*no; print('sigmas',[round(q,3) for q in sig],'tokens',L); t=time.time()
    for i in range(steps):
        vel=m([y],mx.array([sig[i]*1000.]),ctx,L,cross_kv_caches=kv,rope_cos_sin=rp)[0]; x0=y-sig[i]*vel
        if k.get('ren') and i<steps-1: y=(1-sig[i+1])*x0+sig[i+1]*mx.random.normal(z.shape)
        else: y=y+(sig[i+1]-sig[i])*vel
        mx.eval(y)
    print('denoised',round(time.time()-t,1),'s'); return y
if __name__=='__main__':
    if sys.argv[1]=='sweep': sweep(sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5].split(','),**dict(q.split('=',1) for q in sys.argv[6:])); sys.exit()
    if sys.argv[1]=='text': text()
    elif sys.argv[1]=='prep': prep(sys.argv[2],int(sys.argv[3]),*(sys.argv[4:5]))
    else: run(sys.argv[2],sys.argv[3],float(sys.argv[4]),**dict(q.split('=',1) for q in sys.argv[5:]))
