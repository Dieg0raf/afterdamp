import numpy as np,soundfile as sf,json,math
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
import f2_edl as edl
from f2_edl import at,blk,ENDC,MSTART,MEND,CUTS
SR=48000; N=int(edl.TOTAL/24*SR); R=np.random.default_rng(1)
bus={k:np.zeros((N+SR*12,2),np.float32) for k in('dry','verb','music','vo')}
def tt(d): return np.arange(int(d*SR))/SR
def bp(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'bandpass',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'highpass',fs=SR,output='sos')
    else: s=butter(o,hi,'lowpass',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def nz(d): return R.standard_normal(int(d*SR))
def put(x,t,g=1,b='dry',pan=0,send=0):
    i=int(t*SR); x=np.asarray(x,np.float32)
    if x.ndim==1: a=(pan+1)*math.pi/4; x=np.stack([x*math.cos(a),x*math.sin(a)],1)*1.2
    if i<0: x=x[-i:]; i=0
    x=x[:len(bus[b])-i]; bus[b][i:i+len(x)]+=x*g
    if send: bus['verb'][i:i+len(x)]+=x*g*send
def fade(x,a,b):
    n=len(x); e=np.ones(n); a=int(a*SR); b=int(b*SR)
    if a: e[:a]=np.linspace(0,1,a)**1.5
    if b: e[-b:]*=np.linspace(1,0,b)**1.5
    return x*(e if x.ndim==1 else e[:,None])
def slow(d,lo,hi,rate): # smooth random LFO
    k=int(d*rate)+4; p=R.uniform(lo,hi,k); return np.interp(np.arange(int(d*SR))/SR*rate,np.arange(k),p)
# ---- instruments
def drone(d,f=36.71,b=1.0):
    t=tt(d); x=0
    for h,a in((1,1),(2,.55),(3,.28),(4,.16),(5,.10),(7,.05)):
        for dt in(-.23,.0,.31): x=x+a*np.sin(2*np.pi*(f*h+dt*h*.5)*t+R.uniform(0,6))
    return np.stack([x*slow(d,.6,1,.6),x*slow(d,.6,1,.7)],1)*.12*b
def saw(f,t,nh=30): 
    x=0
    for h in range(1,nh+1):
        if f*h>9000: break
        x=x+np.sin(2*np.pi*f*h*t+h*.3)/h
    return x
def braam(d=4.5,f=36.71,br=1.0):
    t=tt(d); x=0; y=0
    for m,a in((1,1),(1.5,.45),(2,.8),(3,.35),(4,.22)):
        x=x+a*saw(f*m*1.003,t,40); y=y+a*saw(f*m*.997,t,40)
    e=np.minimum(1,t/.035)*np.exp(-t*.75); s=np.stack([x,y],1); lo=bp(s,None,240); hi=bp(s,240,2200)
    o=np.tanh((lo*1.1+hi*np.exp(-t*2.2)[:,None]*1.5*br)*.8)*e[:,None]; return fade(o,0,.8)*.8
def boom(d=3.2,f0=95,f1=27,k=9):
    t=tt(d); ph=2*np.pi*(f1*t+(f0-f1)/k*(1-np.exp(-k*t))); return np.tanh(1.6*np.sin(ph)*np.exp(-t*1.55))*.95+bp(nz(d),60,900)*np.exp(-t*22)*.5
def tom(f=70,d=1.1):
    t=tt(d); return np.tanh(1.5*np.sin(2*np.pi*(f*t+f*.7/18*(1-np.exp(-18*t))))*np.exp(-t*5.5))+bp(nz(d),150,2600)*np.exp(-t*45)*.55
def tick(f=2600,d=.09): t=tt(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*110)+bp(nz(d),2500,9000)*np.exp(-t*190)*.7)
def bell(f,d=5):
    t=tt(d); x=0
    for h,a,k in((1,1,.8),(2.001,.42,1.2),(3.004,.20,1.9),(4.01,.10,2.8),(5.43,.05,4.5)): x=x+a*np.sin(2*np.pi*f*h*t)*np.exp(-t*k)
    return x*np.minimum(1,t/.004)*.35+bp(nz(d),300,2000)*np.exp(-t*70)*.02
def riser(d,lo=200,hi=7000,p=2.4):
    n=nz(d); t=np.linspace(0,1,len(n)); out=np.zeros(len(n)); B=24; seg=len(n)//B
    for i in range(B):
        c=lo*(hi/lo)**((i+.5)/B); y=bp(n,c*.6,min(c*1.5,20000)); w=np.clip(1-np.abs(t*B-(i+.5)),0,1); out+=y*w
    tone=np.sin(2*np.pi*np.cumsum(55*2**(t*3.0))/SR)*.25+np.sin(2*np.pi*np.cumsum(82.4*2**(t*3.0))/SR)*.18
    return (out*1.3+tone)*t**p
def thunk(g=1): d=.9; t=tt(d); return (np.sin(2*np.pi*(52*t+3*(1-np.exp(-25*t))))*np.exp(-t*9)+bp(nz(d),200,3500)*np.exp(-t*60)*.8+np.sin(2*np.pi*340*t)*np.exp(-t*28)*.18)*g
def hum(d,f=60): t=tt(d); return sum(a*np.sin(2*np.pi*f*h*t+h) for h,a in((1,.5),(2,1),(3,.3),(4,.45),(6,.25),(8,.12),(12,.05)))*.3
def key(big=False):
    d=.11; t=tt(d); f=R.uniform(.9,1.12); return bp(nz(d),900*f,5200*f)*np.exp(-t*95)*.9+np.sin(2*np.pi*210*f*t)*np.exp(-t*75)*.5+np.concatenate([np.zeros(int(.055*SR)),bp(nz(d),1500,7000)[:int(.055*SR)]*np.exp(-t[:int(.055*SR)]*180)*.35])[:len(t)]
def blip(f=1180): d=.05; t=tt(d); return (np.sign(np.sin(2*np.pi*f*t))*.35+np.sin(2*np.pi*f*t))*np.exp(-t*55)
# ---- voices
def load(n):
    x,sr=sf.read(f'vo2/{n}.wav'); x=resample_poly(x,2,1); m=np.abs(x)>.01; i=np.argmax(m); j=len(x)-np.argmax(m[::-1]); x=x[max(0,i-400):j+2400]; return x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.12
def radio(n,t,g=1,far=False):
    x=load(n); x=bp(bp(x,380,None,3),None,2900 if not far else 2300,3); x=np.tanh(x*7)*.17; d=len(x)/SR+.42; bed=bp(nz(d),500,3000)*.012*(1+.6*slow(d,-1,1,9)); bed[int(.16*SR):int(.16*SR)+len(x)]+=x*(1-.25*(slow(len(x)/SR+.01,0,1,14)[:len(x)]>.93))
    sq=bp(nz(.05),700,3200)*np.exp(-tt(.05)*30)*.10; bed[:len(sq)]+=sq; tail=bp(nz(.13),500,3200)*np.exp(-tt(.13)*16)*.10; bed[-len(tail):]+=tail
    put(bed,t-.16,g*1.15,'vo',0,.10); return len(x)/SR
def ai(n,t,g=1,verb=.35):
    x=load(n); x=bp(x,70,None); L=len(x); q=np.arange(0,L,.5**(3/12)); lowv=np.interp(np.arange(L)*.8409,np.arange(L),x) # 3 semitones down, stretched
    y=x+bp(x,None,180)*.6; st=np.stack([y+.30*np.roll(x,int(.013*SR)),y+.30*np.roll(x,int(.019*SR))],1)
    put(st,t,g,'vo',0,verb); put(bp(lowv,None,900),t,g*.28,'vo',0,verb*1.2)
    rev=fftconvolve(x[::-1],np.exp(-tt(1.0)*5)*R.standard_normal(SR))[:L+SR][::-1]*.012; put(bp(rev,300,5000),t-1.0,g*.5,'verb'); return L/SR
def wet_w(n,t,g): x=bp(load(n),140,9000); put(x,t,g,'vo',.0,.22)
