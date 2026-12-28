# line-up of props under one warm light: t_props.py -- out.png name[:ph] ...
import sys,os; sys.path.insert(0,'.')
from ad_kit import *
import common
a=sys.argv[sys.argv.index('--')+1:]; common.init(16,1920,1080,exposure=.2,bloom=.1); world((.01,.012,.016),1); L=a[1:]; c_=6
for i,n in enumerate(L):
    nm,ph=(n.split(':')+[''])[:2]
    try:
        ax=0; T=template(nm,None,0,ph=='ph'); d=max(T[1]); put_(T,((i%c_)*1.25,0,-(i//c_)*1.25),.5,1/d); print('NOTE',nm,[round(v,3) for v in T[1]],len(T[0]),[x[2][:20] for x in T[0]][:8])
    except Exception as e: print('NOTE FAIL',nm,str(e)[:90])
R_=(len(L)-1)//c_; l=light('AREA',(-2,-5,3),500,(1,.75,.5),1.); aim(l,(3,0,-1.5)); l=light('AREA',(9,-3,2),160,(.6,.75,1),1.); aim(l,(3,0,-1.5)); c=cam(50,16,False); c.location=(3.1,-11.2,-R_*.62+.55); aim(c,(3.1,0,-R_*.62+.45)); common.S.render.filepath=f'{R}/{a[0]}'; bpy.ops.render.render(write_still=True)
