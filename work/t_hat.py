import sys; sys.path.insert(0,'.')
from ad_old import *
common.init(16,1700,720,bloom=0); omats(); world((.6,.7,.9),.6); light('SUN',(0,0,5),3,rot=(.9,.3,.5)); cube('g',(0,0,-.05),(60,60,.1),mat('g',(.2,.2,.2),.9)); S=common.S
D=(.35,.33,.33); L=[('Wood_Male_01','m_idle_neutral_01','slouch',0),('Business_Male_06','m_walk_neutral_01','bowler',0),('Gardener_Male_01','m_idle_neutral_03','leather',1),('Male_Adult_15','m_walk_slow_01','cone',2),('Male_Adult_15','m_walk_neutral_01','slouch',2),('Male_Adult_10','m_idle_neutral_01','slouch',1),('Male_Adult_07','m_walk_slow_01','bowler',1)]
for i,(av,c,h,k) in enumerate(L):
    fn=aim_arms(-1,'R',62,-12) if k==1 else None
    a,ms=person(av,c,((i-3)*1.3,0,0),[0,math.pi,0,2.6,3.0,2.5,.4][i],1,.4,tint=(.12,.15,.24) if k==2 else D,fn=fn); hat(a,av,h)
    if k==2: queue(a,av); bundle(a,av,i)
    if k==1: torch_flame(torch(a,av,'R'),1)
c=cam(42,8,False); c.location=(0,-10,1.7); aim(c,(0,0,.95)); S.render.filepath=f'{R}/stills/t_hat.png'; bpy.ops.render.render(write_still=True)
