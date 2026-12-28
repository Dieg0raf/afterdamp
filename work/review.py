# review.py shot out.jpg : a finished shot, graded as in the film: 6 frames on a sheet, and numbers for pops, flicker and crawl
import sys,os,cv2,numpy as np; sys.path.insert(0,'.')
from concurrent.futures import ThreadPoolExecutor
import v_edl as E,v_edit as V
s,o=sys.argv[1:3]; a=E.F(s); n=next(e[3] for e in E.EDL if e[1]==s)
def one(i):
    f=V.frame(a+i); return cv2.cvtColor(cv2.resize(f,(480,201),interpolation=cv2.INTER_AREA),6).astype(np.float32),(cv2.resize(f,(960,402),interpolation=cv2.INTER_AREA) if i in K else None)
K=[int(round(v)) for v in np.linspace(12,n-13,6)]
with ThreadPoolExecutor(4) as p: R=list(p.map(one,range(n)))
G=np.array([r[0] for r in R]); I=[r[1] for r in R if r[1] is not None]; cv2.imwrite(o,np.vstack([np.hstack(I[i:i+2]) for i in(0,2,4)]))
m=G.mean((1,2)); d=np.abs(np.diff(G,axis=0)).mean((1,2)); q=np.array([np.abs(cv2.GaussianBlur(G[i]-(G[i-1]+G[i+1])/2,(0,0),3)).max() for i in range(1,n-1)]); w=q[10:-10]
print(s,n,'light',m.min().round(1),m.max().round(1),'biggest step',d.max().round(1),'at',int(d.argmax()),'| pop median',np.median(w).round(1),'worst',w.max().round(1),'at',int(w.argmax())+11,'| light wobble',np.abs(np.diff(m,2))[10:-10].max().round(2))
