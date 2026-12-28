import sys; sys.path.insert(0,'.')
from ad_kit import *
import common
common.init(4,64,64)
for n in ('car80',):
    T=template(n,CAR[n],0,yaw=CARYAW[n],drop=('badge','BADGE','Numberplate')); print('SIZE',n,[round(v,2) for v in T[1]])
    for me,mw,nm,ms in T[0]:
        v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); M_=np.array(mw); v=v@M_[:3,:3].T+M_[:3,3]
        print('PART',nm,len(v),v.min(0).round(2),v.max(0).round(2),[m.name if m else None for m in ms])
