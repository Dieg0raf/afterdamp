FPS=24
# (kind, source, first frame, length, fade-in, fade-out)
EDL=[('black',None,0,48),('shot','e1',1,216,30,0),('shot','r1',1,156,0,0),('card','THREE ENDINGS',0,48),('shot','r2',1,120,0,14),('black',None,0,24),('shot','t1',1,132,6,0),('shot','t2',1,132,0,0),('shot','t3',1,120,0,0),('shot','t4',1,132,0,0),('shot','e2',1,108,0,0),('black',None,0,60),
('shot','h1',1,144,22,0),('shot','h3',1,144,0,0),('shot','bh',1,156,0,0),('shot','gal',1,216,20,0),('shot','w1',1,108,14,0)]
MONT=[('h1b',7,24),('v1',7,36),('h3b',9,30),('t3b',11,20),('bh',60,12),('e1',186,12),('t4',40,10),('gal',150,10),('h1',100,8),('w1',70,8),('t2',70,6),('h3',100,6),('r1',140,6),('w1',96,4)]
EDL+=[('shot',a,b,c,0,0) for a,b,c in MONT]
EDL+=[('black',None,0,72),('title','AFTER YOU',1,168),('black',None,0,24),('shot','d1',1,248,16,0),('end',None,0,132)]
EDL=[tuple(e)+(0,)*(6-len(e)) for e in EDL]
T=[];f=0
for e in EDL: T.append((f,e)); f+=e[3]
TOTAL=f
def at(n,k=0): return [a for a,e in T if e[1]==n][k]/FPS
def blk(i): return [a for a,e in T if e[0]=='black'][i]/FPS
ENDC=[a for a,e in T if e[0]=='end'][0]/FPS
MSTART=at('h1b'); MEND=blk(3); CUTS=[]; q=MSTART
for m in MONT: CUTS.append(q); q+=m[2]/FPS
if __name__=='__main__': print(TOTAL,TOTAL/FPS,[(e[1] or e[0],round(a/FPS,2)) for a,e in T],MSTART,MEND,sum(m[2] for m in MONT))
