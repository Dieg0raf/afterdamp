# AFTERDAMP, version 2 (27 Dec 2026): oldest to newest, places and objects, no person close. The one list of shots, words and voice.
FPS=24
# (kind, source, first frame, length, fade-in, fade-out, colour look)
EDL=[('black',None,0,18),('shot','a1',1,186,20,8,'night'),
('shot','r2',1,204,14,8,'river2'),
('shot','d3',1,138,14,0,'lamp'),('shot','d4',1,102,0,10,'lamp'),
('shot','c5',1,84,8,0,'lamp'),('shot','c6',1,144,0,0,'dusk'),('shot','c7',1,150,0,0,'fire'),('shot','c8',1,66,0,8,'fire'),
('shot','m5',1,144,14,0,'mine'),('shot','m6',1,72,0,0,'mine'),('shot','m7',1,108,0,0,'mine'),('shot','m8',1,132,0,0,'mine'),('shot','m9',1,186,0,6,'mine'),
('shot','b2',1,150,16,0,'cold'),('shot','b3',1,114,0,8,'lamp'),
('shot','h3',1,162,12,0,'night'),('shot','h2',1,174,0,8,'night'),
('shot','k6',1,150,0,0,'gym'),('shot','k3',1,132,0,8,'night'),
('shot','p2',1,186,8,8,'night'),
('shot','s7',1,150,14,0,'night'),('shot','s8',1,96,0,0,'night'),('shot','s9',1,40,0,0,'night'),('shot','s10',1,44,0,0,'night'),('shot','s11',1,64,0,0,'night'),('shot','s12',1,170,0,8,'night'),
('shot','k8',1,102,12,0,'night'),('shot','k7',1,132,0,0,'dawn'),('shot','y1',1,180,10,14,'gold'),
('black',None,0,10),('title','AFTERDAMP',0,126),('end','E1',0,156),('end','E2',0,144)]
EDL=[tuple(e)+(0,)*(6-len(e))+(('plain',) if len(e)<7 else ()) for e in EDL]
T=[];f=0
for e in EDL: T.append((f,e)); f+=e[3]
TOTAL=f
NEED={e[1]:e[2]+e[3]-1 for _,e in T if e[0]=='shot'}
ALIAS={'m7':('m6',72)}; NEED['m6']=164; NEED.pop('m7') # the shiver and the blast are one take: m7 goes on from m6. black from m7 frame 91, so nothing after 164 is drawn
def F(n): return next(a for a,e in T if e[1]==n)
def at(n,k=0): return F(n)/FPS
def end(n): a,e=next((a,e) for a,e in T if e[1]==n); return a+e[3]
# words. every chapter: a big year, then one plain sentence at a time, always in the same place. (first frame, last frame, year, [(first, last, sentence)])
def ch(a,b,yr,L): return (F(a)+8,end(b)-6,yr,[((F(x)+i),(end(y)+j if y else F(x)+j),s) for x,i,y,j,s in L])
CH=[ch('a1','a1','94509',[('a1',18,None,104,'Antioch, California'),('a1',110,'a1',-4,'This is how it got here.')]),
ch('r2','r2','Before 1850',[('r2',26,'r2',-6,'Bay Miwok homeland, since time immemorial.')]),
ch('d3','d4','1851',[('d3',26,'d4',-6,'Settlers choose a name for their town: Antioch.')]),
ch('c5','c8','Spring 1876',[('c5',22,'c6',-6,'Chinese residents are told: leave by 3 p.m.'),('c7',8,None,116,'The next night, Chinatown is burned down.'),('c7',122,'c8',-6,'The city apologized in 2021.')]),
ch('m5','m5','July 1876',[('m5',26,'m5',-4,'A coal mine at Nortonville, in the hills above town.')]),
ch('m8','m9','July 1876',[('m8',30,'m8',-4,'An explosion. Eleven miners die.'),('m9',6,None,70,'Some are killed by the gas it leaves behind.')]),
ch('b2','b3','1980',[('b2',26,'b2',-4,'A killing near the Antioch Bridge.'),('b3',8,'b3',-6,'No arrest for 37 years. A man was convicted in 2022.')]),
ch('h3','h2','2008',[('h3',24,'h3',-4,'Thousands of homes are lost across the county.'),('h2',4,None,88,'Black renters sue the city, claiming illegal searches.'),('h2',92,'h2',-6,'Settled in 2011. The city denied wrongdoing.')]),
ch('k6','k3','2020',[('k6',22,'k6',-4,'A basketball game at Deer Valley High School.'),('k3',10,'k3',-6,'Afterwards, a student is shot and killed outside.')]),
ch('p2','p2','2023',[('p2',22,None,96,'Racist police text messages become public.'),('p2',100,'p2',-6,'45 officers named: sent or received them.')]),
ch('s7','s7','2024',[('s7',22,None,86,'Nearly a dozen shootings in two weeks.'),('s7',90,'s7',-3,'Police: not all were connected.')]),
ch('k8','k8','Today',[('k8',14,'k8',-3,'Antioch High School.')]),
ch('k7','k7','Today',[('k7',4,'k7',-3,'Dozier-Libbey Medical High School. Students here have trained in CPR.')])]
CH[-1]=(F('k7'),)+CH[-1][1:]; CH[-2]=CH[-2][:1]+(end('k8')+6,)+CH[-2][2:]
DEFN=(F('m9')+76,end('m9')-4,'afterdamp','the poison gas left in a mine after an explosion')
NOTE=(F('s8')+4,end('s12')-8,'This scene is invented.')
# narration (NARRATION.md, checked against docs/FACTS.md): name, start in seconds, words, extra silence after a sentence
VO=[('n1',at('a1')+1.6,"Antioch, California. From up here, it's only lights."),
('n2',at('r2')+1.2,"Long before the town, there was the river. This is Bay Miwok land."),
('n3',at('d3')+1.6,"In 1851, settlers held a Fourth of July picnic, and gave the place a name."),
('n4',at('c5')+.9,"Twenty-five years later, the Chinese people who lived here were told to be gone by three o'clock."),
('n5',at('c7')+1.0,"The next night, their homes burned."),
('n6',at('m5')+1.1,"That same summer, a coal mine blew up in the hills."),
('n7',at('m8')+1.0,"The blast took seconds. What killed some of them came after."),
('n8',at('m9')+.6,"Miners have a word for it."),
('n9',at('m9')+3.9,"Afterdamp."),
('n10',at('b2')+.5,"The mines closed. A hundred years went by. Then, in 1980, a killing by the river."),
('n11',at('b3')+.8,"It took thirty-seven years to make an arrest."),
('n12',at('h3')+1.3,"In 2008, the houses went dark."),
('n13',at('h2')+.4,"Black renters said police searched their homes without a warrant. The city settled, and denied it."),
('n14',at('k6')+1.1,"In 2020, there was a basketball game at Deer Valley High."),
('n15',at('k3')+.9,"One student never came home."),
('n16',at('p2')+1.3,"In 2023, everyone got to read what some of the police had been texting."),
('n17',at('s7')+1.0,"And in 2024, nearly a dozen shootings in two weeks."),
('n18',at('k8')+.9,"It's never just the blast. It's what stays in the air."),
('n19',at('y1')+1.2,"And somebody always goes back in.")]
if __name__=='__main__':
    for a,e in T: print(f'{a/FPS:7.2f}  {e[3]/FPS:5.2f}s  {e[0]:6s} {e[1]}')
    print('TOTAL',TOTAL,round(TOTAL/FPS,2),'3D frames',sum(NEED.values()),'shots',len(NEED))
