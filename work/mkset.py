# mkset.py outdir name=shot:frame:dir ... : graded frames as the film shows them, without text, under neutral names
import sys,cv2,numpy as np,ad_grade as G,v_edit as V,v_edl as E
for a in sys.argv[2:]:
    k,r=a.split('='); s,f,d=r.split(':'); f=int(f); c=cv2.imread('%s/%s/f_%04d.png'%(d,s,f),-1)[...,:3]; l=next(e[6] for e in E.EDL if e[1]==s); x=G.finish(c,l,f); t=V.TWEAK.get(s); x=t(x,f) if t else x; x=V.tone(x,s)
    cv2.imwrite('%s/%s.png'%(sys.argv[1],k),(np.clip(G.grain(np.clip(x,0,1),f,V.TONE[s][5] if s in V.TONE else .7),0,1)*255).astype(np.uint8))
