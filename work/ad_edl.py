# AFTERDAMP shot list. (kind, source, first frame, length, fade-in, fade-out, colour look)
FPS=24
EDL=[('black',None,0,24),('card','94509',0,60),('card','DEF',0,112),
('shot','a1',1,132,24,0,'night'),
('shot','s1',1,124,0,0,'night'),('shot','s2',1,84,0,0,'night'),('shot','s3',1,96,0,0,'night'),('shot','s4',1,48,0,0,'night'),('shot','s5',1,100,0,0,'night'),('shot','s6',1,132,0,14,'night'),
('shot','k1',1,132,8,0,'school'),('shot','k2',1,84,0,0,'school'),('shot','k3',1,156,0,0,'night'),('shot','k4',1,72,0,0,'night'),('shot','k5',1,138,0,0,'school'),
('shot','f0',1,60,0,0,'night'),('shot','f1',1,96,0,0,'fall'),
('shot','p1',1,144,0,0,'night'),('shot','h1',1,108,6,0,'plain'),('shot','h2',1,132,0,0,'night'),('shot','b1',1,188,10,8,'river'),
('shot','m1',1,84,0,0,'mine'),('shot','m2',1,96,0,0,'mine'),('shot','m3',1,168,0,0,'mine'),('shot','m4',1,84,8,0,'day51'),
('shot','c1',1,120,0,0,'day51'),('shot','c3',1,120,0,0,'fire'),('shot','c4',1,60,0,8,'fire'),
('shot','d1',1,132,10,0,'day51'),('shot','d2',1,84,0,0,'day51'),('shot','r1',1,204,16,0,'river')]
# the climb: every layer again, faster and faster, on the beat of chest compressions
CLIMB=[('r1',150,22),('d1',40,20),('c4',20,16),('c3',60,16),('m3',30,14),('m2',20,14),('b1',80,12),('h2',60,12),('k5',20,10),('h1',40,10),('k5',46,10),('p1',60,8),('k4',30,8),('f1',44,8),('k3',60,6),('k5',70,6),('k1',50,6),('s3',26,6),('k5',90,6),('s6',40,6)]
PER=24*60/110 # one compression, in frames
def onbeat(L):
    "start the CPR pieces of the climb so each push lands on the beat of the score"
    q=0;o=[]
    for a,b,c in L: o.append((a,int(round(1+(q%PER)+PER*round((b-1-q%PER)/PER))) if a in('k4','k5') else b,c)); q+=c
    return o
CLIMB=onbeat(CLIMB)
LK={e[1]:e[6] for e in EDL if e[0]=='shot'}
EDL+=[('shot',a,b,c,0,0,LK[a]) for a,b,c in CLIMB]
EDL+=[('black',None,0,14),('shot','y1',1,168,14,0,'dawn'),('shot','y2',1,88,0,10,'dawn'),('title','AFTERDAMP',0,116),('end','E1',0,184),('end','E2',0,148)]
EDL=[tuple(e)+(0,)*(6-len(e))+(('plain',) if len(e)<7 else ()) for e in EDL]
T=[];f=0
for e in EDL: T.append((f,e)); f+=e[3]
TOTAL=f
# frames each 3D shot must have: the longest reach of any use of it, main cut or climb
NEED={}
for _,e in T:
    if e[0]=='shot': NEED[e[1]]=max(NEED.get(e[1],0),e[2]+e[3]-1)
def at(n,k=0): return [a for a,e in T if e[1]==n][k]/FPS
MSTART=at('r1',1); CUTS=[]; q=MSTART
for m in CLIMB: CUTS.append(q); q+=m[2]/FPS
MEND=q
# on-screen words: shot -> [(first frame, last frame, [lines], style)]
SC={'s1':[(28,120,['This scene is invented.'],'note')],
's6':[(12,122,['September 2024','Nearly a dozen shootings in two weeks.','Police: not all were connected.'],'fact')],
'k1':[(20,112,['Antioch High School'],'place')],
'k3':[(14,146,['Deer Valley High School','31 January 2020','A student was shot and killed here.'],'fact')],
'k5':[(16,132,['Dozier-Libbey Medical High School','Students here have trained in CPR.'],'fact')],
'p1':[(18,138,['2023','Racist police text messages become public.','45 officers named: sent or received them.'],'fact')],
'h1':[(12,102,['2008','11,165 foreclosures in Contra Costa County.'],'fact')],
'h2':[(4,128,['Black renters sue the city.','Lawsuit claims: illegal searches, harassment.','Settled 2011. The city denied wrongdoing.'],'claim')],
'b1':[(12,186,['COUNTER'],'counter')],
'm1':[(8,78,['24 July 1876','Nortonville, in the hills above Antioch.'],'fact')],
'm3':[(14,160,['MINERS'],'miners')],
'c1':[(10,112,['Spring 1876','Chinese residents are told: leave by 3 p.m.'],'fact')],
'c3':[(14,112,['The next night, Chinatown burned.'],'low')],
'd1':[(12,124,['4 July 1851',"Smith's Landing needs a name.",'Someone suggests Paradise.'],'fact')],
'd2':[(10,78,['They choose Antioch.'],'low')],
'r1':[(40,190,['Before the town, the river.','Bay Miwok homeland, since time immemorial.'],'low2')]}
if __name__=='__main__':
    for a,e in T: print(f'{a/FPS:7.2f}  {e[3]/FPS:5.2f}s  {e[0]:6s} {e[1]}')
    print('TOTAL',TOTAL,TOTAL/FPS,'3D frames',sum(e[3] for _,e in T if e[0]=='shot'),'unique',sum(NEED.values()))
