# instruments and helpers for the version 2 soundtrack (cut out of ad_audio.py, timed to v_edl)
import sys,v_edl
v_edl.MSTART=v_edl.MEND=0; v_edl.CUTS=[]; sys.modules["ad_edl"]=v_edl
from ad_synth import *
edl=v_edl; at=v_edl.at
def st(l,r): return np.stack([l,r],1)
NOTE={n:i for i,n in enumerate(('C','C#','D','D#','E','F','F#','G','G#','A','A#','B'))}
def F(s): return 440*2**((NOTE[s[:-1]]+12*(int(s[-1])+1)-69)/12)
def piano(f,d=4.5,v=.7):
    t=tt(d); o=[]
    for ch in(0,1):
        x=0
        for h in range(1,int(min(14,7000/f))+1):
            fh=f*h*math.sqrt(1+.00035*h*h); a=h**-1.25*math.exp(-h*(.30-.18*v)); k=(.55+.22*h)*(f/260)**.45
            for dt in(-.35,.28): x=x+a*np.sin(2*np.pi*(fh+dt*(1+.1*h)*(.8 if ch else 1))*t+R.uniform(0,.4))*np.exp(-t*k)
        o.append(x)
    s=st(*o)*np.minimum(1,t/.0025)[:,None]; s+=bp(nz(d),120,900)[:,None]*np.exp(-t*60)[:,None]*.10; return fade(s,0,.4)*.22
def strings(f,d,a=.9,rl=.9,br=1800,g=1):
    t=tt(d); o=[]
    for ch in(0,1):
        x=0
        for v in range(4):
            fq=f*2**(R.normal(0,5.5)/1200); vib=.0032*np.sin(2*np.pi*R.uniform(4.7,5.8)*t+R.uniform(0,6))*np.minimum(1,t/1.1); ph=2*np.pi*(fq*t+np.cumsum(vib)*fq/SR)+R.uniform(0,6)
            for h in range(1,int(min(15,br*2.2/f))+1): x=x+np.sin(ph*h)/h**1.15
        o.append(x)
    return fade(bp(st(*o),70,br),a,rl)*.055*g
def choir(f,d,a=1.1,rl=1.2,g=1): x=strings(f,d,a,rl,5200,1); return (bp(x,560,860)*1.9+bp(x,980,1260)*1.2+bp(x,2400,3000)*.7+bp(x,None,420)*.35)*g
def chord(names,t,d,ins,g,send=.45,**k):
    for n in names.split(): put(ins(F(n),d,**k),t,g,'music',0,send)
def pn(s,t,g=.8,v=.6,d=4.5): put(piano(F(s),d,v),t,g,'music',0,.6)
def stop(t,keep=0.,buses=('dry','verb','music','vo'),m=.006): # hard cut of everything at t
    for k in buses: i=int(t*SR); w=int(m*SR); bus[k][i-w:i]*=np.linspace(1,keep,w)[:,None]; bus[k][i:]*=keep
CUTV=[] # (time, how much reverb tail survives)
def shot9(t,g=1.,far=0.,pan=0):
    "a real 9 mm shot, its low thump, and the slap back off two rows of flats"
    x=rec('0437',0,2.8,db=-1,peak=True,fi=0,fo=.8); 
    if far: x=bp(x,None,2600-1500*far)
    put(x,t,.95*g,pan=pan,send=.5); put(boom(1.3,120,38,14),t,.50*g*(1-far)); 
    for d_,q,p in((.118,.34,-.6),(.171,.26,.65),(.33,.13,-.3),(.52,.07,.4)): put(bp(x,300,2600-900*d_),t+d_,q*g,pan=0,send=.3)
B1=raw('0830')[int(.78*SR):int(2.90*SR)]
def mbell(t,g=1.,far=0.,send=1.2):
    "the miner's bell: one real stroke, raised to a small signal bell, with its own partials carried on"
    k=np.arange(0,len(B1)-2,1.42); j=k.astype(int); u=(k-j)[:,None]; x=B1[j]*(1-u)+B1[j+1]*u; x=fade(x/np.abs(x).max(),0,.5); q=tt(6.5); y=sum(a*np.sin(2*np.pi*f*1.42*q+f)*np.exp(-q*z) for f,a,z in((359,.18,.55),(440.8,.42,.62),(769.2,.26,.9),(1168,.16,1.3),(1183.5,.10,1.35),(1594.5,.06,2.))); y=st(y,np.roll(y,90))*np.minimum(1,q/.02)[:,None]*.55
    if far: x=bp(x,None,2400-1500*far); y=bp(y,None,2400-1500*far)
    put(x,t,.34*g,'dry',0,send); put(y,t,.30*g,'dry',0,send)
def thump(t,g=1.,soft=0.): # the compression: weight going into a chest, heard close
    d=.42; q=tt(d); x=np.sin(2*np.pi*(46*q+2.2*(1-np.exp(-22*q))))*np.exp(-q*11)*1.05+bp(nz(d),90,620)*np.exp(-q*34)*.55*(1-soft)+bp(nz(d),1400,4200)*np.exp(-q*60)*.05*(1-soft); put(np.tanh(1.5*x)*.8,t,g,send=.10)
P0=.25*60/110; BT=60/110
def cpr(t0,d,first=1,g=1.,soft=0.): # pushes inside a shot, from the same formula that moves the hands
    k=0
    while True:
        t=(P0+k*BT)-(first-1)/24
        if t>=d-.02: break
        if t>=-.01: thump(t0+t,g,soft)
        k+=1
def bed(i,a,t,d,db,**k): put(rec(i,a,d,db=db,fi=k.pop('fi',.4),fo=k.pop('fo',.5),**{q:v for q,v in k.items() if q in('rate','lo','hi')}),t,1.,'dry',k.get('pan',0),k.get('send',0))
