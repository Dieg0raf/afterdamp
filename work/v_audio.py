# AFTERDAMP version 2 soundtrack: python v_audio.py -> v_mix.wav (with the voice) and v_mix_novoice.wav
from v_snd import *
import json,soundfile as sf
from ad_master import limit,measure
END=edl.TOTAL/24; S={e[1]:(a/24,(a+e[3])/24) for a,e in edl.T if e[1]}
def yr(t,g=.5,far=.35): mbell(t,g,far) # one bell stroke for every year on screen
def pad(t,d,lo,hi=None,g=.42,br=900,a=2.2,rl=1.6): chord(lo,t,d,strings,g,a=a,rl=rl,br=br); (chord(hi,t+.8,d-.8,strings,g*.72,a=a,rl=rl,br=br*1.9) if hi else None)
def tune(t,L,g=.42,v=.42,d=5.5): [pn(s,t+q,g,v,d) for q,s in L]
# ======== 94509, from the air
a,b=S['a1']; bed('0147',20,a-.6,b-a+1.2,-33,hi=620,fi=1.6,fo=1.2); bed('0123',1,a,b-a,-37,hi=900,fi=1.5,fo=1.,send=.3); bed('0110',4,a,b-a+.4,-38,fi=1.5,fo=1.); bed('2731',44,a+5.2,3.,-46,lo=300,hi=1300,fi=1.,fo=1.4,send=1.4); put(fade(drone(b-a+1,36.71,.9),2.5,1.5),a-.4,.36,'music'); yr(a+.45,.8,.15); pad(a+.2,b-a+.8,'D2 A2','F3 A3',.44); tune(a,((5.0,'D4'),(6.2,'F4'),(7.2,'E4')),.40,.40)
# ======== the river
a,b=S['r2']; bed('0265',30,a-.3,b-a+.8,-31,hi=2600,fi=1.4,fo=.8); bed('2855',5,a+.3,b-a,-33,fi=1.,fo=.8,lo=140); bed('0908',50,a-.2,b-a+.6,-38,fi=1.4,fo=1.); bed('1020',1,a,b-a+.5,-43,fi=2.,fo=1.); yr(a+.35,.5,.45); pad(a+.4,b-a,'D2 A2 D3','A3 C4 F4',.40,850,2.6,1.8); tune(a,((5.9,'A3'),(7.0,'C4'),(7.9,'D4')),.36,.36)
# ======== 1851. one lantern, after everyone has gone
a,b=S['d3'][0],S['d4'][1]; bed('0908',30,a-.3,b-a+.5,-32,fi=.8,fo=.5); bed('1020',12,a-.2,b-a+.4,-39,fi=1.,fo=.5); bed('3515',40,a-.2,4.2,-42,lo=200,hi=1500,fi=.8,fo=2.6,send=1.2); yr(a+.3,.45,.45); pad(a+.2,b-a,'F2 C3 F3','A3 C4 F4',.42,1100,1.6,1.2); tune(a,((.9,'F4'),(7.4,'A4'),(8.3,'C5'),(9.2,'A4')),.40,.45); put(rec('1022',1.70,.3,db=-30,peak=True,rate=1.3,lo=200),a+7.6,.8,pan=.2,send=.4)
# ======== spring 1876. a clock, then a street already empty
a,b=S['c5']; a6,b6=S['c6']; yr(a+.2,.55,.35); bed('0147',34,a,b-a,-42,hi=700,fi=.4,fo=.1)
for i in range(4): put(tick(1900 if i%2 else 1450,.10),a+.38+i,.34,pan=-.1,send=.35); put(tick(600,.08),a+.40+i,.16,pan=-.1,send=.3) # the mantel clock
bed('0265',22,a6-.1,b6-a6+.2,-36,fi=.3,fo=.3); bed('0147',52,a6,b6-a6,-33,lo=90,hi=1900,fi=.4,fo=.3); put(rec('3211',.2,2.2,db=-26,peak=True,rate=.8,fo=.6),a6+1.3,1.,pan=-.4,send=.7); bed('3391',20,a6+1.6,b6-a6-1.6,-38,lo=200,hi=900,fi=2.6,fo=.1,send=.8); bed('0916',60,a6+3.4,1.8,-40,hi=1400,send=1.3); pad(a,b6-a,'D2 A2 D3','A3 C4 F4',.40,950,1.,.3); tune(a6,((2.5,'A3'),(3.6,'C4'),(4.7,'D4')),.36,.4); put(riser(2.,80,2600,2.2),b6-2.,.16,'music')
stop(b6-.02,.2,('music',))
a,b=S['c7']; bed('0987',2.4,a,b-a,-17,rate=.62,lo=40,fi=.03,fo=.05,send=.25); bed('1341',9,a,b-a,-23,rate=.8,fi=.05,fo=.05); bed('2855',132,a,b-a,-26,rate=.8,lo=200,fi=.05,fo=.05); put(boom(3.4,85,25,6),a,.62,send=.4); put(fade(bp(st(nz(b-a),nz(b-a)),40,380)*slow(b-a,.5,1,1.4)[:,None],.1,.1),a,.22)
for t,p,q in((2.75,.15,.9),(3.05,.2,.7),(3.3,.1,.6)): put(rec('1299',3.55,.7,db=-6,peak=True,rate=.62),a+t,q,pan=p,send=.5) # the ridge beams let go
put(boom(2.6,70,26,7),a+3.35,.55,send=.4); pad(a,b-a+1.6,'D2 A2 D3','D3 F3 A3',.58,1200,.2,.8); chord('A4 D5',a+2.6,3.6,choir,.24,a=1.4,rl=.4)
a,b=S['c8']; bed('2855',136,a,b-a+.3,-22,lo=150,fi=.03,fo=.9); bed('0987',4,a,b-a+.3,-27,rate=.6,hi=1200,fi=.03,fo=.9); tune(a,((.4,'D4'),(1.5,'C#4')),.42,.42)
# ======== July 1876. the mine
a,b=S['m5']; a6,b6=S['m6']; a7,b7=S['m7']; a8,b8=S['m8']; a9,b9=S['m9']; yr(a+.35,.6,.3); bed('0147',12,a-.2,b6-a+.2,-36,rate=.6,hi=420,fi=1.,fo=.05,send=.8); put(fade(drone(b6-a,32.7,1.),1.4,.03),a,.38,'music'); [put(tick(R.uniform(850,1450),.12)*.5,a+t,.16,pan=p,send=2.) for t,p in((1.1,-.5),(2.9,.4),(4.3,-.2),(5.5,.5))]; [put(rec('1022',1.70,.35,db=-24,peak=True,rate=1.3,lo=200),a+t,1.,pan=.4,send=1.8) for t in(.9,1.55,2.2,3.8,4.45,5.1)]; bed('0616',12,a+3.,2.6,-41,rate=.5,hi=900,send=1.); pad(a+.3,b6-a-.5,'D2 A2','D3 F3',.34,620,2.,.05)
q=tt(1.7); put(bp(st(nz(1.7),nz(1.7)),160,1300)*(q/1.7)[:,None]**2.4,a6+1.15,.22,send=.4); put(riser(1.8,55,1700,2.),b6-1.8,.18,'music'); bed('1022',2.2,a6+1.2,1.7,-27,rate=1.1,lo=300,fi=.05,fo=.05,send=.6)
stop(b6-.05,.02); CUTV.append((b6-.05,.05)) # a breath of nothing
put(rec('1023',0,4.4,db=-1,peak=True,rate=.7,fo=1.),a7,.9,send=.6); put(boom(4.5,100,22,4.5),a7,1.,send=.5); d=b7-a7-.28; bed('0987',2.6,a7,d,-13,rate=.42,lo=30,hi=2600,fi=.05,fo=.02,send=.35); tk=np.arange(int(d*SR))/SR; pk=81/24; ev=lambda lo,p: np.where(tk<pk,lo+(1-lo)*(tk/pk)**p,np.exp(-(tk-pk)*2.1))[:,None]; put(fade(bp(st(nz(d),nz(d)),35,420)*ev(.20,3.2),.1,.01),a7,.95); put(fade(bp(st(nz(d),nz(d)),500,4200)*ev(.03,4.),.1,.01),a7,.30); [put(rec('1299',3.55,.6,db=-6,peak=True,rate=rr),a7+t,.8,pan=p,send=.5) for t,p,rr in((1.1,.5,.7),(2.1,-.5,.55),(3.2,.3,.6))]
stop(a8-.004); CUTV.append((a8-.004,.04))
put(boom(2.8,60,24,7),a8,.5,send=.3); put(fade(rec('1388',4,5.4,db=-40,lo=2500),.02,4.4),a8+.05,1.); [put(rec('1022',1.70,.6,db=-20-2*i,peak=True,rate=.7),a8+t,1.,pan=p,send=1.) for i,(t,p) in enumerate(((.5,-.4),(2.2,.5),(3.9,-.1),(4.8,.3)))]; put(rec('3211',.2,2.4,db=-27,peak=True,rate=.55,hi=900,fo=.8),a8+2.6,1.,pan=.3,send=1.2); bed('0147',12,a8+.5,b9-a8-.6,-40,rate=.55,hi=380,fi=1.6,fo=.4,send=.6)
for t in(2.2,3.55,4.75): put(bp(nz(.4),200,1500)*np.exp(-tt(.4)*10)*np.minimum(1,tt(.4)/.05),a8+t,.035,send=.8) # each lamp going out
bed('2855',4,a9,6.6,-45,hi=1500,fi=.8,fo=.4); pad(a8+1.2,b9-a8-1.4,'D2 A2',None,.32,480,2.8,1.2); tune(a9,((1.9,'D4'),(5.3,'F4'),(6.3,'E4')),.34,.32,6); put(bp(nz(.5),200,1600)*np.exp(-tt(.5)*9)*np.minimum(1,tt(.5)/.05),a9+6.75,.05,send=.6)
# ======== 1980
a,b=S['b2']; a3,b3=S['b3']; yr(a+.3,.5,.5); bed('0123',20,a-.1,b-a+.1,-31,hi=1700,fi=1.2,fo=.15,send=.3); bed('0265',10,a-.1,b-a+.1,-32,fi=1.2,fo=.15); bed('0110',22,a,b-a,-42,fi=1.,fo=.2); pad(a+.2,b3-a-.2,'D2 A2','D3 F3 A3',.40,800,1.8,1.); tune(a,((3.9,'A4'),(5.1,'F4')),.34,.36)
put(fade(hum(b3-a3,60),.4,.3),a3,.010); bed('0147',34,a3,b3-a3,-43,hi=600,fi=.3,fo=.4)
for i in range(37): put(tick(1500,.07),a3+.35+(b3-a3-1.)*i/36,.11,pan=.12*(-1)**i,send=.35) # thirty-seven years, one click each
put(thunk(1.),b3-.52,.30,send=.9)
# ======== 2008
a,b=S['h3']; a2,b2=S['h2']; yr(a+.3,.45,.5); bed('1020',1,a-.2,b2-a+.2,-37,fi=.8,fo=.4); bed('0110',40,a-.2,b-a+.3,-38,fi=.8,fo=.3); bed('0916',12,a+3.,2.2,-42,hi=1500,send=1.4); nw=18; n_=edl.NEED['h3']
for k in range(nw-1): put(tick(1100+90*(k%4),.08),a+(18+(n_-40)*(k/(nw-1))**.80)/24,.20,pan=.6*math.sin(k*2.4),send=.6)
pad(a,b-a+.4,'D2 A2','D3 F3',.40,760,1.4,.6); tune(a,((5.1,'D4'),),.36,.38)
bed('0861',16,a2,b2-a2,-34,hi=600,fi=1.,fo=.4); [put(rec('0095',7.92,.42,db=-5-q,peak=True),a2+t,.80,pan=-.2,send=.45) for q,t in((0,.10),(1,.34),(5,5.75),(5,6.0))]; bed('0916',160,a2+1.4,4.4,-34,lo=200,hi=2400,fi=.2,fo=.5,pan=.3,send=.6); put(fade(drone(b2-a2,36.71,1.),.4,.4),a2,.36,'music'); pad(a2+.2,b2-a2-.2,'D3 D#3',None,.28,1300,2.4,.5)
# ======== 2020
a,b=S['k6']; a3,b3=S['k3']; yr(a+.3,.45,.5); put(rec('0021',3,2.6,db=-30,hi=1700,fi=.02,fo=2.3),a,1.,send=2.2); put(rec('0237',.1,2.2,db=-37,hi=1500,fo=1.8),a,1.,send=2.)
d=3.7; q=tt(d); sp=np.clip(1-q/d,0,1); put(bp(nz(d),70,900)*(.55+.45*np.sin(2*np.pi*np.cumsum(sp*4.1)/SR))*sp**.7*np.minimum(1,q/.15),a,.12,send=.5) # leather on boards, slowing
put(rec('0938',4.95,.5,db=-26,peak=True,hi=3000),a+3.5,.6,send=1.); hm=np.ones(int((b-a)*SR))
for f,g in((110,.62),(118,.68),(127,.90)): put(thunk(1.),a+(f-1)/24,g,send=1.6); hm[int((f-1)/24*SR):]*=.45
put(hum(b-a,60)*hm,a,.020); put(fade(drone(b-a+.4,34.65,.9),2.4,.3),a,.32,'music'); tune(a,((5.4,'D4'),),.34,.36)
bed('0110',10,a3-.05,b3-a3,-36,fi=.1,fo=.6); bed('1020',9,a3,b3-a3,-41,fi=.3,fo=.6); put(fade(hum(b3-a3,120),.2,.4),a3,.007); bed('2731',30,a3+2.2,b3-a3-2.0,-37,lo=250,hi=1700,fi=1.8,fo=.7,send=1.); pad(a3,b3-a3+.3,'D2 A2','F3 A3',.38,760,1.4,1.); tune(a3,((3.1,'F4'),(4.1,'E4')),.36,.36)
# ======== 2023. it will not stop buzzing
a,b=S['p2']; yr(a+.3,.40,.5); bed('0147',52,a,b-a,-44,hi=500,fi=.5,fo=.4); TT=[.9,1.9,2.75,3.45,4.05,4.6,5.1,5.55,5.98,6.4,6.8,7.2]
for i,t in enumerate(TT):
    q=tt(.34); w=np.sin(2*np.pi*158*q)+.6*np.sin(2*np.pi*316*q+1)+.35*np.sin(2*np.pi*474*q); w=w*(.75+.25*np.sin(2*np.pi*31*q)); put(fade(bp(w+.5*bp(nz(.34),300,2200)*np.abs(np.sin(2*np.pi*79*q)),110,2600),.012,.04),a+t,.058+.004*i,pan=.15,send=.25); put(fade(np.sin(2*np.pi*52*q)*.6,.01,.05),a+t,.10)
put(fade(drone(b-a,34.65,1.),2.,.15),a,.38,'music'); pad(a+1.,b-a-1.,'C#3 D3',None,.32,1200,3.2,.15); put(riser(2.6,150,3200,2.4),b-2.65,.07,'music')
# ======== 2024
a,b=S['s7']; a8,b8=S['s8']; a9,b9=S['s9']; a10,b10=S['s10']; a11,b11=S['s11']; a12,b12=S['s12']; stop(b-.0+0,1.) if 0 else None
yr(a+.3,.42,.5); bed('1020',1,a-.2,a9-a+.2,-37,fi=.8,fo=.05); bed('0110',22,a-.2,a9-a+.2,-35,fi=.8,fo=.05); bed('2731',44,a+1.,4.,-43,lo=300,hi=1300,fi=1.2,fo=1.4,send=1.3); bed('0916',12,a+3.4,1.8,-42,hi=1500,send=1.4); pad(a,a9-a,'D2 A2','D3 D#3',.42,800,2.,.03); put(fade(drone(a9-a,32.7,1.),3.,.03),a,.40,'music')
d=a9-a8+.6; e_=rec('0291',2.4,d,rate=.45,hi=700,db=-26,fi=2.2,fo=.05)*np.linspace(.2,1,int(d*SR))[:,None]**1.5; put(e_,a8-.6,1.,send=.2); put(riser(2.6,80,2200,2.2),a9-2.6,.10,'music')
stop(a9-.01,.35,('music',))
FL9=[6,13,19,28]; FL10=[3,13,24]; FL11=[3,12]
for f in FL9: shot9(a9+(f-1)/24,.92,.10,-.08)
for f in FL10: shot9(a10+(f-1)/24,.50,.55,-.3)
for f in FL11: shot9(a11+(f-1)/24,.62,.35,-.15)
bed('0291',2.6,a9,a11-a9,-25,rate=.62,hi=1100,fi=.02,fo=.02)
for k,(t0,g) in enumerate(((-.55,0),(-.30,0),(-.06,1),(.08,1),(.22,1),(.40,1),(.62,1),(.75,1))): # each case where the picture drops it: fall, bounce, bounce
    hit=t0+math.sqrt(2*.42/9.81)
    if hit>=0: put(rec('1355' if k%2 else '1367',0,.8,db=-13-2*(k%3),peak=True,lo=500),a10+hit,1.,pan=.4*math.sin(k*1.9),send=.3)
put(fade(drone(b11-a9,34.65,1.2),.05,1.2),a9+.2,.46,'music'); bed('3391',94.2,a11+.2,b11-a11,-27,lo=350,hi=3600,fi=.10,fo=.8,send=.7); bed('1318',3,a11+.05,2.6,-25,rate=1.18,lo=120,fi=.05,fo=1.,send=.35)
d=b11-a11; e_=rec('0291',3.,d,rate=.85,hi=2400,db=-20,fi=.05,fo=.5)*np.interp(np.linspace(0,1,int(d*SR)),[0,.45,.7,1],[.35,1.,.8,.12])[:,None]; put(e_,a11,1.,pan=-.3,send=.2); put(fade(rec('1388',1,6.5,db=-40,lo=2000),.7,3.8),a11+.6,1.)
bed('1020',9,a12-.6,b12-a12+.6,-37,fi=1.2,fo=.3); bed('0110',40,a12-.6,b12-a12+.6,-37,fi=1.,fo=.3); bed('2731',30,a12-.4,b12-a12+.4,-29,lo=250,hi=2200,fi=3.6,fo=.6,send=.8); put(fade(hum(b12-a12,60),.1,.1),a12,.006); bed('1345',1.,a12+.2,3.4,-40,lo=300,hi=2400,fi=.4,fo=1.4,send=.3); pad(a12+.2,b12-a12+.6,'D2 A2','F3 A3',.38,800,1.8,1.); tune(a12,((1.2,'D4'),(2.6,'F4'),(4.0,'E4')),.36,.38)
for f_,g_ in((30,.16),(46,.34)): put(thunk(1.),a11+(f_-1)/24,g_,pan=.2,send=.5) # knees, then the body, a long way off
# ======== today
a,b=S['k7']; a8,b8=S['k8']; bed('0222',20,a-.2,b-a+.3,-36,hi=5200,fi=.8,fo=.4); bed('0147',34,a,b-a,-44,hi=600,fi=.4,fo=.3); pad(a,b-a+.4,'A#2 F3','D4 F4',.40,1400,1.2,.8); tune(a,((.35,'F4'),(4.5,'D4')),.38,.42)
bed('0110',55,a8-.1,b8-a8+.2,-38,fi=.3,fo=.4); hm=np.interp(tt(b8-a8),[0,.45,.5,1.1,1.15,3.,b8-a8],[0,0,.5,.55,1.,1.25,1.3]); put(hum(b8-a8,120)*hm,a8,.014,send=.3)
for f,g in((11,.55),(27,.60)): put(thunk(1.),a8+(f-1)/24,g,send=1.5); put(rec('1808',0,.3,rate=.6,db=-14,peak=True,hi=900),a8+(f-1)/24,.4,send=1.)
pad(a8,b8-a8+.3,'C3 G3','E4 G4',.38,1500,.8,.6); tune(a8,((1.9,'G4'),(3.1,'E4')),.36,.42)
# ======== Sycamore at sunrise
a,b=S['y1']; ti=S['AFTERDAMP'][0]; bed('0222',20,a-.2,b-a+1.,-31,fi=1.4,fo=1.4); bed('0999',60,a+.4,b-a,-35,fi=1.4,fo=1.2); bed('0110',55,a,b-a,-42,fi=1.,fo=1.4); [put(rec('0514',.36+(i%2)*.98,.34,db=-31,peak=True,lo=70,hi=2600),a+.4+i*.52,.9,pan=.05*(-1)**i,send=.5) for i in range(int((b-a-.6)/.52))]
pad(a+.1,b-a+.6,'D2 A2 D3','F#3 A3 D4',.50,1000,1.8,.8); chord('A4 D5',a+2.2,b-a-1.8,choir,.22,a=2.4,rl=1.); tune(a,((.5,'D4'),(4.0,'F#4'),(5.1,'E4'),(6.2,'A4')),.48,.5)
# ======== the name, then the sources
stop(ti-.01,.35,('dry','music')); put(boom(4.8,80,24,5),ti,.80,send=.5); put(rec('1271',4.28,1.5,db=-16,peak=True,fo=.8),ti+.02,.9,send=.4); pad(ti,END-ti-.4,'D2 A2 D3','F#3 A3 D4',.48,900,.5,5.); mbell(ti+2.7,.6,.15); tune(ti,((.9,'D4'),(2.0,'F#4'),(3.2,'E4'),(5.9,'A3'),(7.1,'D4'),(8.4,'F#4'),(10.2,'E4'),(12.2,'D4'),(14.2,'A3')),.46,.46,6); bed('2855',8,ti+.5,END-ti-1.5,-46,lo=200,fi=1.,fo=4.)
# ================================================================ the voice, and the room it leaves
VT=[]
for nm,t,_ in edl.VO: x,sr=sf.read(f'tts/vo/{nm}.wav'); assert sr==SR; put(np.stack([x,x],1)*.86,t,1.,'vo'); VT.append((nm,t,len(x)/SR))
def ir(d,k,lo,hi): t=tt(d); x=np.stack([R.standard_normal(len(t)),R.standard_normal(len(t))],1)*np.exp(-t*k)[:,None]; x=bp(x,lo,hi); x[:int(.012*SR)]=0; return x/np.sqrt((x**2).sum(0))
I=ir(4.2,1.6,130,5200); cv=lambda b:np.stack([fftconvolve(b[:,c],I[:,c])[:len(b)] for c in(0,1)],1)*.55; V=bus['verb']; wet=cv(V)
for c0,keep in sorted(CUTV): i=int(c0*SR); z=V.copy(); z[i:]=0; z[:max(0,i-6*SR)]=0; tl=cv(z); wet[i:]-=tl[i:]*(1-keep)
vo=bus['vo']; e=np.zeros(len(vo)); e2=np.zeros(len(vo)); EX=dict(n5=11.,n14=3.) # lines that sit over fire or a loud room get more space
for nm,t,l in VT: i,j=int((t-.18)*SR),int((t+l+.12)*SR); e[i:j]=1; e2[i:j]=EX.get(nm,0.)
from scipy.ndimage import uniform_filter1d
e=uniform_filter1d(uniform_filter1d(e,int(.35*SR)),int(.25*SR)); e2=uniform_filter1d(uniform_filter1d(e2,int(.35*SR)),int(.25*SR)); mu=10**(-(7.5*e+e2)/20)[:,None]; am=10**(-(3.5*e+e2)/20)[:,None]
def out(voice,name,target=-16.,ceil=10**(-3./20)):
    m=(bus['dry']*(am if voice else 1.)+bus['music']*.62*(mu if voice else 1.)+wet*.75*((am+mu)/2 if voice else 1.)); m=bp(m,24,None)[:N]; g=.5 if voice else GB[0]
    if voice: 
        for k in range(6): # level the bed first, then sit the voice on top at a fixed height above it
            y=limit(np.tanh(m*g*.8)/.8,ceil); sf.write(name,y,SR,subtype='PCM_24'); i,l,p=measure(name)
            if abs(i-(target-2.5))<.3: break
            g*=10**((target-2.5-i)/20)
        GB[0]=g; v=vo[:N]; h=1.
        for k in range(5):
            y=limit(np.tanh((m*g+v*h)*.8)/.8,ceil); y=fade(y,.3,2.6); sf.write(name,y,SR,subtype='PCM_24'); i,l,p=measure(name); print(f'{name} voice x{h:.2f}: {i} LUFS, range {l}, peak {p}')
            if abs(i-target)<.3: break
            f=10**((target-i)/20); g*=f**.5; h*=f
    else:
        for k in range(5):
            y=fade(limit(np.tanh(m*g*.8)/.8,ceil),.3,2.6); sf.write(name,y,SR,subtype='PCM_24'); i,l,p=measure(name); print(f'{name}: {i} LUFS, range {l}, peak {p}')
            if abs(i-target)<.3: break
            g*=10**((target-i)/20)
    return m*g
GB=[.5]; mb=out(True,'v_mix.wav'); np.save('cache/v_bed.npy',mb.astype(np.float32)); out(False,'v_mix_novoice.wav')
