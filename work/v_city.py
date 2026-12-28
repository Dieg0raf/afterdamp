# the city behind the fence in shot a1. every light is a real one: street lamps on OpenStreetMap roads, windows, cars on the real streets,
# ground heights from USGS, seen from a real hilltop south of town. drawn as lens discs through the camera saved by v_hill.py
#   v_city.py out_dir fg_dir first last [step]     v_city.py test frame out.png [fg.png]
import numpy as np,cv2,json,sys,os,math
from concurrent.futures import ProcessPoolExecutor
CAM=json.load(open('cache/a1_cam.json'))
W,H=1920,804; KX=87715.376; RE=6371000*1.15
d=np.load('geo/dem.npz'); HG=d['H'].copy(); HG[HG<0]=0; x0_,y0_,st_=float(d['x0']),float(d['y0']),float(d['step'])
def hgt(X,Y): i=np.clip((Y-y0_)/st_,0,HG.shape[0]-1.01); j=np.clip((X-x0_)/st_,0,HG.shape[1]-1.01); a,b=i.astype(int),j.astype(int); u,v=i-a,j-b; return HG[a,b]*(1-u)*(1-v)+HG[a+1,b]*u*(1-v)+HG[a,b+1]*(1-u)*v+HG[a+1,b+1]*u*v
dz=lambda X,Y:hgt(X+.009*KX,Y-.013*110990)
HX,HY=-2520.,-4080.; HZ=float(dz(np.array([HX]),np.array([HY]))[0]); BR=math.radians(27.)
def local(P,h): # town metres -> metres from the camera hill, +Y along the view, with the curve of the earth
    P=np.asarray(P,float); x,y=P[:,0]-HX,P[:,1]-HY; D=np.hypot(x,y); return np.c_[x*math.cos(BR)-y*math.sin(BR),x*math.sin(BR)+y*math.cos(BR),np.maximum(0,dz(P[:,0],P[:,1]))+h-HZ-1.16-D**2/(2*RE)],D
g=np.random.default_rng(6); N=np.load('geo/night.npz',allow_pickle=True)
def seen(P,h=8.): # is the ground in the way?
    e=HZ+1.2; t=np.linspace(.02,.985,70)[None]; z=np.maximum(0,dz(P[:,0],P[:,1]))+h; D=np.hypot(P[:,0]-HX,P[:,1]-HY); l=e+(z-e)[:,None]*t; gz=dz(HX+(P[:,0]-HX)[:,None]*t,HY+(P[:,1]-HY)[:,None]*t); return (gz<l+D[:,None]**2*0).all(1)
def build():
    Ps,Cs,Is,Ks=[],[],[],[]
    def add(P,h,C,I,k): v=seen(P,h); L,D=local(P[v],h); Ps.append(L); Cs.append(C[v]); Is.append(I[v]/D**2*1e6*np.clip(D/2700.,.12,1.)**1.6); Ks.append(np.full(v.sum(),k))
    # street lamps: most are hooded and point down, so from a hill you see some straight on and most only faintly. each has its own age and colour
    L=N['L']; n=len(L); warm=g.random(n)<.34; C=np.where(warm[:,None],np.array([1.,.50,.15])*g.normal(1,.06,(n,3)),np.array([.94,.90,.80])*g.normal(1,.07,(n,3))); keep=g.random(n)>.22; add(L[keep]+g.normal(0,2.,(keep.sum(),2)),8.6,np.clip(C[keep],.02,1.2),(N['I']*g.lognormal(-1.45,1.45,n))[keep],0)
    w=N['WL']; n=len(w); add(w,3.2,np.where(g.random(n)[:,None]<.7,[[1.,.66,.33]],[[.85,.90,1.]])*g.normal(1,.05,(n,3)),N['WI']*g.lognormal(-1.6,1.2,n)*.55,1)
    # bright places: shop car parks, ball fields, the hospital. clusters of tall white lamps where the roads are widest
    q=N['L'][np.argsort(-N['I'])[:900]]; ce=q[g.choice(len(q),26,replace=False)]
    for c_ in ce: m=g.integers(5,18); P=c_+g.normal(0,1,(m,2))*g.uniform(25,75); add(P,11.,np.tile([[.95,.97,1.]],(m,1))*g.normal(1,.04,(m,3)),g.lognormal(1.35,.45,m),0)
    # red lamps on the wind turbines across the river, in the Montezuma Hills. they blink together
    T=[]; 
    for r_ in range(9):
        x=g.uniform(-6500,-4500); y0=9800+r_*1050
        while x<7800: T.append((x,y0+g.normal(0,120)+.12*x)); x+=g.uniform(330,900)
    T=np.array(T); add(T,85.,np.tile([[1.,.05,.02]],(len(T),1)),np.full(len(T),3.1)*g.uniform(.6,1.3,len(T)),2)
    m=170; P=np.c_[g.normal(10200,900,m),g.normal(17300,520,m)]; add(P,8.,np.where(g.random(m)[:,None]<.6,[[1.,.55,.2]],[[.9,.93,1.]]),g.lognormal(.3,.8,m),0) # Rio Vista
    m=70; P=np.c_[g.uniform(-7000,15000,m),g.uniform(2600,15000,m)]; add(P,7.,np.where(g.random(m)[:,None]<.7,[[1.,.60,.26]],[[.9,.93,1.]]),g.lognormal(-.6,1.,m),0) # farms on the islands
    # cars on the real streets
    cars=[]
    for k,p in N['cars']:
        p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; T_=s[-1]; v={'motorway':28.,'trunk':25.}.get(k,15.); gap={'motorway':80.,'trunk':95.}.get(k,190.)
        if T_<60: continue
        for sd in(1,-1):
            for q_ in np.arange(g.uniform(0,gap),T_,gap):
                if g.random()<.45: continue
                cars.append((p,s,q_+g.normal(0,gap*.35),sd*v*g.uniform(.84,1.14),4.5 if k not in('motorway','trunk') else 8.,g.lognormal(0,.5)))
    return np.vstack(Ps),np.vstack(Cs),np.concatenate(Is),np.concatenate(Ks),cars
PP,CC,II,KK,CARS=build(); PH=g.uniform(0,6.28,(len(PP),3)); FQ=g.uniform(3.,11.,(len(PP),3))
def carpos(t):
    P,C,I=[],[],[]
    for p,s,q0,v,off,b in CARS:
        u=q0+v*t
        if not 0<u<s[-1]: continue
        a=np.array([np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])]); e=np.array([np.interp(min(u+3,s[-1]),s,p[:,0]),np.interp(min(u+3,s[-1]),s,p[:,1])])-a; e=e/max(1e-6,np.hypot(*e))*np.sign(v); to=np.array([HX,HY])-a; to/=np.hypot(*to); c=float(e@to); P.append(a+np.array([e[1],-e[0]])*off)
        if c>0: C.append((1.,.93,.80)); I.append(b*(.5+5.*max(0,c)**6))
        else: C.append((1.,.05,.02)); I.append(b*.55*(-c)**.5)
    P=np.array(P); return P,np.array(C),np.array(I)
CV=carpos(0.); 
def sprite(r,cx,cy,sub=4):
    "one out-of-focus point as this lens draws it: eight soft blades, a slightly brighter rim, clipped to a lemon shape near the frame edge"
    R=int(math.ceil(r))+3; n=(2*R+1)*sub; y,x=(np.mgrid[:n,:n]+.5)/sub-R-.5; a=np.arctan2(y,x)+.2; k=math.pi/8; rr=np.hypot(x,y)*(1+.055*(np.cos((a%(2*k))-k)/math.cos(k)-1)*8*.5); e=.6 if r>2 else .8
    m=np.clip((r-rr)/e+.5,0,1); d=math.hypot(cx,cy); 
    if d>.25 and r>3: ox,oy=cx/d*r*.62*(d-.25),cy/d*r*.62*(d-.25); m=m*np.clip((r*1.02-np.hypot(x-ox,y-oy))/e+.5,0,1) if False else m*np.clip((r*1.04-np.hypot(x+ox,y+oy))/e+.5,0,1)
    if r>4: m=m*(.86+.34*np.clip(rr/r,0,1)**5)
    return m,R,sub
def splat(P3,C,I,J,rc,t):
    M=np.array(J['m']); Rm=M[:3,:3]; o=M[:3,3]; q=(P3-(o-np.array([0,CAM['cy'],CAM['cz']])))@Rm; z=-q[:,2]; ok=z>50; F_=LN/36*W; u=W/2+F_*q[:,0]/np.maximum(z,1); v=H/2-F_*q[:,1]/np.maximum(z,1); s=J['s']*1000; coc=LN*LN/(CAM['fstop']*(s-LN))*np.abs(1-s/(np.maximum(z,1)*1000))/36*W; r=np.maximum(coc/2,rc); return u,v,r,ok&(u>-40)&(u<W+40)&(v>-40)&(v<H+40)
def frame(f,cam):
    J=cam['frames'][min(f,len(cam['frames'])-1)]; t=(f-1)/24.; im=np.zeros((H+120,W+120,3),np.float32); tw=1+.10*np.sin(FQ[:,0]*t*2+PH[:,0])+.08*np.sin(FQ[:,1]*t*2.7+PH[:,1]); on=1. if (t%2.0)<1.0 else 0.; edge=min(1,abs(((t%2.0)-1.0))/.12) if True else 1; lv=np.where(KK==2,on if edge>=1 else (on*.5+.25),1.); I=II*tw*lv; P=PP; C=CC
    cp,cc,ci=carpos(t); vis=CARV[:len(cp)] if False else seen(cp,1.); L,D=local(cp[vis],1.); P=np.vstack([P,L]); C=np.vstack([C,cc[vis]]); I=np.concatenate([I,ci[vis]*(1+.0*t)/D**2*1e6])
    dist=np.hypot(P[:,0],P[:,1]); I=I*np.exp(-dist/14000.); C=C*np.exp(-dist[:,None]/np.array([[60000.,30000.,16000.]]))
    u,v,r,ok=splat(P,C,I,J,1.05,t); idx=np.nonzero(ok&(I>1e-4))[0]; R0=float(np.median(r[idx])); cache={}
    for i in idx:
        bx,by=int(np.clip((u[i]/W*2-1)*3+3.5,0,6)),int(np.clip((v[i]/H*2-1)*1.5+2,0,3)); key=(bx,by)
        if key not in cache: m,R,sub=sprite(R0,(bx-3)/3.,(by-1.5)/1.5*.42); cache[key]=[[(lambda q_:q_/ (math.pi*R0*R0))(np.pad(m,((sy,sub-sy),(sx,sub-sx))).reshape(-1,sub,m.shape[1]//sub+1,sub).mean((1,3)).astype(np.float32)) for sx in range(sub)] for sy in range(sub)],R
        (sp,R)=cache[key]; x,y=u[i]+60,v[i]+60; xi,yi=math.floor(x),math.floor(y); s_=sp[int((y-yi)*4)][int((x-xi)*4)]; a,b=yi-R,xi-R; h_,w_=s_.shape
        if a<0 or b<0 or a+h_>H+120 or b+w_>W+120: continue
        im[a:a+h_,b:b+w_]+=s_[...,None]*(C[i]*I[i]).astype(np.float32)
    im*=SC
    M=np.array(J['m']); Rm=M[:3,:3]; hz=H/2-LN/36*W*float((np.array([0,1.,0])@Rm)[1]/-(np.array([0,1.,0])@Rm)[2]) # where the level horizon falls
    # light spilled between the lamps, haze over the far streets, and the sky's glow
    sm=cv2.resize(im,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); gl=.20*cv2.GaussianBlur(sm,(0,0),5)+.16*cv2.GaussianBlur(sm,(0,0),18)+.13*cv2.GaussianBlur(sm,(0,0),60); im=im+cv2.resize(gl,(W+120,H+120),interpolation=cv2.INTER_CUBIC); im=im[60:60+H,60:60+W]
    y=np.arange(H,dtype=np.float32)[:,None]; x=np.linspace(-1,1,W,dtype=np.float32)[None]; e=(hz-y)/H; up=np.clip(e,0,1); bl=max(2.,R0*1.25)
    sky=np.exp(-up/.10)[...,None]*np.array([.060,.036,.021],np.float32)*(1.0-.38*x[...,None])+np.exp(-up/.45)[...,None]*np.array([.0105,.0100,.0125],np.float32)*(1-.15*x[...,None])+np.array([.0018,.0024,.0046],np.float32)
    cl=CLOUD[:, :]; sky=sky*(1+.20*cl[...,None]*np.exp(-np.abs(up-.10)/.12)[...,None])
    land=np.array([.0013,.0012,.0014],np.float32)+np.exp(-np.clip(-e,0,1)/.05)[...,None]*np.array([.0165,.0115,.0085],np.float32)*(1-.3*x[...,None])
    rd=np.interp((np.arange(W)-W/2)*1.,RX+(0),RY)[None]; m=1/(1+np.exp(np.clip(((hz-rd*LN/36*W)-y)/bl*2.2,-40,40))); base=sky*(1-m[...,None])+land*m[...,None]; im=im+base
    return im
def ridge(): # the far hills across the river, from the survey, as an angle above level for every picture column
    a=np.linspace(-24,24,900); D=np.arange(5200,31000,60.); b=np.radians(a)+BR; X=HX+np.sin(b)[:,None]*D; Y=HY+np.cos(b)[:,None]*D; z=dz(X,Y)-HZ-1.2-D[None]**2/(2*RE); r_=(z/D[None]).max(1); r_=np.array([np.median(r_[max(0,k-22):k+23]) for k in range(len(r_))]); r_=np.convolve(np.pad(r_,4,'edge'),np.ones(9)/9,'valid'); print('ridge',r_.min(),r_.max()) if __name__=='__main__' else None; return np.tan(np.radians(a))*LN/36*W,r_
LN=CAM['lens']; RX,RY=ridge(); rg=np.random.default_rng(9)
def cloud():
    o=np.zeros((H,W),np.float32)
    for k,(w,h,a) in enumerate(((6,4,1.),(13,9,.6),(28,20,.35),(60,44,.18))): o+=a*cv2.resize(rg.standard_normal((h,w)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    return np.clip(o/1.3,-1.2,1.6)
CLOUD=cloud(); SC=float(os.environ.get('SC','470'))
def tone(x): x=x*1.; l=x.max(2,keepdims=True); x=x+np.clip(l-1.2,0,None)*.16; return np.clip(1-np.exp(-x*1.05),0,1)**(1/2.2)
def compose(f,cam,fgp):
    b=tone(frame(f,cam)); fg=cv2.imread(fgp,-1) if fgp else None
    if fg is not None:
        fg=fg.astype(np.float32)/65535.; fg=cv2.resize(fg,(W,H),interpolation=cv2.INTER_LANCZOS4) if fg.shape[1]!=W else fg; a=np.clip(fg[...,3:],0,1); c=fg[...,2::-1]; v=cv2.GaussianBlur(np.clip(b-.35,0,1),(0,0),14)*.16; b=b*(1-a)+c*a+v*a
    return (np.clip(b[...,::-1],0,1)*65535+.5).astype(np.uint16)
def job(a): f,o,g_=a; cv2.imwrite(o,compose(f,CAM,g_),[cv2.IMWRITE_PNG_COMPRESSION,2]); return f
if __name__=='__main__':
    if sys.argv[1]=='test': print('lights',len(PP),'cars',len(CARS),'hill',HZ); cv2.imwrite(sys.argv[3],compose(int(sys.argv[2]),CAM,sys.argv[4] if len(sys.argv)>4 else None))
    else:
        out,fg,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); st=int(sys.argv[5]) if len(sys.argv)>5 else 1; os.makedirs(out,exist_ok=True); J=[(f,f'{out}/f_{f:04d}.png',f'{fg}/f_{f:04d}.png') for f in range(a,b+1,st) if os.path.exists(f'{fg}/f_{f:04d}.png')]
        with ProcessPoolExecutor(5) as ex: print('done',len(list(ex.map(job,J))))
