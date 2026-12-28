import cv2,numpy as np,f2_edit as E,time
from concurrent.futures import ThreadPoolExecutor
E.DRAFT=True; cv2.setNumThreads(1)
def load(r):
    with ThreadPoolExecutor(4) as ex: return np.array(list(ex.map(lambda i:cv2.cvtColor(cv2.resize(E.frame(i),(192,80),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(float)/255,r)))
t=time.time(); a=2150
base=load(range(a,2200)); print('base',round(time.time()-t),flush=True)
for mp,mg in [(1,1),(1.15,.9),(1.3,.8)]:
    E.MP['t3b']=mp;E.MG['t3b']=mg
    v=base.copy()
    if mp!=1: v[4:24]=load(range(2154,2174))
    d=np.diff(v**2.2,axis=0);L=v**2.2;f=((np.abs(d)>.10)&(np.minimum(L[1:],L[:-1])<.8)).mean((1,2))
    print(mp,mg,E.flashes(v),[(a+i+1,round(float(x),2)) for i,x in enumerate(f) if x>.18],round(time.time()-t),flush=True)
