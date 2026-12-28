# picture edit: conform, grade, titles, grain -> ffmpeg
import cv2,numpy as np,sys,os,subprocess,math
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg,f2_edl as edl
FF=imageio_ffmpeg.get_ffmpeg_exe(); W,H=1920,804
X,Y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); VIG=(1-.20*np.clip(X**2*.75+Y**2*.45,0,1.4)**1.3)[...,None]
GR=[]
rg=np.random.default_rng(3)
for i in range(12):
    n=rg.standard_normal((H//1,W//1)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.85); GR.append((n/n.std())[...,None])
DIN='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'; AV='/System/Library/Fonts/Avenir Next.ttc'
def tracked(d,cx,y,s,font,tr,fill):
    w=sum(d.textlength(c,font=font)+tr for c in s)-tr; x=cx-w/2
    for c in s: d.text((x,y),c,font=font,fill=fill,anchor='ls'); x+=d.textlength(c,font=font)+tr
    return w
def cardimg(s,size=64,tr=22,y=H/2+22):
    im=Image.new('L',(W*2,H*2),0); tracked(ImageDraw.Draw(im),W,y*2,s,ImageFont.truetype(DIN,size*2),tr*2,255); return np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
CARDS={}
def card(s,f,n):
    if s not in CARDS: CARDS[s]=cardimg(s)
    u=f/n; z=1+.035*u; M=np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]); a=cv2.warpAffine(CARDS[s],M,(W,H),flags=cv2.INTER_CUBIC)
    env=min(1,f/9)*min(1,(n-1-f)/7); fl=1
    g=cv2.GaussianBlur(a,(0,0),16)*.55+cv2.GaussianBlur(a,(0,0),50)*.5
    # each line of light is cold white with the machine's amber leaking in
    return (a[...,None]*np.array([.80,.88,.92],np.float32)+g[...,None]*np.array([.10,.30,.62],np.float32)*.55)*max(0,env)*fl
END=None
def endcard(f,n):
    global END
    if END is None:
        im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); tracked(d,W,H*2*.43,'AFTER YOU',ImageFont.truetype(DIN,150),50,235); tracked(d,W,H*2*.545,'THE ENDING IS NOT WRITTEN YET',ImageFont.truetype(DIN,58),24,185)
        f1=ImageFont.truetype(DIN,31)
        for i,l in enumerate(['WRITTEN, DIRECTED, RENDERED AND SCORED IN CODE BY CLAUDE','PATH-TRACED IN BLENDER CYCLES    CITY LIGHTS, STAR MAP, ROVER AND SPACESUIT DATA FROM NASA (NO ENDORSEMENT IMPLIED)','PLANET MAPS: SOLAR SYSTEM SCOPE (CC BY 4.0)    PROPS, SKIES AND SURFACES: POLY HAVEN (CC0)    VOICES: KOKORO','A CONCEPT TRAILER FOR A FILM THAT DOES NOT EXIST']): tracked(d,W,H*2*(.775+i*.040),l,f1,6,112)
        END=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
    e=min(1,max(0,(f-6)/22))*min(1,max(0,(n-1-f)/22)); g=cv2.GaussianBlur(END,(0,0),22)*.4
    return (END[...,None]*np.array([.80,.88,.95],np.float32)+g[...,None]*np.array([.10,.30,.62],np.float32))*e
TM=None
def sm(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def title(f,n):
    "sunrise over a dark world, with the title standing in front of the light"
    global TM
    w,h=W//2,H//2; t=f/24
    if TM is None:
        S=3; im=Image.new('L',(W*S,H*S),0); tracked(ImageDraw.Draw(im),W*S/2,H*S*.600,'AFTER YOU',ImageFont.truetype(DIN,238*S),64*S,255); m=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
        r=np.random.default_rng(5); st=np.zeros((H,W),np.float32); q=r.integers(0,H*W,900); st.flat[q]=r.random(900)**5*1.5; st=cv2.GaussianBlur(st,(0,0),.75)*3; TM=(m,st)
    m0,st=TM; z=1+.045*f/n; A=np.float32([[z,0,W/2*(1-z)],[0,z,H*.52*(1-z)]]); m=cv2.warpAffine(m0,A,(W,H),flags=cv2.INTER_CUBIC); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); lim=H*.640+((xx-W/2)**2)/(2*4300); land=np.clip((yy-lim)/1.5,0,1)
    hit=math.exp(-t*1.5)*min(1,(f+1)/2); up=sm((t-1.5)/2.6); out=sm((n-1-f)/30); sy=H*.640+34-78*up; sx=W/2; d2=((xx-sx)**2+((yy-sy)*1.25)**2); core=np.exp(-d2/(2*15**2))*9*up; glow=np.exp(-np.sqrt(d2)/150)*(1.0*up+.35*hit)+np.exp(-(np.sqrt((xx-sx)**2+((yy-sy)*2.1)**2)/900)**1.6)*(.62*up+.62*hit)
    alt=np.maximum(lim-yy,0); air=np.exp(-alt/9)*np.exp(-((xx-sx)/760)**2)*(1.6*up+1.0*hit); air2=np.exp(-alt/34)*np.exp(-((xx-sx)/620)**2)*(.55*up+.4*hit)
    warm=np.array([.42,.72,1.],np.float32); amb=np.array([.10,.38,1.],np.float32); blu=np.array([1.,.62,.34],np.float32)
    L=core[...,None]*np.array([.86,.95,1.],np.float32)+glow[...,None]*amb*1.05+(glow**2)[...,None]*warm*.8+air[...,None]*(warm*.8+blu*.2)+air2[...,None]*(blu*.55+amb*.45)+st[...,None]*(1-.8*up)*.7
    L*=(1-land)[...,None]; vis=L*(1-m)[...,None]; s=cv2.resize(vis,(w,h),interpolation=cv2.INTER_AREA); s=np.minimum(s,3.); cx,cy=sx/2,sy/2; q=s.copy()
    for k in range(7): zz=1+.0065*2**k; B=np.float32([[zz,0,cx*(1-zz)],[0,zz,cy*(1-zz)]]); q=.5*q+.5*cv2.warpAffine(q,B,(w,h),flags=cv2.INTER_LINEAR)
    rays=cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR); b=cv2.resize(cv2.GaussianBlur(s,(0,0),16),(W,H)); x=vis+(rays*.62+b*.22)*(1-.86*m)[...,None]
    rim=np.clip(m-cv2.erode(m,np.ones((3,3))),0,1); x+=rim[...,None]*np.array([.35,.62,.95],np.float32)*(.95*up+.9*hit)*np.exp(-((xx-sx)/1500)**2)[...,None]; return (1-np.exp(-x*1.15))*out
def grade(x,name):
    "x: BGR 0..1 display-referred"
    l=(x@np.array([.07,.72,.21],np.float32))[...,None]
    sh=np.clip(1-l*2.6,0,1); x=x+sh*np.array([.010,.004,-.002],np.float32)*np.clip(l*14,0,1)
    x=l+(x-l)*1.16; hi=np.clip((l-.35)*1.6,0,1); x=x*(1+hi*np.array([-.10,-.015,.02],np.float32))
    warm=np.clip(x[...,2:3]-x[...,0:1],0,1); x=x*(1+warm*np.array([-.12,-.10,.05],np.float32))
    x=np.clip(x,0,1); return x*(1-.10)+.10*(x*x*(3-2*x))
GAIN=dict(gal=.95)
MG=dict(t3b=.9); MP=dict(t3b=1.15) # keeps montage flashes under 6 a second
def frame(i):
    f0,e=[(a,b) for a,b in edl.T if a<=i][-1]; k,s,st,n,fi,fo=e; j=i-f0
    if k=='black': x=np.zeros((H,W,3),np.float32)
    elif k=='card': x=card(s,j,n)
    elif k=='title': x=title(j,n)
    elif k=='end': x=endcard(j,n)
    else:
        p=f'frames/{s}/f_{st+j:04d}.png'; im=cv2.imread(p,cv2.IMREAD_UNCHANGED)
        if im is None:
            if not DRAFT: raise SystemExit('missing '+p)
            q=[f'stills/{z}' for z in sorted(os.listdir('stills')) if z.startswith(s+'_')]; im=cv2.imread(q[-1],cv2.IMREAD_UNCHANGED) if q else np.zeros((604,1440,3),np.uint16)
        x=im.astype(np.float32)/(65535 if im.dtype==np.uint16 else 255); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(x,(0,0),1.3); x=np.clip(x+(x-b)*.45,0,1)
        g=GAIN.get(s,1)
        if edl.MSTART-.01<=f0/24<edl.MEND: g=MG.get(s,1)
        if edl.MSTART-.01<=f0/24<edl.MEND: x=x**MP.get(s,1) # midtones down, highlights kept
        x=np.clip(x*g,0,1); x=grade(x,s); h=cv2.GaussianBlur(np.clip(x-.62,0,1),(0,0),9); x=x+h*np.array([.05,.16,.40],np.float32) # halation
        x=x*VIG
    if fi and j<fi: x=x*(sm(j/fi)**1.2)
    if fo and n-1-j<fo: x=x*(sm((n-1-j)/fo)**1.2)
    l=x.mean(2,keepdims=True); x=x+GR[(i*5)%12][::(1 if i%2 else -1),::(1 if (i//2)%2 else -1)]*(.0045+.021*np.sqrt(np.clip(l,0,1))*(1-l*.6))
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def flashes(L):
    L=L**2.2; d=np.diff(L,axis=0); f=((np.abs(d)>.10)&(np.minimum(L[1:],L[:-1])<.8)).mean((1,2))>.25; r=np.convolve(f,np.ones(24),'full')[:len(f)]; return int(r.max()),int(r.argmax())
if __name__=='__main__':
    DRAFT=False
    if sys.argv[1]=='flash':
        a,b=int(sys.argv[2]),int(sys.argv[3])
        with ThreadPoolExecutor(8) as ex: v=np.array(list(ex.map(lambda i:cv2.cvtColor(cv2.resize(frame(i),(192,80),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(float)/255,range(a,b))))
        m,k=flashes(v); print('max transitions/s',m,'near frame',a+k)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        pr=subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-threads','3','-preset','medium','-crf','17','-tune','film','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',out],stdin=subprocess.PIPE)
        with ThreadPoolExecutor(2) as ex:
            for c in range(a,b,16):
                for y in ex.map(frame,range(c,min(b,c+16))): pr.stdin.write(y.tobytes())
        pr.stdin.close(); print(out,pr.wait())
else: DRAFT=True
