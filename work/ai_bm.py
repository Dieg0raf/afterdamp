import mlx.core as mx,time
mx.set_cache_limit(int(.7e9))
def t(f,n=3):
    f(); mx.reset_peak_memory(); a=time.time(); [f() for _ in range(n)]; return f'{(time.time()-a)/n*1000:7.0f} ms peak {mx.get_peak_memory()/1e9:.1f}'
for H,W,C,O in((272,640,768,256),(136,320,1536,512),(34,80,3072,1024)):
    x=mx.random.normal((1,H,W,C)).astype(mx.float16); w=mx.random.normal((O,3,3,C)).astype(mx.float16)*.01; mx.eval(x,w); print(H,W,C,O)
    print(' conv     ',t(lambda:mx.eval(mx.conv_general(x,w,padding=(1,1)))))
    def strips(k=4):
        q=mx.pad(x,[(0,0),(1,1),(1,1),(0,0)]); h=H//k; o=[]
        for i in range(k): y=mx.conv_general(q[:,i*h:(i+1)*h+2 if i<k-1 else H+2],w); mx.eval(y); o.append(y)
        mx.eval(mx.concatenate(o,1))
    print(' strips   ',t(strips))
    w2=w.reshape(O,-1).T; mx.eval(w2)
    def mm(k=4):
        q=mx.pad(x,[(0,0),(1,1),(1,1),(0,0)])[0]; h=H//k; o=[]
        for i in range(k):
            a=i*h; b=(i+1)*h if i<k-1 else H; u=mx.concatenate([q[a+dy:b+dy,dx:W+dx] for dy in range(3) for dx in range(3)],-1); y=u.reshape(-1,9*C)@w2; mx.eval(y); o.append(y.reshape(b-a,W,O))
        mx.eval(mx.concatenate(o,0))
    print(' matmul   ',t(mm))
    xs=[x[...,i*C//3:(i+1)*C//3] for i in range(3)]; ws=[w[...,i*C//3:(i+1)*C//3] for i in range(3)]; mx.eval(xs,ws)
    def sp():
        y=0
        for a,b in zip(xs,ws): y=y+mx.conv_general(a,b,padding=(1,1)); mx.eval(y)
    print(' 3 convs  ',t(sp))
    x3=mx.stack([a for a in xs],1)[0][None]; w3=mx.stack(ws,1); x3=x3.reshape(1,3,H,W,C//3); mx.eval(x3,w3)
    print(' conv3d   ',t(lambda:mx.eval(mx.conv_general(x3,w3,padding=(0,1,1)))))
