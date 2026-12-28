from f2_synth import *
import f2_synth as Y
def st(l,r): return np.stack([l,r],1)
NOTE={n:i for i,n in enumerate(('C','C#','D','D#','E','F','F#','G','G#','A','A#','B'))}
def F(s): return 440*2**((NOTE[s[:-1]]+12*(int(s[-1])+1)-69)/12)
def piano(f,d=4.5,v=.7):
    t=tt(d); o=[]; 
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
    return fade(bp(st(*o),90,br),a,rl)*.055*g
def organ(f,d,a=.05,rl=.5,g=1):
    t=tt(d); o=[]
    for ch in(0,1): o.append(sum(q*np.sin(2*np.pi*f*h*(1+(.0007 if ch else -.0006))*t+R.uniform(0,6)) for h,q in((.5,.5),(1,1),(2,.62),(3,.30),(4,.34),(6,.12),(8,.14)) if f*h<9000))
    x=st(*o)*(1+.05*np.sin(2*np.pi*5.6*t))[:,None]+bp(nz(d),1500,5000)[:,None]*.012; return fade(x,a,rl)*.075*g
def choir(f,d,a=1.1,rl=1.2,g=1):
    x=strings(f,d,a,rl,5200,1); return (bp(x,560,860)*1.9+bp(x,980,1260)*1.2+bp(x,2400,3000)*.7+bp(x,None,420)*.35)*g
def chord(names,t,d,ins,g,send=.45,**k):
    for i,n in enumerate(names.split()): put(ins(F(n),d,**k),t,g,'music',0,send)
def pn(s,t,g=.8,v=.6,d=4.5): put(piano(F(s),d,v),t,g,'music',0,.55)
e1,r1,r2,t1,t2,t3,t4,e2,h1,h3,bh,gal,w1,ti,d1=[at(n) for n in('e1','r1','r2','t1','t2','t3','t4','e2','h1','h3','bh','gal','w1','AFTER YOU','d1')]; cd=at('THREE ENDINGS'); B3=blk(2)
KEYS=[20,23,27,30,40,45,48,51,54,57,62,66,74,77,81,90,93,96,100]
# ---- ACT 1: a question at night
put(fade(drone(r2-.5,55,.55),4,1.6),.4,.42,'music'); put(fade(bp(np.stack([nz(9.5),nz(9.5)],1),30,130),3,1.5),1.6,.16); chord('A2 E3',1.8,9.6,strings,.55,a=4.5,rl=2.0,br=900)
for q,s,g in((.7,'E5',.62),(1.25,'A4',.45),(3.95,'C5',.6),(4.5,'B4',.45),(7.4,'E5',.6),(7.95,'A4',.45),(8.5,'G4',.42)): pn(s,e1+q,g)
put(riser(2.4,200,5000,2.6),e1+5.4,.07,'music',0,.3); chord('A3 C4 E4',e1+7.0,3.4,strings,.40,a=1.2,rl=1.8,br=1400)
ai('a1',e1+1.55,1.1); ai('a2',e1+5.05,1.1)
put(fade(bp(np.stack([nz(6.8),nz(6.8)],1),60,420),.3,.4),r1,.022)
for i,k in enumerate(KEYS): put(key(i==len(KEYS)-1),r1+k/24,.17,pan=R.uniform(-.1,.12),send=.15)
for q,s,g in((.2,'F4',.42),(.2,'A3',.40),(2.6,'C5',.40),(3.1,'E4',.36),(5.3,'B4',.42),(5.3,'G#3',.36)): pn(s,r1+q,g,.5)
ai('a3',r1+.75,1.1); ai('a4',r1+3.75,1.1)
put(boom(3.4,80,29,8),cd,.60,send=.3); put(braam(2.8,55,.35),cd,.22,'music',0,.5)
# ---- nothing changes: the same two bars, every single day
D=27.586/24
for i in range(9): put(tick(2300 if i%2 else 2900),r2+i*D/2,.10,pan=.3*(-1)**i,send=.35)
for i in range(5): 
    if r2+i*D<r2+4.7: [pn(s,r2+i*D+q,.42,.45,2.2) for q,s in((0,'E4'),(D/4,'C4'),(D/2,'A3'))]
put(fade(bp(np.stack([nz(5),nz(5)],1),1500,6000)*(.5+.5*np.sin(2*np.pi*tt(5)/D-1))[:,None],.3,.8),r2,.007); ai('a5',r2+.30,1.1); ai('a6',r2+2.75,1.1)
# ---- ACT 2: convenience
put(boom(2.8,70,28,8),t1-.02,.35,send=.4); put(fade(hum(t2-t1,60),.1,.1),t1,.030)
for i in range(10): t0=.9+(9-i)*.36+(.10 if i%2 else 0); u=1-i/9; put(thunk(.55+.45*(1-u)),t1+t0,.22+.36*(1-u),send=1.0)
ln=e2-t1; put(fade(drone(ln,55,1.0),2.5,.02),t1,.50,'music'); pat=['A1','A1','C2','A1','E2','A1','C2','G#1']; t=t1+1.0; i=0
while t<e2-.02:
    u=(t-t1)/ln; x=bp(saw(F(pat[i%8])*(1 if u<.62 else 2),tt(.30),26)*np.exp(-tt(.30)*(11-4*u))*np.minimum(1,tt(.30)/.004),None,280+1700*u*u); put(x,t,.10+.24*u,'music',(-1)**i*.28,.14); t+=.25; i+=1
t=t2
while t<e2-.1: put(tom(56),t,.22+.30*(t-t2)/(e2-t2),'music',0,.3); t+=1.0
t=t4
while t<e2-.1: put(tom(78,.7),t+.75,.24,'music',.3,.3); put(tick(2700),t+.5,.10,'music',-.4,.3); t+=1.0
for a,f,g in((t2,55,.52),(t3,51.91,.55),(t4,58.27,.60)): put(braam(4.8,f,.8),a,g,'music',0,.4); put(boom(3.),a,.6)
chord('A3 E4',t2,5.6,strings,.45,a=2.,rl=.4,br=1500); chord('G#3 E4 A4',t3,5.1,strings,.45,a=1.,rl=.3,br=1900); chord('A3 A#3 E4 F4',t4,5.6,strings,.50,a=.6,rl=.05,br=2600); chord('A4 A#4',t4+1.5,4.0,choir,.40,a=2.5,rl=.03)
put(riser(5.4,180,8000,2.6),t4+.1,.42,'music'); put(fade(bp(np.stack([nz(5.4),nz(5.4)],1),40,500)*np.linspace(1,.25,int(5.4*SR))[:,None],.3,.05),t4,.10)
for k in range(46): put(thunk(.35),t4+.8+k*.085+R.uniform(0,.03),.07,pan=R.uniform(-.8,.8),send=.6)
ai('a7',t1+.35,1.12); ai('a8',t1+2.45,1.12); ai('a9',t2+1.25,1.2); ai('a10',t3+.9,1.2); ai('a11',t4+.55,1.32)
# lights out: everything stops
for k in('dry','verb','music'): i=int(e2*SR); m=int(.01*SR); bus[k][i-m:i]*=np.linspace(1,0,m)[:,None]; bus[k][i:]=0
t=tt(4.2); f=170*np.exp(-t*1.0)+24; put(fade(np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*.75),.01,.5),e2,.30,send=.5)
for k in range(52): u=k/52; put(tick(R.uniform(1500,3400),.06),e2+.25+3.4*u**.8+R.uniform(0,.06),.075*(1-.55*u),pan=R.uniform(-.9,.9),send=.9)
put(fade(bp(np.stack([nz(7),nz(7)],1),30,120),.6,1.),e2+.2,.07); pn('A4',e2+3.6,.42,.4); pn('E4',B3+.15,.4,.4)
ai('a12',B3+.62,1.1,.5)
# ---- ACT 3: C major at last. organ, strings, choir
def arp(ch,t0,t1_,g,dt=.25,oct_=0):
    n=[F(q)*2**oct_ for q in ch.split()]; t=t0; i=0; o=[0,2,1,3,2,1]
    while t<t1_-.02: put(organ(n[o[i%6]%len(n)],.42,.012,.22),t,g,'music',(-1)**i*.3,.35); t+=dt; i+=1
P=[(h1,3,'F2 C3','A3 C4 F4 A4',.30),(h1+3,3,'C2 G2','G3 C4 E4 G4',.38),(h3,3,'G2 D3','G3 B3 D4 G4',.50),(h3+3,3,'A2 E3','A3 C4 E4 A4',.62),(bh,3.25,'F2 C3 F3','A3 C4 F4 A4',.95),(bh+3.25,3.25,'C2 G2 E3','G3 C4 E4 C5',1.0),(gal,3,'A2 E3','A3 C4 E4 A4',.30),(gal+3,3,'F2 C3','A3 C4 F4 A4',.40),(gal+6,3,'C2 G2','G3 C4 E4 G4',.55),(w1,2.25,'G2 D3','G3 B3 D4 G4',.75),(w1+2.25,2.25,'G2 F3','B3 D4 F4 G4',.95),(MSTART,2,'F2 C3 F3','A3 C4 F4 C5',1.1),(MSTART+2,2,'C2 G2 E3','G3 C4 E4 C5',1.15),(MSTART+4,2,'G2 D3 G3','B3 D4 G4 D5',1.2),(MSTART+6,2,'A2 E3 A3','C4 E4 A4 E5',1.3)]
for k,(a,d,lo,hi,g) in enumerate(P):
    chord(lo,a,d+.5,strings,.50*g+.12,a=.5 if k else 1.4,rl=.6,br=900+600*g); chord(hi,a,d+.5,strings,.34*g+.08,a=.55,rl=.6,br=1400+1700*g); arp(hi,a,a+d,.28+.34*g,.25 if a<MSTART else .125)
    if g>.7: chord(hi,a,d+.6,choir,.42*g,a=.35,rl=.6); [put(organ(F(q),d+.3,.08,.35),a,.34*g,'music',0,.4) for q in lo.split()]
for q,s,g in((.05,'A4',.5),(.8,'C5',.42),(1.5,'F5',.45),(3.05,'E5',.5),(3.8,'G4',.4),(4.5,'C5',.45),(6.05,'D5',.5),(6.8,'B4',.4),(7.5,'G5',.5),(9.05,'E5',.52),(9.8,'C5',.42),(10.5,'A5',.5)): pn(s,h1+q,g*1.05,.7)
MEL=[(bh,'C6',.8),(bh+1.6,'A5',.7),(bh+3.25,'G5',.85),(bh+4.9,'E5',.7),(gal,'E5',.5),(gal+3,'F5',.5),(gal+4.5,'C5',.42),(gal+6,'G5',.55),(gal+7.5,'E5',.45),(w1,'D5',.6),(w1+2.25,'B5',.6)]
for a,s,g in MEL: pn(s,a,g,.8); chord(s,a,1.9,strings,.40*g+.1,a=.25,rl=.7,br=4200)
d=h3-h1+.4; put(fade(bp(np.stack([nz(d),nz(d)],1),200,1800)*slow(d,.4,1,.7)[:,None],.8,.4),h1,.016)
for k in range(12): f=R.uniform(700,1500); q=tt(.12); put(np.sin(2*np.pi*(f*q+900*q*q))*np.exp(-q*38),h1+.4+R.uniform(0,5.2),.05,pan=R.uniform(-.7,.7),send=.9)
put(fade(bp(np.stack([nz(6.4),nz(6.4)],1),24,95),.8,.6),h3,.34); put(boom(3.5,70,25,6),h3,.45,send=.3)
put(riser(2.6,150,6000,2.4),bh-2.6,.26,'music',0,.3); put(boom(4.5,75,24,5),bh,.95,send=.4); put(fade(np.sin(2*np.pi*(29+1.5*np.sin(2*np.pi*.3*tt(6.4)))*tt(6.4)),1.,.4),bh,.34)
for a in(bh+3.25,): put(boom(3.),a,.55)
# one message leaving home
for i in range(5): put(bell(F('E6'),3)*.8,gal+1.0+i*1.6,.10*(1-i*.14),'music',(-1)**i*.35,1.1)
put(riser(2.2,180,7000,2.2),w1-2.2,.10,'music',0,.3); put(boom(3.2),w1,.42); put(fade(np.stack([bp(nz(4.8),150,700),bp(nz(4.8),150,700)],1)*slow(4.8,.3,1,.8)[:,None],.8,.4),w1,.040)
t=w1; i=0
while t<MSTART: put(tom(60),t,.18+.26*(t-w1)/4.5,'music',0,.35); t+=.5625; i+=1
put(riser(2.4,200,8000,2.4),MSTART-2.4,.34,'music',0,.2)
ai('a13',h1+.55,1.15); ai('a14',h1+2.70,1.18); ai('a15',h3+2.0,1.25); ai('a16',gal+.75,1.15); ai('a17',gal+5.3,1.15); ai('a18',w1+1.1,1.3)
# montage
put(boom(3.5),MSTART,.85,send=.3); put(braam(3.,F('F1'),.7),MSTART,.38,'music',0,.3); put(braam(2.6,F('C2'),.8),MSTART+2,.34,'music',0,.3); put(braam(2.6,F('G1'),.9),MSTART+4,.40,'music',0,.3); put(braam(2.4,F('A1'),1.),MSTART+6,.42,'music',0,.3)
t=MSTART; i=0
while t<MEND-.02:
    u=(t-MSTART)/(MEND-MSTART); g=(.50 if i%4==0 else .22 if i%2==0 else .14)
    if u>.5 or i%2==0: put(tom((58,92,70,110)[i%4],.8),t,g*(.75+.35*u),'music',(-1)**i*.3,.25)
    t+=.25 if u<.5 else .125*(1 if u>.75 else 2); i+=1
for i,c in enumerate(CUTS): put(bp(nz(.18),900,9000)*np.exp(-tt(.18)*28),c,.09,pan=(-1)**i*.4,send=.35)
for q,s in((0,'C6'),(1,'A5'),(2,'G5'),(3,'E5'),(4,'D6'),(5,'B5'),(6,'C6'),(6.5,'D6'),(7,'E6'),(7.5,'G6')): pn(s,MSTART+q,.7,.95,2.5); chord(s,MSTART+q,1.1,strings,.5,a=.06,rl=.3,br=5200)
put(fade(bp(np.stack([nz(1.4),nz(1.4)],1),40,900)*np.exp(-tt(1.4)*.8)[:,None],.25,.1),at('h3b')+.05,.34,send=.2); put(riser(6.5,250,9000,2.8),MEND-6.5,.45,'music')
CUT=MEND
for k in('dry','verb','music','vo'): i=int(CUT*SR); m=int(.004*SR); bus[k][i-m:i]*=np.linspace(1,0,m)[:,None]; bus[k][i:]=0
put(fade(bp(np.stack([nz(3),nz(3)],1),40,160),.8,.3),CUT,.05); ai('a19',CUT+.95,1.2,.5)
# title: one light behind black letters
put(boom(4.6,85,25,6),ti,1.0,send=.4); put(braam(6.2,55,.75),ti,.62,'music',0,.5); chord('A2 E3 A3',ti,6.8,strings,.6,a=.3,rl=2.,br=1100); chord('A3 C4 E4',ti+2.4,4.8,strings,.42,a=1.5,rl=1.8,br=2000); chord('E4 A4',ti+2.4,4.8,choir,.40,a=1.6,rl=1.8); put(riser(2.4,200,5000,2.6),ti,.12,'music')
for q,s in((2.45,'E5'),(3.2,'A4'),(4.0,'C5'),(4.8,'B4')): pn(s,ti+q,.6,.6)
# ---- last scene: the door
d=ENDC-d1; put(fade(hum(d,50),.5,.1),d1,.030); put(fade(bp(np.stack([nz(d),nz(d)],1),40,240),.5,.1),d1,.07)
x=bp(nz(2.3),300,7000)*np.exp(-tt(2.3)*1.6); put(x,d1+.62,.13,pan=-.3,send=.5); put(thunk(),d1+.62,.55,send=.8); t=tt(2.05); f=np.interp(t,[0,.3,1.7,2.05],[48,86,86,40]); ph=np.cumsum(f)/SR; put(fade(bp(((ph%1)-.5)*.8+np.sin(2*np.pi*ph*5)*.2,60,2600),.08,.1),d1+.75,.17,send=.4); put(thunk(1.),d1+2.78,.6,send=.9)
wn=np.stack([bp(nz(d-.9),180,1100),bp(nz(d-.9),180,1100)],1)*slow(d-.9,.3,1,.7)[:,None]*np.minimum(1,tt(d-.9)/2.2)[:,None]*(1+1.2*np.clip((tt(d-.9)-7.4)/2,0,1))[:,None]; put(fade(wn,.1,.05),d1+.9,.075,send=.1)
wet_w('b1',d1+2.95,1.0)
t=tt(1.3); f=np.interp(t,[0,.25,1.0,1.3],[140,310,310,120]); ph=np.cumsum(f)/SR; put(fade(bp(((ph%1)-.5)*.6+np.sin(2*np.pi*ph*6)*.25,350,5200),.06,.08),d1+3.7,.075,pan=.15,send=.35); put(tick(3000),d1+5.02,.14,pan=.15,send=.5)
ai('a20',d1+5.35,1.1,.4); ai('a21',d1+6.75,1.15,.4)
for q in range(4): t0=d1+7.98+q*.6545; y=bp(nz(.24),160,2400)*np.exp(-tt(.24)*24)+np.sin(2*np.pi*66*tt(.24))*np.exp(-tt(.24)*22)*.8; put(y,t0,.20,pan=(-1)**q*.1,send=.45)
chord('F2 C3',d1+2.9,4.4,strings,.40,a=2,rl=1.2,br=900); chord('G2 D3',d1+6.7,2.2,strings,.45,a=.8,rl=.8,br=1100); chord('A3 C4 F4',d1+4.0,3.4,strings,.26,a=1.5,rl=1.,br=1700)
for q,s in((3.95,'A4'),(4.7,'C5'),(6.6,'D5'),(7.4,'B4')): pn(s,d1+q,.48,.5)
G=d1+8.55; chord('C2 G2 C3 E3',G,ENDC-G+5.4,strings,.62,a=1.1,rl=4.,br=1500); chord('G3 C4 E4 G4',G,ENDC-G+5.4,strings,.42,a=1.2,rl=4.,br=3000); chord('C4 E4 G4',G,ENDC-G+5.0,choir,.40,a=1.2,rl=4.); put(boom(4.,65,26,6),G,.42,send=.4)
for q,s in((0,'E5'),(.75,'G5'),(1.5,'C6'),(3.4,'E5'),(4.15,'D5'),(4.9,'C5')): pn(s,G+q,.55,.6,5)
# ================================================================ mix
def ir(d,k,lo,hi): t=tt(d); x=np.stack([R.standard_normal(len(t)),R.standard_normal(len(t))],1)*np.exp(-t*k)[:,None]; x=bp(x,lo,hi); x[:int(.012*SR)]=0; return x/np.sqrt((x**2).sum(0))
I=ir(4.6,1.45,130,5600); cv=lambda b:np.stack([fftconvolve(b[:,c],I[:,c])[:len(b)] for c in(0,1)],1)*.55; V=bus['verb']; wet=cv(V)
for c0,keep in((e2,.10),(CUT,.03)): # hard cuts: pull the reverb tail down with the picture
    i=int(c0*SR); a=V.copy(); a[i:]=0; tl=cv(a); wet[i:]-=tl[i:]*(1-keep)
env=np.abs(bus['vo']).max(1); w=int(.09*SR); env=np.convolve(env,np.ones(w)/w,'same'); w2=int(.25*SR); duck=1-.58*np.clip(np.convolve(np.clip(env*14,0,1),np.ones(w2)/w2,'same'),0,1)
ax=np.arange(len(env))/SR; auto=np.interp(ax,[0,2,11,17.4,19.4,24.5,25.5,31,36.5,41.5,46.9,47.1,54,60,65.5,66.2,72,73,79,81.4,86,94,97,103,105,112,113.6,121],[.42,.42,.38,.75,.36,.32,.45,.58,.70,.80,1.05,.55,.42,.60,.80,1.20,1.10,.48,.52,.80,1.12,1.25,1.0,.7,.42,.45,.85,.70])[:,None]
mus=bus['music']*.74*auto; wet=wet*(.35+.65*np.minimum(auto,1.1)); mix=(bus['dry']*.95+mus+wet)*duck[:,None]+bus['vo']*1.75; mix=bp(mix,24,None)[:N]; mix=fade(mix,.3,2.2); print('peak in',round(float(np.abs(mix).max()),2)); mix=np.tanh(mix*1.05)/1.0
sf.write('f2_mix.wav',mix*.92,SR,subtype='PCM_24'); print('len',len(mix)/SR)
