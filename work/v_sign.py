# the printed face of a bank-sale yard sign, weathered. invented wording, 555 number, no firm
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1640,1240; HN='/System/Library/Fonts/HelveticaNeue.ttc'; F=lambda s,i=9:ImageFont.truetype(HN,s,index=i)
def face(k,seed):
    r=np.random.default_rng(seed); im=Image.new('RGB',(W,H),(226,222,210)); d=ImageDraw.Draw(im); red=(168,26,24); blk=(26,30,44); c=lambda y,t,f,col:d.text((W/2,y),t,font=f,fill=col,anchor='mm')
    d.rectangle((0,0,W,520),fill=red); c(262,'FOR SALE',F(330,9),(240,236,226)); c(690,('BANK OWNED','FORECLOSURE')[k],F(200 if k==0 else 190,1),blk); d.rectangle((150,830,W-150,840),fill=red); c(960,'925-555-0142',F(190,1),blk); c(1130,'SHOWN BY APPOINTMENT ONLY',F(66,1),(90,92,100)); d.rectangle((14,14,W-14,H-14),outline=(200,194,180),width=5)
    a=np.asarray(im).astype(np.float32)/255; n=lambda s,sd:np.asarray(Image.fromarray((np.random.default_rng(sd).random((max(2,H//s),max(2,W//s)))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
    st=np.asarray(Image.fromarray((r.random((3,W//9))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255; g=np.linspace(0,1,H)[:,None]; X=np.linspace(0,1,W)[None]; ss=lambda v,p,q:np.clip((v-p)/(q-p),0,1)**2*(3-2*np.clip((v-p)/(q-p),0,1))
    fb=lambda s0,sd:sum(n(max(2,int(s0/2**o)),sd+o)*.5**o for o in range(6))/1.97 # cloudy noise, big to small
    bl=ss(fb(700,seed+40),.35,.65)*.55+.25; gr=a.mean(-1,keepdims=True); a=a*(1-.42*bl[...,None])+(gr*.55+.30)*.42*bl[...,None] # years of sun: colours gone pale, unevenly
    ink=np.asarray(im).astype(np.float32).mean(-1)<150; big=fb(420,seed+60); fine=fb(26,seed+80); edge=np.minimum(np.minimum(X,1-X)*W,np.minimum(g,1-g)*H); mix=fine*.62+big*.42+.10*np.exp(-edge/40); Q=lambda p:np.quantile(mix[::4,::4],p); chip=ss(mix,Q(.955),Q(.962))*ink # the paint has let go in patches, down to the grey undercoat
    a=a*(1-chip[...,None])+chip[...,None]*np.array([.66,.63,.57])*(.86+.2*n(9,seed+9)[...,None]); hal=ss(mix,Q(.93),Q(.955))*ink*(1-chip); a=a*(1+.16*hal[...,None])
    rust=np.zeros((H,W),np.float32)
    for hx in(.134,.866): # rust has run down from the two chain holes
        d=np.hypot((X-hx)*W,(g-.035)*H); rust+=np.exp(-(d/26)**2)*1.2+.95*np.exp(-(((X-hx)*W+22*np.sin(g*9+hx*9))/(14+34*g))**2)*np.exp(-g*3.1)*ss(st+.25,.35,.75)*(g>.03)
    rust+=1.1*np.exp(-edge/13)*ss(fb(120,seed+90),.45,.62)+ss(mix,Q(.993),Q(.995))*1.; rust=np.clip(rust,0,1)[...,None]; a=a*(1-rust*.9)+rust*.9*np.array([.27,.125,.055])*(.6+.8*n(7,seed+12)[...,None])
    dirt=ss(st,.52,.98)*(.10+.40*g)*ss(fb(260,seed+30),.44,.70)+ss(fb(300,seed+1),.46,.74)*.58+ss(g+.10*fb(200,seed+3),.80,1.12)*.75; a=a*(1-np.clip(dirt,0,.9)[...,None]*np.array([.50,.57,.66])); sp=ss(fb(9,seed+4),.72,.78)*ss(g,.45,1.); a*=1-.55*sp[...,None]
    hole=np.ones((H,W),np.float32)
    for hx in(.134,.866): hole*=ss(np.hypot((X-hx)*W,(g-.035)*H),7,10)
    a*=hole[...,None]
    for _ in range(16): # scuffs where it has rubbed and been knocked
        x,y=r.uniform(0,W),r.uniform(0,H); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).line([(x,y),(x+r.normal(0,90),y+r.normal(0,60))],fill=int(r.uniform(60,150)),width=int(r.uniform(1,4))); a=a*(1-(np.asarray(m)/255.)[...,None]*.6)+.6*(np.asarray(m)/255.)[...,None]*.75
    Image.fromarray((np.clip(a*1.3,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)).save(f'cache/sign{k}.png')
face(0,3); face(1,8)
