# close look at strand hair from behind: t_hair.py -- out.png Avatar ...
import sys; sys.path.insert(0,'.')
from ad_hair import *
a=sys.argv[sys.argv.index('--')+1:]; common.init(32,1800,460,exposure=.2); w=bgnode(); w.inputs[0].default_value=(.05,.06,.08,1); w.inputs[1].default_value=1.; N=a[1:]
for i,av in enumerate(N): x=(i-(len(N)-1)/2)*.50; p,ms=person(av,'m_idle_neutral_01' if not av.startswith(('F','Business_F')) else 'f_idle_neutral_01',(x,0,0),math.radians(200-12*i),1); hair(p,ms,av)
k=light('AREA',(-2.5,2.0,3.2),220,(1,.93,.82),1.); aim(k,(0,0,1.55)); k=light('AREA',(2.5,-2.,2.6),60,(.7,.8,1.),1.); aim(k,(0,0,1.55)); k=light('AREA',(-1.2,-3.,3.0),90,(1,.95,.88),.8); aim(k,(0,0,1.6)); c=cam(50,4.); c.data.dof.use_dof=False; c.location=(0,-3.6,1.66); aim(c,(0,0,1.60)); common.S.frame_set(1); common.S.render.filepath=a[0]; bpy.ops.render.render(write_still=True)
