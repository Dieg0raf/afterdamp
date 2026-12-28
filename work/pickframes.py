# frames for the two outside checks: film/NN.png in order with words, photo/NN.png shuffled without words
import os,sys,random,cv2,numpy as np; os.environ.update(DRAFT='1',NOMARK='1'); import v_edit as V,v_edl as E
S=sys.argv[1]; n=0; key=[]; L=[]
for f0,e in E.T:
    k,s,st,ln=e[:4]
    if k=='shot':
        fr=sorted(int(q[2:6]) for q in os.listdir(f'prev3/{s}')); fr=[q for q in fr if q<st+ln]; want=[.45] if ln<110 else [.33,.82]
        if s=='m7': want=[.35,.80]
        pk=sorted({min(fr,key=lambda q:abs(q-(st+ln*w))) for w in want}); L+=[(f0+q-st,s,q) for q in pk]
    elif k=='title': L.append((f0+70,s,0))
    elif k=='end' and s=='E1': L.append((f0+60,s,0))
for i,s,q in L: n+=1; cv2.imwrite(f'{S}/film/{n:02d}.png',cv2.resize(V.frame(i),(1440,603),interpolation=cv2.INTER_AREA)); key.append(f'{n:02d} {s} {q} {i/24:.1f}s')
open('cache/film_key.txt','w').write('\n'.join(key)); print('\n'.join(key))
P=[(s,q) for i,s,q in L if q]; seen={}; [seen.setdefault(s,q) for s,q in P]; P=[('AY1',0),('AY2',0)]+list(seen.items()); random.Random(77).shuffle(P); kk=[]
for j,(s,q) in enumerate(P,1):
    if s.startswith('AY'): im=cv2.imread(f"{S}/v3/{'16' if s=='AY1' else '17'}.png")
    else: f0=E.F(s); im=V.frame(f0+q-1,False)
    cv2.imwrite(f'{S}/photo/{j:02d}.png',cv2.resize(im,(1440,603),interpolation=cv2.INTER_AREA)); kk.append(f'{j:02d} {s} {q}')
open('cache/photo_key.txt','w').write('\n'.join(kk))
