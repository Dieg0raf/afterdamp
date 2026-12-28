# AFTERDAMP: the whole soundtrack, built from the shot list. python ad_audio.py -> ad_mix.wav
from ad_synth import *
import ad_synth as Y
A=lambda n,k=0:at(n,k)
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
a1,s1,s2,s3,s4,s5,s6,k1,k2,k3,k4,k5,f0,f1,p1,h1,h2,b1,m1,m2,m3,m4,c1,c3,c4,d1,d2,r1,y1,y2,ti,E1,E2=[A(n) for n in 'a1 s1 s2 s3 s4 s5 s6 k1 k2 k3 k4 k5 f0 f1 p1 h1 h2 b1 m1 m2 m3 m4 c1 c3 c4 d1 d2 r1 y1 y2 AFTERDAMP E1 E2'.split()]; END=edl.TOTAL/24
# ======== 0:00 the word
bed('0147',20,.2,9.2,-37,hi=500,fi=2.,fo=1.); put(fade(drone(9.3,36.71,.9),3.,.8),.4,.40,'music'); mbell(1.52,1.0)
bed('1103',2.,4.1,4.6,-33,lo=120,hi=2600,fi=.6,fo=.6,send=.5); [put(tick(R.uniform(900,1500),.12)*.5,t,.12,pan=p,send=2.) for t,p in((4.9,-.4),(6.3,.5),(7.9,-.1))]; chord('D2 A2',4.2,5.6,strings,.42,a=2.2,rl=1.,br=700); pn('D4',4.7,.42,.4); pn('F4',5.9,.36,.4); pn('E4',7.1,.38,.4)
# ======== 0:09 the city from the air, then Sycamore
put(boom(3.2,70,27,7),a1,.40,send=.5); bed('0110',4,a1,6.6,-34,fi=1.2,fo=.6); bed('0123',1,a1,6.2,-36,hi=900,fi=1.5,fo=.8); bed('2731',44,a1+1.6,4.6,-41,lo=300,hi=1500,fi=1.5,fo=1.4,send=1.2); chord('D2 A2 D3',a1,7.,strings,.50,a=2.5,rl=1.5,br=900); chord('F3 A3',a1+2.2,5.,strings,.34,a=2.4,rl=1.6,br=1300); pn('A4',a1+1.1,.42,.45); pn('F4',a1+2.3,.36,.4); pn('E4',a1+3.5,.4,.4); pn('D4',a1+4.7,.34,.4)
bed('1020',1,s1-.4,s3-s1+.9,-37,fi=.8,fo=.2); bed('0110',22,s1-.3,s3-s1+.6,-35,fi=.5,fo=.2); bed('0557',2,s1,s3-s1,-30,rate=.62,hi=420,fi=2.5,fo=.1); d=s3-s1; e_=rec('0291',2.4,d,rate=.45,hi=700,db=-27,fi=3.,fo=.05)*np.linspace(.25,1,int(d*SR))[:,None]**1.5; put(e_,s1,1.); put(fade(drone(d+.5,32.7,1.),3.,.05),s1,.42,'music')
bed('0916',12,s1+1.2,2.2,-42,hi=1600,send=1.4); bed('0684',30,s2+.1,3.3,-41,lo=200,hi=1400,send=.5); put(rec('0049',.08,.5,db=-13,peak=True),s2+.90,.9,send=.2); put(riser(3.2,90,2600,2.2),s2+.3,.10,'music',0,.3); chord('D3 D#3',s2,3.5,strings,.36,a=2.6,rl=.03,br=1500)
stop(s3-.02,.35,('music',))
# ---- the shooting: flashes at frames 16 24 31 45
for q,g,p in((16,1.,-.12),(24,.94,.05),(31,1.,-.05),(45,.97,.1)): shot9(s3+(q-1)/24,g,0,p)
bed('3391',94.2,s3+.78,3.6,-22,lo=350,hi=5200,fi=.12,fo=.4,send=.5); bed('0237',.1,s3+.95,2.6,-27,lo=500,hi=5000,fi=.05,fo=.6,rate=.92,send=.7); bed('1318',3,s3+.7,3.4,-24,rate=1.18,lo=120,fi=.1,fo=.1,send=.2); put(rec('1808',0,.3,db=-10,peak=True,hi=900),s3+1.50,.6,send=.3); put(fade(drone(6.2,34.65,1.2),.05,2.),s3+.62,.5,'music')
bed('1318',8,s4,2.05,-17,rate=1.12,lo=60,fi=.02,fo=.05,send=.15); bed('1345',1.,s4,2.3,-24,lo=200,hi=3600,fi=.02,fo=.4); bed('3391',97.,s4,2.3,-29,hi=1100,fi=.02,fo=.8,send=.6)
put(fade(rec('1388',1,8.6,db=-37,lo=2000),.7,4.5),s3+1.9,1.) ; [put(rec('1355',0,.9,db=q,peak=True,lo=300),s5+t,1.,pan=p,send=.45) for t,q,p in((.06,-7,-.2),(.34,-11,.25),(.62,-15,.0))]
bed('1020',9,s5+.8,k1-s5-.6,-37,fi=2.2,fo=.6); bed('0110',40,s5+.6,k1-s5-.5,-36,fi=1.5,fo=.6); bed('2731',30,s5+1.4,9.,-30,lo=250,hi=2200,fi=3.6,fo=1.,send=.8); bed('0916',60,s6+.6,3.,-39,hi=1500,send=1.2); chord('D2 A2',s5+.6,9.2,strings,.42,a=2.5,rl=1.6,br=800)
for q,s in((.9,'D4'),(2.1,'F4'),(3.3,'E4'),(5.7,'A3'),(7.5,'D4')): pn(s,s5+q,.40,.45)
# ======== 0:40 schools. the one warm thing, then nothing
mbell(k1+.12,.55,.5); bed('0021',3,k1-.3,k2-k1+.4,-23,fi=.8,fo=.12,lo=120,send=.35); bed('3515',12,k1-.2,k2-k1+.3,-27,rate=.95,fi=.5,fo=.1,send=.4); bed('0236',0,k1+1.5,3.4,-28,rate=.9,fi=.1,fo=.8,send=.6); put(rec('1017',3.62,.62,db=-19,peak=True,hi=5000),k1+.55,1.,pan=.35,send=1.)
chord('A#2 F3',k1,5.6,strings,.55,a=.8,rl=.5,br=1500); chord('D4 F4 A#4',k1,5.6,strings,.38,a=.9,rl=.5,br=2800); chord('C3 G3 E4 G4 C5',k2,3.45,strings,.42,a=.2,rl=.05,br=3600); chord('D4 F4',k1+.5,5.,choir,.30,a=1.2,rl=.4); [pn(s,k1+q,.55,.75) for q,s in((.2,'F4'),(1.3,'A#4'),(2.4,'D5'),(3.5,'C5'),(4.6,'A#4'))]
for i in range(int((k3-k1)/BT)+1): # drum line, on the same count as the hands later
    t=k1+i*BT; g=.5 if t<k2 else .95
    if t>k3-.05: break
    put(tom(62 if i%2==0 else 88,.6),t,.34*g,send=.5); [put(bp(nz(.09),900,7000)*np.exp(-tt(.09)*46),t+q*BT/4,.085*g*(1.4 if q==0 else .8),pan=.25*(-1)**q,send=.5) for q in((0,1,2,3) if i%4==3 else (0,2))]
bed('0021',11,k2,k3-k2,-16.5,fi=.03,fo=.01,lo=90,send=.7); bed('0237',0,k2+.15,3.2,-22,lo=250,fi=.05,fo=.05,send=.8); bed('0236',0,k2+.9,2.5,-22,fi=.05,fo=.02,send=.8); [put(rec('0938',a,.5,db=-17,peak=True),k2+t,1.,pan=p,send=.9) for a,t,p in((.3,.4,.3),(1.8,1.6,-.4),(4.95,2.4,.1))]; put(rec('1017',7.6,.5,db=-15,peak=True),k2+2.7,1.,send=1.)
stop(k3-.004); CUTV.append((k3-.004,.02))
bed('0147',34,k3+.9,k4-k3-.9,-43,hi=700,fi=2.,fo=.05); put(fade(hum(k4-k3-.35,60),1.2,.02),k3+.35,.011); pn('D4',k3+2.2,.40,.35,6); pn('A3',k3+4.4,.30,.3,6)
# ---- hands on a chest
cpr(k4,k5-k4,1,.95); bed('1103',8.,k4,3.0,-24,lo=150,hi=4000,fi=.05,fo=.02); bed('0110',10,k4,3.,-37,fi=.05,fo=.02); bed('2731',50,k4,3.,-31,lo=250,hi=1800,fi=.3,fo=.02,send=.8); put(fade(drone(3.,36.71,1.),.3,.02),k4,.36,'music')
cpr(k5,f0-k5,1,.75,.35); bed('0684',50,k5,6.,-35,lo=200,hi=3000,fi=.06,fo=.02,send=.4); bed('1103',14,k5,6.,-29,lo=150,hi=3600,fi=.05,fo=.02); chord('A#2 F3 D4',k5,6.1,strings,.32,a=1.2,rl=.05,br=1600); [pn(s,k5+q*BT+P0,.42,.5) for q,s in((0,'F4'),(2,'D4'),(4,'A#3'),(6,'C4'),(8,'D4'))]
# ======== 1:04 the road opens
for k in('dry','music'): pass
stop(f0-.01,.0,('dry','music')); CUTV.append((f0-.01,.3))
put(rec('1299',3.55,.7,db=-3,peak=True,rate=.6),f0+.02,.9,send=.5); put(boom(3.5,80,24,6),f0+.34,.9,send=.5); bed('3113',.9,f0+.2,4.4,-17,rate=.7,hi=900,fi=.3,fo=.3,send=.3); bed('1022',11.6,f0+.35,7.,-22,rate=.72,fi=.1,fo=.5,send=.4); [put(rec('1022',a,.8,db=-8,peak=True,rate=r_),f0+t,.8,pan=p,send=.5) for a,t,p,r_ in((1.68,.8,.4,.6),(13.2,1.35,-.4,.55),(18.58,2.0,.2,.5),(16.5,2.75,-.3,.5),(18.58,3.6,.4,.42),(24.95,4.7,-.2,.5))]
put(fade(bp(np.stack([nz(6.6),nz(6.6)],1),24,95),.3,.6),f0,.42); put(riser(2.4,120,5200,2.),f0+.1,.26,'music'); put(rec('1808',0,.3,rate=.45,db=-2,peak=True),f1,.8,send=.6); put(boom(4.2,95,23,5),f1,.95,send=.5); put(braam(4.4,36.71,.8),f1,.42,'music',0,.5)
q=tt(4.); put(fade(bp(st(nz(4.),nz(4.)),150,2400)*slow(4.,.4,1,1.2)[:,None]*np.linspace(.3,1,len(q))[:,None],.5,.03),f1,.13,send=.3); f_=300*2**(-q/2.2); put(fade(np.sin(2*np.pi*np.cumsum(f_)/SR)*.5+np.sin(2*np.pi*np.cumsum(f_*1.503)/SR)*.3,.2,.05),f1,.055,'music',0,.6)
stop(p1-.004,.05); CUTV.append((p1-.004,.15))
# ======== 1:11 what was said, what was lost, what was claimed
mbell(p1+.05,.5,.35); put(boom(2.4,70,30,9),p1,.42,send=.4); put(fade(drone(h1-p1,34.65,1.),1.,.4),p1,.46,'music'); r=np.random.default_rng(3); k_=54
for i in range(k_): t=(8+(i/k_)**.75*92)/24; put(rec('1112',0,1.2,db=-21-5*(i%3),peak=True,rate=(1.,1.12,.94,1.05)[i%4],fo=.6),p1+t,.72,pan=r.uniform(-.8,.8),send=.35); put(bp(nz(.05),120,500)*np.exp(-tt(.05)*60),p1+t,.20,pan=r.uniform(-.6,.6))
chord('C#3 D3',p1,6.,strings,.36,a=2.5,rl=.3,br=1300); chord('G#3 A3',p1+2.4,3.6,strings,.30,a=2.2,rl=.1,br=2000); put(riser(3.,200,4200,2.4),h1-3.05,.12,'music')
mbell(h1+.1,.42,.6); bed('0147',52,h1,4.7,-31,lo=90,hi=2600,fi=.3,fo=.3); bed('0616',40.,h1+.5,3.8,-33,rate=.8,lo=250,fi=.2,fo=.4,send=.4); bed('0222',30,h1,4.5,-43,fi=.6,fo=.3); [pn(s,h1+q,.44,.45) for q,s in((.3,'D4'),(1.5,'F4'),(2.7,'E4'))]; chord('D2 A2',h1,4.8,strings,.40,a=.8,rl=.4,br=700)
[put(rec('0095',7.92+q*.0,.42,db=-3-q,peak=True),h2+t,.85,pan=-.25,send=.45) for q,t in((0,.12),(1,.42),(0,.72),(0,2.55),(1,2.80),(0,3.05))]; bed('0916',160,h2+.9,4.4,-27,lo=200,hi=2600,fi=.2,fo=.3,pan=.3,send=.5); bed('0514',.3,h2+.3,5.,-31,hi=1500,fi=.2,fo=.3,rate=.95,send=.3); bed('0861',16,h2,5.5,-30,hi=600,fi=1.,fo=.4); put(fade(drone(5.5,36.71,1.),.4,.3),h2,.44,'music'); chord('D3 D#3 A3',h2+.4,5.,strings,.32,a=2.4,rl=.3,br=1500)
# ---- the river, 1980 to 2017
mbell(b1+.2,.55,.55); bed('0123',20,b1-.2,8.2,-29,hi=1800,fi=1.2,fo=.8,send=.3); bed('0265',10,b1-.2,8.3,-29,fi=1.2,fo=.8); bed('2573',40,b1+.8,6.5,-39,fi=.8,fo=1.,send=.9); chord('D2 A2',b1,8.4,strings,.46,a=1.6,rl=1.2,br=800); chord('D3 F3 A3',b1+1.2,7.,strings,.30,a=2.5,rl=1.4,br=1300)
def sm(u): u=min(1,max(0,u)); return u*u*(3-2*u)
y=None
for fr in range(0,175): # one click for every year that passes
    v=int(round(37*sm((fr-58)/62)))
    if y is not None and v!=y: put(tick(1500,.07),b1+(12+fr)/24,.17,pan=.1*(-1)**v,send=.35); put(tom(84,.25),b1+(12+fr)/24,.05)
    y=v
put(thunk(1.),b1+(12+122)/24,.42,send=.8); put(thunk(1.),b1+(12+140)/24,.34,send=.8); [pn(s,b1+q,.42,.45) for q,s in((.5,'A4'),(1.8,'F4'),(5.6,'D4'),(6.4,'A3'))]
# ======== 1:35 24 July 1876
stop(m1-.01,.25,('dry','music')); mbell(m1+.06,1.,0.); bed('0616',12,m1+.2,3.2,-41,rate=.5,hi=900,send=1.); [put(rec('1022',1.70,.35,db=-22,peak=True,rate=1.3,lo=200),m1+t,1.,pan=.5,send=1.6) for t in(.55,1.25,1.95,2.62)]; bed('1103',4,m1,3.5,-31,lo=140,hi=3000,fi=.3,fo=.05,send=.3); put(fade(drone(3.6,32.7,1.),1.,.03),m1,.40,'music'); q=tt(1.9); put(bp(st(nz(1.9),nz(1.9)),180,1500)*(q/1.9)[:,None]**2.2,m1+1.6,.20,send=.5); put(riser(1.9,60,1800,2.),m1+1.6,.20,'music')
stop(m2-.01,.1,('dry','music')); put(rec('1023',0,4.4,db=-1,peak=True,rate=.7,fo=1.),m2,.9,send=.6); put(boom(4.5,100,22,4.5),m2,1.,send=.5); bed('0987',2.6,m2,4.,-13,rate=.42,lo=30,hi=2600,fi=.05,fo=.02,send=.35); d=4.; put(fade(bp(st(nz(d),nz(d)),35,420)*np.linspace(.25,1,int(d*SR))[:,None]**1.3,.1,.01),m2,.60); put(fade(bp(st(nz(d),nz(d)),500,4200)*np.linspace(.05,1,int(d*SR))[:,None]**2.4,.1,.01),m2,.16); bed('1318',20,m2,3.8,-21,rate=1.25,hi=2200,fi=.05,fo=.1,send=.6); bed('1345',2,m2+.2,3.6,-26,lo=200,hi=3000,fi=.05,fo=.05,send=.5); put(braam(4.1,34.65,1.),m2,.40,'music',0,.3)
[put(rec('1299',3.55,.6,db=-6,peak=True,rate=rr),m2+t,.8,pan=p,send=.5) for t,p,rr in((1.1,.5,.7),(2.1,-.5,.55),(3.0,.3,.6))]
stop(m3-.004); CUTV.append((m3-.004,.05))
put(boom(2.8,60,24,7),m3,.55,send=.3); put(fade(rec('1388',4,3.2,db=-39,lo=2500),.02,2.6),m3+.05,1.); bed('1022',2.2,m3+.3,4.6,-39,rate=.8,lo=300,fi=.4,fo=1.5,send=.8); [put(rec('1022',1.70,.6,db=-20-3*i,peak=True,rate=.7),m3+t,1.,pan=p,send=1.) for i,(t,p) in enumerate(((.7,-.4),(1.9,.5),(3.4,-.1)))]; bed('2855',4,m3+.4,5.6,-46,hi=1600,fi=.8,fo=.5)
for i,s in enumerate(('D4','F4','E4','A3')): pn(s,m3+.9+i*1.2,.42,.35,6)
chord('D2 A2',m3+1.,5.2,strings,.30,a=2.2,rl=1.4,br=500); q=tt(.5); put(bp(nz(.5),200,1600)*np.exp(-q*9)*np.minimum(1,q/.05),m3+5.75,.05,send=.6) # the flame goes out
bed('0908',10,m4-.3,3.8,-32,fi=.4,fo=.3); bed('1854',4,m4+.4,3.,-38,send=.4); bed('0684',70,m4,3.6,-43,lo=200,hi=1600,fi=.5,fo=.4); chord('D3 A3',m4,3.8,strings,.30,a=1.,rl=.5,br=1100); chord('D4 F4',m4+.4,3.3,choir,.22,a=1.4,rl=.5); mbell(m4+1.0,.22,.9)
# ======== spring 1876
mbell(c1+.1,.60,.3); bed('0265',22,c1-.2,5.4,-34,fi=.5,fo=.2); bed('2573',12,c1,5.,-40,fi=.5,fo=.3,send=.6); bed('0514',.3,c1,5.,-29,rate=.78,lo=80,hi=2400,fi=.2,fo=.2,send=.2); bed('0684',10,c1+.2,4.8,-37,lo=180,hi=1500,fi=.4,fo=.2,send=.3); chord('D2 A2 D3',c1,5.2,strings,.46,a=.8,rl=.2,br=900); chord('A3 C4 F4',c1+.5,4.6,strings,.30,a=1.6,rl=.1,br=1700); [pn(s,c1+q,.44,.5) for q,s in((.4,'A3'),(1.4,'C4'),(2.4,'D4'),(3.4,'G3'))]; put(riser(1.6,100,3000,2.2),c3-1.62,.18,'music')
put(boom(3.6,85,25,6),c3,.75,send=.4); bed('0987',2.4,c3,c4-c3,-17,rate=.62,lo=40,fi=.03,fo=.05,send=.25); bed('1341',9,c3,c4-c3,-22,rate=.8,fi=.05,fo=.05); bed('2855',132,c3,c4-c3,-24,rate=.8,lo=200,fi=.05,fo=.05); put(fade(bp(st(nz(5.),nz(5.)),40,380)*slow(5.,.5,1,1.4)[:,None],.1,.1),c3,.26); [put(rec('1299',a,.7,db=-7,peak=True,rate=rr),c3+t,.8,pan=p,send=.5) for a,t,p,rr in((3.55,.9,.5,.8),(1.45,2.0,-.5,.8),(3.55,3.4,-.2,.6),(3.55,4.6,.4,.5))]; bed('3391',20,c3+.2,4.6,-33,lo=200,hi=1300,fi=.4,fo=.3,send=.5); chord('D2 A2 D3',c3,7.4,strings,.62,a=.1,rl=.6,br=1200); chord('D3 F3 A3 D4 F4',c3,5.,strings,.42,a=.8,rl=.2,br=2600); chord('A4 D5',c3+.6,4.4,choir,.34,a=1.4,rl=.3); put(braam(4.6,36.71,.6),c3,.30,'music',0,.5)
bed('2855',136,c4,2.6,-20,lo=150,fi=.03,fo=.7); bed('0987',4,c4,2.6,-27,rate=.6,hi=1200,fi=.03,fo=.8); pn('D4',c4+.3,.44,.45); pn('C#4',c4+1.4,.4,.4)
# ======== 4 July 1851
mbell(d1+.25,.42,.45); bed('0908',30,d1-.3,9.2,-31,fi=.8,fo=.3); bed('0999',20,d1-.2,9.1,-35,fi=.8,fo=.3); bed('3515',40,d1,5.6,-34,lo=200,hi=2600,fi=.6,fo=.2,send=.2); bed('3515',60,d2,3.5,-29,lo=200,hi=3200,fi=.1,fo=.05); put(rec('0021',.2,2.6,db=-31,fi=.3,fo=.2),d2+.9,1.)
chord('F2 C3 F3',d1,5.7,strings,.44,a=1.4,rl=.5,br=1200); chord('A3 C4 F4',d1+.3,5.4,strings,.34,a=1.4,rl=.5,br=2100); chord('A#2 F3 D4 F4',d2,2.,strings,.40,a=.3,rl=.4,br=2200); chord('C3 G3 E4 G4',d2+1.7,1.8,strings,.42,a=.3,rl=.03,br=2400); [pn(s,d1+q,.5,.6) for q,s in((.4,'F4'),(1.5,'A4'),(2.6,'C5'),(3.7,'A4'),(4.8,'G4'),(5.9,'F4'),(7.0,'G4'),(8.,'C5'))]
stop(r1-.004); CUTV.append((r1-.004,.12))
# ======== the river. no music. nothing for a moment, then water and one small fire
bed('0265',30,r1+1.3,7.7,-39,hi=2200,fi=2.4,fo=.05); bed('2855',5,r1+1.8,7.2,-37,fi=1.8,fo=.05,lo=120); bed('0908',50,r1+2.4,6.6,-43,fi=2.,fo=.05); mbell(r1+6.6,.20,.95)
# ======== the climb: two and a half seconds a century, on the count of the hands
stop(MSTART-.004,.0,('dry','music')); L=MEND-MSTART; g=0; i=0; k=0
while True: # heartbeat = compressions, with a second beat arriving underneath
    t=P0+k*BT
    if t>L-.03: break
    u=t/L; thump(MSTART+t,.80+.30*u); put(boom(1.1,90,34,12),MSTART+t,.30+.45*u); (put(tom(74,.5),MSTART+t+BT/2,.16+.40*u,'music',.2,.2) if u>.25 else None); ([put(tom(110,.35),MSTART+t+BT*z,.14+.30*u,'music',(-1)**k*.3,.2) for z in(.25,.75)] if u>.55 else None); k+=1
put(fade(drone(L,36.71,1.3),1.5,.003),MSTART,.62,'music'); put(riser(L,70,9000,2.4),MSTART,.62,'music',0,.15); chord('D2 D3 A3',MSTART,L,strings,.60,a=3.,rl=.003,br=1500); chord('D4 F4',MSTART+3.,L-3,strings,.50,a=2.6,rl=.003,br=3000); chord('A4 A#4 D5',MSTART+5.4,L-5.4,strings,.46,a=2.,rl=.003,br=4200); chord('D5 F5',MSTART+5.,L-5,choir,.42,a=2.4,rl=.003)
for (n,b,c),t in zip(edl.CLIMB,CUTS): # each layer's own noise, for as long as it is on screen
    d=c/24+.12; z=dict(r1=('0265',30,-27),d1=('3515',40,-24),c4=('2855',136,-20),c3=('0987',3,-17),m3=('1022',1.6,-22),m2=('0987',5,-15),b1=('0123',26,-22),h2=('0095',7.9,-15),h1=('0147',56,-22),p1=('1112',0,-26),f1=('1022',18.5,-15),k3=('0147',56,-28),k1=('0021',10,-16),s6=('2731',51,-19)).get(n)
    if n=='s3': shot9(t+.0,1.0)
    elif n in('k4','k5'): put(rec('1103',8.2+c*.1,d,db=-24,lo=200),t,1.)
    elif z: put(rec(z[0],z[1],d,db=z[2],fi=.004,fo=.10),t,1.,pan=0,send=.2)
    put(bp(nz(.16),700,8000)*np.exp(-tt(.16)*30),t,.05,send=.3)
stop(MEND-.003); CUTV.append((MEND-.003,.0)); put(rec('1103',8.35,.62,db=-19,lo=160,hi=5000,fi=.05,fo=.1),MEND+.10,1.,send=.1) # one breath in the dark
# ======== Sycamore Sunrise
D_=ti-y1; Z_=D_/12. # the walk's length, so the tune fits it
bed('0222',20,y1-.1,D_+.6,-31,fi=1.8,fo=1.6); bed('0999',60,y1+.6,D_-.2,-36,fi=2.,fo=1.6); bed('0110',55,y1,D_,-42,fi=1.5,fo=2.); w=1.02/2
for i in range(int((y2-y1)/w)): put(rec('0514',.36+(i%2)*.98,.34,db=-20,peak=True,lo=70,hi=3000),y1+.28+i*w,.75,pan=.12*(-1)**i,send=.15)
chord('D2 A2 D3',y1+.2,7.*Z_,strings,.50,a=2.2,rl=1.6,br=1000); chord('F#3 A3 D4',y1+.8*Z_,6.4*Z_,strings,.40,a=2.2,rl=1.6,br=2000); chord('G2 D3 B3 D4',y1+D_*.5,4.2*Z_,strings,.42,a=1.4,rl=1.4,br=1800); chord('A2 E3 A3 C#4 E4',y1+D_*.75,3.6*Z_,strings,.44,a=1.2,rl=1.,br=2300); chord('A4 D5',y1+3.*Z_,8.5*Z_,choir,.24,a=3.,rl=2.)
[pn(s,y1+q*Z_,.55,.6,5) for q,s in((.9,'D4'),(2.1,'F#4'),(3.3,'E4'),(4.5,'A4'),(5.7,'B4'),(6.9,'A4'),(8.1,'F#4'),(9.3,'E4'),(10.5,'C#4'))]
# ======== the name of the film
put(boom(4.8,80,24,5),ti,.95,send=.5); put(rec('1271',4.28,1.5,db=-15,peak=True,fo=.8),ti+.02,.9,send=.4); chord('D2 A2 D3',ti,END-ti-.6,strings,.52,a=.5,rl=5.,br=900); chord('F#3 A3 D4',ti+.6,END-ti-1.6,strings,.32,a=2.,rl=5.5,br=1700); chord('D4 A4',ti+1.,END-ti-5.,choir,.22,a=2.5,rl=5.); q=tt(1.1); put(bp(st(nz(1.1),nz(1.1)),150,1500)*(np.exp(-((q-.5)/.2)**2))[:,None],ti+3.25,.16,send=.4); mbell(ti+4.9,.75,.1)
[pn(s,ti+q,.5,.5,6) for q,s in((.9,'D4'),(2.1,'F#4'),(3.3,'E4'),(6.4,'A3'),(7.6,'D4'),(8.8,'F#4'),(10.6,'E4'),(12.4,'D4'),(13.6,'A3'),(15.0,'D4'))]; bed('2855',8,ti+.5,END-ti-2.,-45,lo=200,fi=1.,fo=4.)
# ================================================================ mix
def ir(d,k,lo,hi): t=tt(d); x=np.stack([R.standard_normal(len(t)),R.standard_normal(len(t))],1)*np.exp(-t*k)[:,None]; x=bp(x,lo,hi); x[:int(.012*SR)]=0; return x/np.sqrt((x**2).sum(0))
I=ir(4.2,1.6,130,5200); cv=lambda b:np.stack([fftconvolve(b[:,c],I[:,c])[:len(b)] for c in(0,1)],1)*.55; V=bus['verb']; wet=cv(V)
for c0,keep in sorted(CUTV): i=int(c0*SR); z=V.copy(); z[i:]=0; z[:max(0,i-6*SR)]=0; tl=cv(z); wet[i:]-=tl[i:]*(1-keep) # the room stops with the picture
mix=bus['dry']*1.0+bus['music']*.62+wet*.75; mix=bp(mix,24,None)[:N]; mix=fade(mix,.3,2.6); np.save('cache/mix_raw.npy',mix.astype(np.float32)); print('raw peak',round(float(np.abs(mix).max()),2))
import ad_master; ad_master.go(mix)
