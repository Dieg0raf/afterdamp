import sys; sys.path.insert(0,'.')
from ad_kit import *
common.init(16,1500,560,bloom=.35,bthr=1.3); world((.01,.013,.02),1); cube('g',(0,0,-.05),(60,60,.1),mat('g',(.05,.04,.035),.35)); S=common.S; C=(0,-12,1.6)
flame('fire',(-6,0,-.1),3,43,1,C); flame('fire',(-3.4,0,-.1),3,60,1,C,hot=.6); flame('fire',(-.8,0,-.1),3,60,1,C,st=16,hot=.5,flip=True); flame('camp',(2.,0,-.1),3,70,1,C,smoke=.5); flame('camp',(5.4,0,-.1),4,40,1,C,smoke=.8,flip=True)
c=cam(30,8,False); c.location=C; aim(c,(0,0,1.7)); S.render.filepath=f'{R}/stills/t_fire.png'; bpy.ops.render.render(write_still=True)
