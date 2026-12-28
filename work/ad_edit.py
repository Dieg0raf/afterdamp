# picture edit: conform, grade, on-screen words, title, end cards, grain -> ffmpeg
# ad_edit.py range a b out.mp4 | flash a b | still f out.png      (env DRAFT=1 uses the rough preview frames)
import cv2,numpy as np,sys,os,subprocess,math,functools,threading
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg,ad_edl as edl
from ad_grade import finish,grain,LOOK
FF=imageio_ffmpeg.get_ffmpeg_exe(); W,H=1920,804; DRAFT=os.environ.get('DRAFT')=='1'
DIN='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'; AVN='/System/Library/Fonts/Avenir Next.ttc'; BSK='/System/Library/Fonts/Supplemental/Baskerville.ttc'
def fnt(p,s,i=0): return ImageFont.truetype(p,s,index=i)
AVI=dict(reg=7,med=5,dem=2,ita=4)
def sm(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def text(d,x,y,s,font,tr,fill,al='l'):
    w=sum(d.textlength(c,font=font)+tr for c in s)-tr; x=x-w/2 if al=='c' else x-w if al=='r' else x
    for c in s: d.text((x,y),c,font=font,fill=fill,anchor='ls'); x+=d.textlength(c,font=font)+tr
    return w
@functools.lru_cache(400)
def line(s,kind,x,y,al):
    "one line of words as a mask with a soft dark halo so it reads over any picture"
    f,tr,v={'big':(fnt(DIN,116),9,255),'year':(fnt(DIN,330),20,255),'body':(fnt(AVN,62,AVI['med']),1.2,238),'small':(fnt(AVN,50,AVI['med']),1.4,215),'note':(fnt(AVN,46,AVI['med']),2.2,205),'name':(fnt(AVN,56,AVI['med']),1.2,235),'age':(fnt(AVN,44,AVI['reg']),1.2,185),'card':(fnt(DIN,300),46,255),'dw':(fnt(BSK,150,1),2,250),'dn':(fnt(BSK,84,2),1,200),'db':(fnt(BSK,84,0),1,225)}[kind]
    im=Image.new('L',(W*2,H*2),0); text(ImageDraw.Draw(im),x*2,y*2,s,f,tr,v,al); a=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255; sh=np.clip(cv2.GaussianBlur(a,(0,0),12)*1.5+cv2.GaussianBlur(a,(0,0),3)*.8,0,1)*.74; return a[...,None],sh[...,None]
INK=np.array([.86,.93,.97],np.float32)
def lay(x,s,kind,px,py,al,e,g=1.):
    if e<=0: return x
    a,sh=line(s,kind,px,py,al); return x*(1-sh*e)+(INK*g-x*(1-sh*e))*a*e*.96
def words(x,shot,j):
    for a,b,L,st in edl.SC.get(shot,()):
        if not a<=j<b+1: continue
        k=j-a; out=sm((b-j)/9)
        if st in('note',): x=lay(x,L[0],'note',96,H-62,'l',sm(k/12)*out)
        elif st=='place': x=lay(x,L[0],'body',96,H-70,'l',sm(k/12)*out)
        elif st in('fact','claim'):
            n=len(L); y0=H-70-(n-1)*46; big=st=='fact' and n>1
            for i,s in enumerate(L): x=lay(x,s,'big' if big and i==0 else 'body',96,y0+i*46-(14 if big and i==0 else 0),'l',sm((k-i*(16 if n<3 else 20))/12)*out)
        elif st=='low': x=lay(x,L[0],'body',W/2,H-74,'c',sm(k/12)*out)
        elif st=='low2': [None for _ in()]; x=lay(x,L[0],'body',W/2,H*.20,'c',sm(k/16)*out); x=lay(x,L[1],'body',W/2,H*.20+54,'c',sm((k-52)/18)*out)
        elif st=='counter':
            y=1980+int(round(37*sm((k-58)/62))) ; x=lay(x,str(y),'year',96,H-150,'l',sm(k/12)*out)
            if k<62: x=lay(x,'A killing near the Antioch Bridge.','body',100,H-92,'l',sm((k-10)/12)*sm((62-k)/8)*out)
            x=lay(x,'2017: an arrest.','body',100,H-92,'l',sm((k-122)/8)*out); x=lay(x,'2022: a conviction.','body',560,H-92,'l',sm((k-140)/8)*out)
        elif st=='miners':
            o1=sm((92-k)/12)
            for i,(nm,ag) in enumerate(MEN): cx=(300,840,1380)[i%3]; yy=128+62*(i//3); e=sm((k-4-i*4)/10)*o1; x=lay(x,nm,'name',cx,yy,'l',e); (lay if ag else None) and (x:=lay(x,ag,'age',cx+NW(nm)+16,yy,'l',e) if ag else x)
            x=lay(x,'Buried at Rose Hill, July 1876','small',300,128+62*3+4,'l',sm((k-44)/10)*o1*.9)
            x=lay(x,'The blast burned them.','body',W/2,150,'c',sm((k-100)/8)*out); x=lay(x,'The afterdamp suffocated them.','body',W/2,206,'c',sm((k-112)/8)*out); x=lay(x,'Eleven men died.','body',W/2,262,'c',sm((k-124)/8)*out)
    return x
MEN=[('William Gething','36'),('David W. Griffiths','42'),('Thomas D. James','29'),('Meredith Lewis','38'),('George M. Reynolds','29'),('Evan Smith','27'),('David Watts',''),('Theophilus Watts','27'),('William L. Williams','18')]
@functools.lru_cache(50)
def NW(s): f=fnt(AVN,56,AVI['med']); d=ImageDraw.Draw(Image.new('L',(8,8))); return sum(d.textlength(c,font=f)+1.2 for c in s)/2
def card(s,f,n):
    x=np.zeros((H,W,3),np.float32); e=sm(f/10)*sm((n-1-f)/9)
    if s=='94509': x=lay(x,'94509','card',W/2,H/2+50,'c',e,.92)
    else:
        X0=520; x=lay(x,'afterdamp','dw',X0,340,'l',e); x=lay(x,'(n.)','dn',X0+398,340,'l',e*.8); x=lay(x,'the poison gas left in a mine','db',X0,420,'l',sm((f-16)/12)*sm((n-1-f)/9)); x=lay(x,'after an explosion','db',X0,472,'l',sm((f-34)/12)*sm((n-1-f)/9))
    return x
TM={}
def fnoise(t,seed=0): r=np.random.default_rng(seed); p=r.random(400)*2-1; i=int(t); u=t-i; u=u*u*(3-2*u); return p[i]*(1-u)+p[i+1]*u
def title(f,n):
    "one small flame in bad air lights the name of the film; it nearly goes out, and doesn't"
    t=f/24
    if not TM:
        S=2; im=Image.new('L',(W*S,H*S),0); text(ImageDraw.Draw(im),W*S/2+22*S/2,H*S*.560,'AFTERDAMP',fnt(DIN,250*S),44*S,255,'c'); TM['m']=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
        r=np.random.default_rng(4); q=np.zeros((H*2,W*2),np.float32)
        for k in range(6): s=2**k*3; q+=cv2.resize(r.standard_normal((s,int(s*2.4))).astype(np.float32),(W*2,H*2),interpolation=cv2.INTER_CUBIC)*.55**k
        TM['q']=(q-q.min())/(q.max()-q.min()); TM['yx']=np.mgrid[0:H,0:W].astype(np.float32); st=np.zeros((H*2,W*2),np.float32); p=r.integers(0,H*W*4,420); st.flat[p]=r.random(420)**3; TM['d']=cv2.GaussianBlur(st,(0,0),1.1)*7
    m=TM['m']; yy,xx=TM['yx']; z=1+.030*f/n; A=np.float32([[z,0,W/2*(1-z)],[0,z,H*.5*(1-z)]]); m=cv2.warpAffine(m,A,(W,H),flags=cv2.INTER_CUBIC)
    lit=sm((f-3)/16); gust=math.exp(-((t-3.75)/.26)**2); fl=(1+.10*fnoise(f*.42,1)+.06*fnoise(f*.9,2)); I=lit*fl*(1-.80*gust); I=I*(1+.10*sm((t-4.2)/.8)); fx,fy=W*.5,H*.735; lean=(26*gust+4*fnoise(f*.25,3))
    d=np.sqrt((xx-fx)**2+((yy-fy)*1.12)**2); lamp=I/(1+(d/205)**2); lamp2=I*np.exp(-d/330)*.55
    qx=cv2.warpAffine(TM['q'],np.float32([[1,0,-60-t*9],[0,1,-260-t*-7]]),(W,H),borderMode=cv2.BORDER_REFLECT); mo=cv2.warpAffine(TM['d'],np.float32([[1,0,-300-t*6],[0,1,-420+t*9]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    amb=np.array([.05,.27,.78],np.float32); hot=np.array([.30,.68,1.],np.float32); haze=(lamp*.34+lamp2*.42)*(.35+1.1*qx**1.6)
    x=haze[...,None]*amb*.62+(mo*lamp*1.0)[...,None]*hot; g=np.clip((fy-yy)/(H*.32),0,1); face=(lamp*2.1+lamp2*1.75)*(.80+.35*qx)*(1-.30*g); L=face[...,None]*(amb*.35+hot*.75); x=x*(1-m[...,None]*.92)+L*m[...,None]; ed=np.clip(m-np.roll(m,-2,0),0,1); x+=(ed*(lamp*1.3+lamp2))[...,None]*hot
    # the flame
    hgt=62*(I**.55)*(1+.10*fnoise(f*.6,5)) if I>.01 else 0
    if hgt>2: v=(fy+8-yy)/hgt; cx=fx+lean*np.clip(v,0,1)**1.6; w=hgt*.155*np.clip(1-v,0,1)**.72*np.clip(v*4+.25,0,1)**.5; body=np.clip((w-np.abs(xx-cx))/2.2+.5,0,1)*((v>-.02)&(v<1)); core=np.clip(1-np.abs(xx-cx)/np.maximum(w,.6),0,1)*body; F_=body[...,None]*np.array([.28,.70,1.05],np.float32)*1.0+core[...,None]*np.array([.55,.38,.10],np.float32); blu=body*np.clip(1-v*5,0,1); F_=F_*(1-.75*blu[...,None])+blu[...,None]*np.array([.75,.30,.12],np.float32)*.7; gl=cv2.GaussianBlur(F_,(0,0),14)*.7+cv2.GaussianBlur(F_,(0,0),44)*.8; x=x*(1-body[...,None])+F_+gl*np.array([.4,.8,1.],np.float32)
    # the tin lamp under it, only an edge of light
    bx=np.abs(xx-fx); lampb=((yy>fy+8)&(yy<fy+44)&(bx<15+(yy-fy-8)*.62)).astype(np.float32); lampb=cv2.GaussianBlur(lampb,(0,0),1.); x=x*(1-lampb[...,None])+lampb[...,None]*np.array([.03,.07,.12],np.float32)*I*np.clip(1.3-(yy-fy-8)/30,0,2)[...,None]
    return np.clip(1-np.exp(-x*1.25),0,1)*sm((n-1-f)/14)
ENDS={'E1':[('This film is an AI-made dramatization.','med',52,255),('',0,20,0),('The street characters are invented.','reg',44,225),('No real victim of a modern crime is portrayed. No modern case is re-enacted.','reg',44,225),('',0,26,0),('The city denied the claims in the 2008 lawsuit, and settled.','reg',36,180),('Accounts of 1876 differ. The city apologized to its Chinese residents\u2019 descendants in 2021.' if 0 else 'Accounts of 1876 differ. In 2021 the city apologized for it.','reg',36,180)]}
SRC=[('2024','CBS News Bay Area. Contra Costa News.'),('2020','CBS News Bay Area. SFBay.'),('2023','KTVU. CNN. Local News Matters.'),('2008','Williams v. City of Antioch. ACLU of Northern California. SFGate.'),('1980','ABC7. Contra Costa District Attorney.'),('July 1876','W. A. Goodyear, 1877. History of Contra Costa County, 1882. East Bay Regional Park District.'),('Spring 1876','Sacramento Daily Union, 2 May 1876. City of Antioch, 2021. SFGate.'),('1851','History of Contra Costa County, 1882.'),('Bay Miwok','East Bay Regional Park District.'),('CPR class','Los Medanos College.')]
CRED=['Map data © OpenStreetMap contributors.  Butterfly photo: US Fish & Wildlife Service.  People: Microsoft Rocketbox (MIT).','Props, skies, surfaces: Poly Haven (CC0).  Fire: JangaFX (CC0).  Recorded sounds: BigSoundBank (CC0).','Models from Sketchfab (CC BY 4.0): Daniel Zhabotinsky, LasquetiSpice, Joycestick, ta.holovan, BartoszWWW, MushyDay, weedlog, SusanKing, pixelated_stars, Tobias.De.Maine, DudleyLong.']
EM={}
def endcard(s,f,n):
    if s not in EM:
        im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im)
        if s=='E1':
            hs=sum(q[2]*1.62 for q in ENDS[s]); y=H-hs*.5*1.0+20
            for t_,w,sz,v in ENDS[s]:
                y+=sz*1.62
                if t_: text(d,W,y,t_,fnt(AVN,sz,AVI[w]),1.2,v,'c')
        else:
            text(d,430,150,'SOURCES',fnt(DIN,56),10,235)
            for i,(a,b) in enumerate(SRC): y=222+i*96; text(d,810,y,a,fnt(AVN,40,AVI['dem']),1,215,'r'); text(d,850,y,b,fnt(AVN,40,AVI['reg']),1,205)
            for i,l in enumerate(CRED): text(d,W,1262+i*58,l,fnt(AVN,34,AVI['reg']),1,165,'c')
        EM[s]=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    return EM[s][...,None]*np.array([.86,.92,.96],np.float32)*sm((f-3)/14)*sm((n-1-f)/16)
DIS=None
def pv(s,k):
    "rough frames were rendered every few frames; fill between them with optical flow"
    d=f'prev/{s}'; fr=PL.get(s) or PL.setdefault(s,sorted(int(q[2:6]) for q in os.listdir(d))) if os.path.isdir(d) else []
    if not fr: return np.zeros((336,800,3),np.uint8)
    rd=lambda q:(lambda im:(im/257 if im.dtype==np.uint16 else im).astype(np.uint8))(cv2.imread(f'{d}/f_{q:04d}.png',cv2.IMREAD_UNCHANGED))
    lo=max([q for q in fr if q<=k] or [fr[0]]); hi=min([q for q in fr if q>=k] or [fr[-1]]); a=rd(lo)
    if hi==lo or s=='s3': return a
    b=rd(hi); u=(k-lo)/(hi-lo); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=[cv2.cvtColor(cv2.LUT(q,GL),cv2.COLOR_BGR2GRAY) for q in(a,b)]; fw=D.calc(g[0],g[1],None); bw=D.calc(g[1],g[0],None); hh,ww=g[0].shape; gx,gy=np.meshgrid(np.arange(ww,dtype=np.float32),np.arange(hh,dtype=np.float32)); A=cv2.remap(a,gx-u*fw[...,0],gy-u*fw[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(b,gx-(1-u)*bw[...,0],gy-(1-u)*bw[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(A,1-u,B,u,0)
PL={}; GL=(np.clip((np.arange(256)/255)**.5,0,1)*255).astype(np.uint8)
MP={}  # montage midtone trims, to keep the climb under the flashing limit
CALM={} # shot: (seconds-in-frames of smoothing, highlight ceiling). keeps a wall of fire from strobing
CM={}; CL=threading.Lock()
def raw3(s,k):
    p=f'frames/{s}/f_{k:04d}.png'; im=None if DRAFT else cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if im is None:
        if not DRAFT: raise SystemExit('missing '+p)
        im=pv(s,k)
    return im
def calm(x,s,k,look):
    "even out large, fast changes of light: compare each area with its own average over the nearby frames"
    sg,top=CALM[s]
    with CL:
        if s not in CM:
            n=edl.NEED[s]; A=np.stack([cv2.GaussianBlur(cv2.resize((np.clip(finish(cv2.resize(raw3(s,q),(480,201),interpolation=cv2.INTER_AREA),look,q),0,1)@np.array([.07,.72,.21],np.float32)),(96,40),interpolation=cv2.INTER_AREA),(0,0),1.6)**2.2 for q in range(1,n+1)]); t=np.arange(n); w=np.exp(-.5*((t[:,None]-t[None])/sg)**2); w/=w.sum(1,keepdims=True); B=np.tensordot(w,A,1); CM[s]=np.clip((B+.02)/(A+.02),.15,2.2)**(1/2.2)
    g=cv2.resize(CM[s][k-1].astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; x=np.clip(x*g,0,None); l=x.max(2,keepdims=True); kn=.55; y=np.where(l>kn,kn+(top-kn)*(1-np.exp(-(l-kn)/(top-kn))),l); return x*y/np.maximum(l,1e-4)
def frame(i):
    f0,e=[(a,b) for a,b in edl.T if a<=i][-1]; k,s,st,n,fi,fo,look=e; j=i-f0; climb=edl.MSTART-.01<=f0/24<edl.MEND-.01
    if k=='black': x=np.zeros((H,W,3),np.float32)
    elif k=='card': x=card(s,j,n)
    elif k=='title': x=title(j,n)
    elif k=='end': x=endcard(s,j,n)
    else:
        im=raw3(s,st+j)
        x=np.clip(finish(im,look,i),0,1)
        if s in CALM: x=calm(x,s,st+j,look)
        if climb: x=x**MP.get(s,1.)
    if fi and j<fi: x=x*(sm(j/fi)**1.2)
    if fo and n-1-j<fo: x=x*(sm((n-1-j)/fo)**1.2)
    if k=='shot' and not climb: x=words(x,s,j)
    if DRAFT and k=='shot': x=lay(x,'ROUGH PREVIEW','age',W-60,44,'r',.45)
    return (np.clip(grain(x,i),0,1)*255+.5).astype(np.uint8)
def small(i): return cv2.cvtColor(cv2.resize(frame(i),(192,80),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(float)/255
def flashes(L):
    L=L**2.2; d=np.diff(L,axis=0); f=((np.abs(d)>.10)&(np.minimum(L[1:],L[:-1])<.8)).mean((1,2))>.25; r=np.convolve(f,np.ones(24),'full')[:len(f)]; return int(r.max()),int(r.argmax()),f
if __name__=='__main__':
    c=sys.argv[1]
    if c=='still': cv2.imwrite(sys.argv[3],frame(int(sys.argv[2])))
    elif c=='flash':
        a,b=int(sys.argv[2]),int(sys.argv[3]); v=np.array([small(i) for i in range(a,b)]); m,k,f=flashes(v); print('max transitions/s',m,'near frame',a+k,[a+int(q)+1 for q in np.nonzero(f)[0]])
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; crf=os.environ.get('CRF','17'); sc=os.environ.get('SCALE'); vf=(f'scale={sc}:flags=lanczos:' if sc else 'scale=')+'out_color_matrix=bt709:out_range=tv'
        pr=subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','3','-preset','medium','-crf',crf,'-tune','film','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf',vf,out],stdin=subprocess.PIPE)
        title(0,132); [endcard(k_,20,100) for k_ in('E1','E2')] # build shared pictures once, before the workers start
        with ThreadPoolExecutor(3) as ex:
            for q in range(a,b,12):
                for y in ex.map(frame,range(q,min(b,q+12))): pr.stdin.write(y.tobytes())
        pr.stdin.close(); rc=pr.wait(); print(out,rc); sys.exit(rc)
