# version 2 picture edit: every chapter's words in one place and one style. everything about timing and words comes from v_edl.py
# v_edit.py range a b out.mp4 | still f out.png | flash a b      env DRAFT=1: use prev2/ frames (every few frames) instead of frames2/
import cv2,numpy as np,sys,os,math,subprocess,threading,functools
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import v_edl as E
import ad_edit as A
from ad_grade import finish,grain
from ad_edit import text,sm,fnt,AVN,AVI,DIN,BSK,FF,flashes,title
W,H=1920,804; DRAFT=os.environ.get('DRAFT')=='1'; FR=os.environ.get('PREV','prev3') if DRAFT else 'frames2'; INK=np.array([.84,.91,.96],np.float32)
@functools.lru_cache(200)
def mask(s,kind,x,y,al='l'):
    f,tr,v={'year':(fnt(DIN,224),10,255),'say':(fnt(AVN,80,AVI['med']),.8,242),'note':(fnt(AVN,54,AVI['med']),1.6,215),'dw':(fnt(BSK,176,1),2,250),'dn':(fnt(BSK,88,2),1,200),'db':(fnt(BSK,88,0),1,228),'after':(fnt(BSK,104,2),2,225)}[kind]
    im=Image.new('L',(W*2,H*2),0); text(ImageDraw.Draw(im),x*2,y*2,s,f,tr,v,al); a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255; sh=np.clip(cv2.GaussianBlur(a,(0,0),16)*1.6+cv2.GaussianBlur(a,(0,0),4)*.8,0,1)*.70; return a[...,None],sh[...,None]
def lay(x,s,kind,px,py,e,al='l',g=1.):
    if e<=.002: return x
    a,sh=mask(s,kind,px,py,al); x=x*(1-sh*e); return x+(INK*g-x)*a*e*.96
def wrap(s,n=74):
    if len(s)<=n: return [s]
    w=s.split(); o=[''];
    for q in w:
        if len(o[-1])+len(q)+1>n and len(o)<3: o.append('')
        o[-1]=(o[-1]+' '+q).strip()
    return o
YB=H-70; LH=52; ONE=max(len(wrap(s)) for _,_,_,L in E.CH for _,_,s in L)
NW=int(sum(ImageDraw.Draw(Image.new('L',(8,8))).textlength(c,font=fnt(BSK,176,1))+2 for c in E.DEFN[2])/2)+26
POOL=(np.exp(-(np.maximum(np.arange(W)-560,0)/430.)**2)[None]*np.clip((np.arange(H)-H*.60)/(H*.24),0,1)[:,None]**1.5).astype(np.float32)[...,None] # a soft shade in the corner where the words sit, so they read over a bright table
def words(x,i):
    for a,b,yr,L in E.CH:
        if a<=i<b:
            x=x*(1-.58*POOL*sm((i-a)/16)*sm((b-i)/12))
            x=lay(x,yr,'year',92,YB-LH*(ONE-1)-58,sm((i-a)/12)*sm((b-i)/8))
            for p,q,s in L:
                if p<=i<q: e=sm((i-p)/9)*sm((q-i)/7); y0=YB-LH*(ONE-1); [None for _ in()];
                else: continue
                for k,l in enumerate(wrap(s)): x=lay(x,l,'say',96,y0+k*LH,e)
    a,b,w,d=E.DEFN
    if a<=i<b: o=sm((b-i)/10); x=lay(x,w,'dw',150,250,sm((i-a)/12)*o); x=lay(x,'(noun)','dn',150+NW,250,sm((i-a-6)/12)*o*.8); u=wrap(d,30); [x:=lay(x,l,'db',153,322+k*54,sm((i-a-14-10*k)/12)*o) for k,l in enumerate(u)]
    a,b,s=E.NOTE
    if a<=i<b: o=sm((i-a)/10)*sm((b-i)/8); x=x*(1-.62*POOL*o); x=lay(x,s,'say',96,YB,o)
    return x
ENDS=[('This film is an AI-made dramatization, built entirely on a computer.','med',56,255),('',0,18,0),('The narrator is not a real person. The voice is computer-made.','reg',46,225),('The shooting is invented. No real crime victim is portrayed, and no modern case is re-enacted.','reg',46,225),('',0,24,0),('2008: the city denied the claims, and settled in 2011.   1980: a man was convicted in 2022.','reg',40,190),('Accounts of 1876 differ. In 2021 the city apologized for it.','reg',40,190)]
SRC=[('Bay Miwok','East Bay Regional Park District.'),('1851','History of Contra Costa County, 1882.'),('Spring 1876','Sacramento Daily Union, 2 May 1876. City of Antioch, 2021.'),('July 1876','W. A. Goodyear, 1877. East Bay Regional Park District.'),('1980','ABC7. Contra Costa District Attorney.'),('2008','Williams v. City of Antioch. ACLU of Northern California. SFGate.'),('2020','CBS News Bay Area. SFBay.'),('2023','KTVU. CNN. Local News Matters.'),('2024','CBS News Bay Area. Contra Costa News.'),('CPR class','Los Medanos College.')]
CRED=['Hills and aerial photo: U.S. Geological Survey.  Terrain Tiles.  Streets: © OpenStreetMap contributors.','Objects, skies, surfaces: Poly Haven (CC0).  People: Microsoft Rocketbox (MIT).  Fire: JangaFX (CC0).  Sounds: BigSoundBank (CC0).  Voice: Qwen3-TTS (Apache 2.0).','CC BY 4.0 models: see CREDITS.md for every name.']
def credits_cc():
    p='cache/cc_names.txt'; return open(p).read().strip() if os.path.exists(p) else CRED[2]
@functools.lru_cache(4)
def endim(s):
    im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im)
    if s=='E1':
        hs=sum(q[2]*1.62 for q in ENDS); y=H-hs*.5+10
        for t_,w,sz,v in ENDS:
            y+=sz*1.62
            if t_: text(d,W,y,t_,fnt(AVN,sz,AVI[w]),1.0,v,'c')
    else:
        text(d,W,128,'SOURCES',fnt(DIN,60),10,235,'c')
        for i,(a,b) in enumerate(SRC): y=222+i*100; text(d,1180,y,a,fnt(AVN,44,AVI['dem']),1,220,'r'); text(d,1220,y,b,fnt(AVN,44,AVI['reg']),1,208)
        for i,l in enumerate(CRED[:2]+[credits_cc()]): text(d,W,1290+i*62,l,fnt(AVN,36,AVI['reg']),.8,172,'c')
    return np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
PL={}; NEAR=os.environ.get('NEAR')=='1'
def raw(s,k):
    if s in E.ALIAS: s,o=E.ALIAS[s]; k=min(k+o,E.NEED[s])
    d=f'{FR}/{s}'; im=cv2.imread(f'{d}/f_{k:04d}.png',cv2.IMREAD_UNCHANGED)
    if im is not None: return im
    if not DRAFT: raise SystemExit(f'missing {d}/f_{k:04d}.png')
    fr=PL.get(s) or PL.setdefault(s,sorted(int(q[2:6]) for q in os.listdir(d)) if os.path.isdir(d) else [])
    if not fr: return np.zeros((302,720,3),np.uint8)
    rd=lambda q:(lambda im:(im/257 if im.dtype==np.uint16 else im).astype(np.uint8))(cv2.imread(f'{d}/f_{q:04d}.png',cv2.IMREAD_UNCHANGED)); lo=max([q for q in fr if q<=k] or [fr[0]]); hi=min([q for q in fr if q>=k] or [fr[-1]])
    if lo==hi: return rd(lo)
    a,b=rd(lo),rd(hi); u=(k-lo)/(hi-lo); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=[cv2.cvtColor(cv2.LUT(q,A.GL),cv2.COLOR_BGR2GRAY) for q in(a,b)]; fw,bw=D.calc(g[0],g[1],None),D.calc(g[1],g[0],None); hh,ww=g[0].shape; gx,gy=np.meshgrid(np.arange(ww,dtype=np.float32),np.arange(hh,dtype=np.float32)); P=cv2.remap(a,gx-u*fw[...,0],gy-u*fw[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(b,gx-(1-u)*bw[...,0],gy-(1-u)*bw[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(P,1-u,Q,u,0)
K5=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)); K9=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))
def shore(P): # the water's edge: the lowest lamp in each stretch, as one smooth curve
    xs=[];ys=[]
    for c in range(0,W-300,60):
        r=np.where(P[int(H*.6):,c:c+60].max(1)>.16)[0]
        if len(r): xs.append(c+30); ys.append(r[-1]+int(H*.6))
    if len(xs)<8: return None
    xs,ys=np.array(xs,float),np.array(ys,float); k=np.polyfit(xs/W,ys,3)
    for _ in range(3): d=ys-np.polyval(k,xs/W); g=np.abs(d)<max(6.,1.4*np.median(np.abs(d))); k=np.polyfit(xs[g]/W,ys[g],3)
    return k
SK={}; SL=threading.Lock(); AX=np.array([.04,.18,.32,.46,.60,.72])
def shoreline(j): # read it off many frames, then let it move as smoothly as the camera does
    with SL:
        if 'c' not in SK:
            L=next(e[6] for e in E.EDL if e[1]=='a1'); T_=[k for k in range(1,E.NEED['a1']+1,3) if os.path.exists(f'{FR}/a1/f_{k:04d}.png')]
            def one(k): x=np.clip(finish(raw('a1',k),L,k),0,1).astype(np.float32); return shore(np.clip(x-cv2.morphologyEx(x,cv2.MORPH_OPEN,K5),0,1).max(2))
            with ThreadPoolExecutor(6) as p: R_=[(k,np.polyval(q,AX)) for k,q in zip(T_,p.map(one,T_)) if q is not None]
            t=np.array([r[0] for r in R_],float); Y=np.array([r[1] for r in R_]); c=[]
            for m in range(len(AX)):
                g=np.ones(len(t),bool)
                for _ in range(4): q=np.polyfit(t[g]/100,Y[g,m],2 if len(t)>12 else 1); d=np.abs(Y[:,m]-np.polyval(q,t/100)); g=d<=max(1.5,2*np.median(d))
                c.append(q)
            SK['c']=c
    return np.polyfit(AX,[np.polyval(q,(j+1)/100) for q in SK['c']],3)
def dark_between(x,j):
    "a town at night from a hill: the lamps glow, each lights a little ground, and between them it is nearly black. the river takes long broken reflections"
    x=x.astype(np.float32); y=np.clip((np.arange(H)/H-.36)/.10,0,1)[:,None,None].astype(np.float32); near=np.clip((np.arange(H)/H-.55)/.38,0,1)[:,None,None].astype(np.float32); G_=cv2.morphologyEx(x,cv2.MORPH_OPEN,K5); P=np.clip(x-G_,0,1); L=G_.max(2,keepdims=True); G2=G_*(.03+.42*smooth(.16,.90,L)); gl=cv2.GaussianBlur(P**1.5,(0,0),1.6)*(1.3+1.6*near)+cv2.GaussianBlur(P**2,(0,0),6)*(.9+1.6*near)+cv2.GaussianBlur(P**2,(0,0),30)*.55
    o=1-(1-np.clip(G2,0,1))*(1-np.clip(1.9*P**1.25,0,1))*(1-np.clip(gl,0,.95)); o=x*(1-y)+o*y
    k=shoreline(j)
    if k is not None:
        ys=np.polyval(k,np.arange(W)/W); B=cv2.GaussianBlur(P,(0,0),2.4)*1.6+cv2.GaussianBlur(P,(0,0),8)*1.2; yy=np.arange(H,dtype=np.float32)[:,None]; d=yy-ys[None].astype(np.float32); R=np.zeros_like(x); gx=np.repeat(np.arange(W,dtype=np.float32)[None],H,0); F=haze_field(9); hh=H//6; rp=cv2.resize(F[0][int(j*.5)%300:int(j*.5)%300+hh+1,:W//6+1],(W,H*3),interpolation=cv2.INTER_CUBIC)[::3][:H]
        for s_ in(6,16,30,48,70,95): R+=cv2.remap(B,gx+rp.astype(np.float32)*(1.+d*.02),(ys[None]-s_*.55-d*.25).astype(np.float32)*np.ones_like(gx),cv2.INTER_LINEAR)*math.exp(-s_/60.)
        a=smooth(1.,7.,d)*np.exp(-np.clip(d,0,None)/42.)*(.55+.45*smooth(-.6,.9,rp))*(1-smooth(W*.70,W*.86,gx)); o=o+R*(a*.85)[...,None]*np.array([.92,.98,1.],np.float32)
    return np.clip(o,0,1)
def drift(amt,vx=.55,seed=11,top=0.): # fog is never even: broad, slow patches move through it. black stays black
    def f(x,j):
        F=haze_field(seed); hh,ww=H//6,W//6; o=int(min(300,j*vx*.35+20)); fr=(j*vx*.35+20)-int(j*vx*.35+20) if j*vx*.35+20<300 else 0.; A_=F[3][o:o+hh+2,:ww+2]; B_=F[3][o+1:o+hh+3,:ww+2]; a=cv2.GaussianBlur(A_*(1-fr)+B_*fr,(0,0),9); a=a/(F[3].std()*.55+1e-6); a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC); m=1+amt*np.clip(a,-1.6,1.6)*(1-smooth(.62,.92,x.max(2))); return np.clip(x*m[...,None].astype(np.float32),0,1)
    return f
FP=np.array([(.30,.03,.20,.62),(.50,.05,.36,.92),(.68,.12,.58,1.),(.84,.36,.82,1.),(1.,.78,.96,1.)],np.float32) # heat, then blue green red: deep orange, orange, yellow, near white
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
@functools.lru_cache(4)
def haze_field(seed): r=np.random.default_rng(seed); f=np.stack([cv2.GaussianBlur(cv2.resize(r.standard_normal((H//6+380,W//6+8)).astype(np.float32),None,fx=1,fy=1),(0,0),q) for q in(2.2,2.2,7.,7.)],0); return f/f.std((1,2),keepdims=True)
def fire_rush(x,j): # the fire is far out of focus behind the lamp. its light spills on the walls, the hot air shakes the view, then it swallows the lens, then nothing. the roar goes on over black
    x=x.astype(np.float32); w=np.array([.114,.587,.299],np.float32); hot=smooth(.42,.80,cv2.GaussianBlur(x@w,(0,0),9))
    q=cv2.GaussianBlur(hot,(0,0),26); F=haze_field(5); hh,ww=H//6,W//6; o=int(np.clip(j*3.4,0,370)); d=[cv2.resize(F[k][o:o+hh+1,:ww+1],(W+6,H+6),interpolation=cv2.INTER_CUBIC)[:H,:W] for k in range(4)]; gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); a=q*(3.0+4.*np.clip(j/70,0,1)); x=cv2.remap(x,(gx+a*(.6*d[0]+1.8*d[2])).astype(np.float32),(gy+a*(.6*d[1]+1.8*d[3])).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    Y=cv2.GaussianBlur(x@w,(0,0),6.); m=np.maximum(smooth(.40,.72,Y),smooth(.50,.66,cv2.GaussianBlur(Y,(0,0),32)))[...,None]; Z=.45*cv2.GaussianBlur(Y,(0,0),16+4*float(smooth(20,58,j)))+.55*cv2.GaussianBlur(Y,(0,0),46); base=cv2.GaussianBlur(Y,(0,0),90); t=np.clip(.70+(Z-base)*(1.2+.9*float(smooth(20,58,j)))+(Z-.70)*.75,.30,1); lone=1-smooth(.28,.55,cv2.GaussianBlur(Y,(0,0),46)); t=t*(1-lone)+lone*np.clip(.78+(Y-base)*1.2+(Y-.70)*.6,.45,1); c=np.stack([np.interp(t,FP[:,0],FP[:,k]) for k in(1,2,3)],-1).astype(np.float32); f=c*m; x=x*(1-m)*(1+1.5*min(.28,float(hot.mean())))+f # and the walls take its light
    s_=cv2.resize(f,(W//8,H//8),interpolation=cv2.INTER_AREA); gl=sum(cv2.GaussianBlur(s_,(0,0),r)*k for r,k in((3.,.30),(9.,.34),(26.,.42))); gl=cv2.resize(gl,(W,H),interpolation=cv2.INTER_CUBIC)*np.array([.42,.80,1.],np.float32); x=1-(1-np.clip(x,0,1))*(1-np.clip(gl,0,.9)*(1-.65*m))
    g=np.clip((j-70)/13,0,1)
    if g>0: k=.02+5.5*g**2; b=cv2.GaussianBlur(x*m,(0,0),70+60*g)*np.array([.36,.70,1.],np.float32); x=(1-np.exp(-k*(x+b*1.5*g**1.3)))/(1-np.exp(-k)); x=x+(np.array([.74,.92,1.],np.float32)*x.max(2,keepdims=True)-x)*.85*g**.6
    if j>=81: q=np.clip((j-81)/9,0,1); x=cv2.GaussianBlur(np.clip(x,0,1),(0,0),3+40*q)*np.array([(1-q)**5,(1-q)**2.2,1.],np.float32)*(1-q)**1.3
    return np.clip(x,0,1)
_fog=drift(.10,.5,17)
_bx=np.polyfit([1,33,65,97,121,145],[1341,1287,1222,1140,1064,976],3); _X=np.arange(W,dtype=np.float32)[None]; _Y=np.arange(H,dtype=np.float32)[:,None]; _dk=np.interp(np.arange(W),[0,200,700,1100,1500,1919],[156,190,277,344.5,402.5,440]).astype(np.float32)[None]
def foglight(x,j): # the car's light lies along the road deck and fans out ahead of it, in fog on both sides of the bridge
    xs=float(np.polyval(_bx,j+1)); ys=float(np.interp(xs,np.arange(W),_dk[0]))-5; d=xs-_X; hh=_dk-_Y; e=np.clip(x-.085,0,1); a=70+.34*np.maximum(d,0); w=.30+.70*np.exp(-(np.maximum(hh,0)/a)**1.5); x=np.where(hh[...,None]>0,x-e*(1-w)[...,None],x)
    h=np.clip(x-.10,0,1).astype(np.float32); h[int(H*.6):]=0; s=cv2.resize(h,(W//8,H//8),interpolation=cv2.INTER_AREA)
    g=sum(k*cv2.GaussianBlur(s,(0,0),r,borderType=cv2.BORDER_CONSTANT) for k,r in((.34,6),(.55,15),(.55,34))); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)
    al=(d*.165+(_Y-ys)); q=np.zeros((H,W),np.float32); fl=.82+.18*math.sin(j*.9)*math.sin(j*.37+1) # rail posts pass in front
    for ox,k in((-1.,1.),(8.5,.8)): r2=(_X-xs-ox)**2+(_Y-ys-ox*.12)**2; q+=k*fl*(1.1*np.exp(-r2/9.)+.30*np.exp(-r2/160.)+.10*np.exp(-r2/2600.))
    q+=.10*np.exp(-(al/7.)**2)*np.exp(-np.abs(d)/110.)
    q=np.where(hh>-3,q,q*.35)[...,None]*np.array([.80,.93,1.],np.float32); y=x+(np.clip(g,0,1)+q)*(1-np.clip(x,0,1)); return _fog(y,j)
TWEAK=dict(k8=drift(.055),k3=drift(.10,.4,12),s7=drift(.08,.4,13),s8=drift(.08,.4,14),s9=drift(.07,.4,15),s11=drift(.07,.4,16),b2=foglight,m8=drift(.12,.7,18),c7=drift(.07,.8,19),h3=drift(.035,.4,20),m6=lambda x,j:x+(fire_rush(x,j-72)-x)*float(smooth(38,72,j)),m7=fire_rush)
# each era has its own colour and its own film grain, so the chapters don't look like one filter. shot: gains blue, green, red | colour strength | black level | grain
TONE={}
for ss_,v_ in {('a1',):(1.03,1.0,.98,.96,.002,.55),('r2',):(1.05,.97,1.0,1.06,.003,.9),('d3','d4'):(.96,1.0,1.0,.90,.003,1.15),('c5','c6','c7','c8'):(.95,.965,1.05,1.0,.001,1.2),('m5','m6','m7','m8','m9'):(1.06,1.035,.96,.74,.0,1.0),('b2',):(1.04,1.0,.97,1.0,.004,.8),('b3',):(1.02,1.05,.95,.82,.010,1.6),('h3',):(.90,1.045,.985,.86,.005,.8),('h2',):(1.05,1.0,.97,1.0,.002,.7),('k6',):(1.02,1.02,.98,.88,.005,.5),('k3',):(1.04,1.0,.97,1.05,.003,.5),('p2',):(1.02,1.0,.98,.95,.001,.45),('s7','s8','s9','s10','s11'):(1.0,.975,1.02,.94,.007,.7),('s12',):(1.03,1.0,.98,.9,.003,.6),('k8','k7'):(1.02,1.0,1.0,.95,.004,.55),('y1',):(1.0,1.0,1.0,1.0,.002,.5)}.items():
    for q_ in ss_: TONE[q_]=v_
def tone(x,s):
    if s not in TONE: return x
    b,g,r,sat,lift,_=TONE[s]; l=x@np.array([.07,.72,.21],np.float32); x=l[...,None]+(x-l[...,None])*sat; x=np.clip(x*np.array([b,g,r],np.float32),0,1); return lift*np.array([1.15,1.,.9],np.float32)+x*(1-lift)
def frame(i,txt=True):
    f0,e=[(a,b) for a,b in E.T if a<=i][-1]; k,s,st,n,fi,fo,look=e; j=i-f0
    if k=='black': x=np.zeros((H,W,3),np.float32)
    elif k=='title':
        x=title(j,n); x=lay(x,'What stays after.','after',W/2,H*.68+70,sm((j-52)/18)*sm((n-1-j)/14),'c') if False else x
        a,_=mask('What stays after.','after',W/2,692,'c'); x=x+a*np.array([.42,.62,.86],np.float32)*sm((j-50)/20)*sm((n-1-j)/14)*.8
    elif k=='end': x=endim(s)[...,None]*INK*sm((j-3)/12)*sm((n-1-j)/14)
    else:
        x=np.clip(finish(raw(s,st+j),look,i),0,1); x=TWEAK[s](x,j) if s in TWEAK else x; x=tone(x,s); x=words(x,i) if txt else x
    if fi and j<fi: x=x*(sm(j/fi)**1.2)
    if fo and n-1-j<fo: x=x*(sm((n-1-j)/fo)**1.2)
    if DRAFT and k=='shot' and not os.environ.get('NOMARK'): x=lay(x,'ROUGH PREVIEW','note',W-60,44,.35,'r')
    return (np.clip(grain(x,i,TONE[s][5] if s in TONE else .7),0,1)*255+.5).astype(np.uint8)
def small(i): return cv2.cvtColor(cv2.resize(frame(i,False),(192,80),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(float)/255
if __name__=='__main__':
    c=sys.argv[1]
    if c=='still': cv2.imwrite(sys.argv[3],frame(int(sys.argv[2])))
    elif c=='flash': a,b=int(sys.argv[2]),int(sys.argv[3]); m,k,f=flashes(np.array([small(i) for i in range(a,b)])); print('max light changes in one second',m,'near frame',a+k,[a+int(q)+1 for q in np.nonzero(f)[0]])
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; crf=os.environ.get('CRF','17'); sc=os.environ.get('SCALE'); vf=(f'scale={sc}:flags=lanczos:' if sc else 'scale=')+'out_color_matrix=bt709:out_range=tv'
        pr=subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','3','-preset','medium','-crf',crf,'-tune','film','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf',vf,out],stdin=subprocess.PIPE); title(0,132); endim('E1'); endim('E2')
        with ThreadPoolExecutor(3) as ex:
            for q in range(a,b,12):
                for y in ex.map(frame,range(q,min(b,q+12))): pr.stdin.write(y.tobytes())
        pr.stdin.close(); rc=pr.wait(); print(out,rc); sys.exit(rc)
