import sys; sys.path.insert(0,'.')
from ad_people import *
common.init(24,1800,760); world((.6,.7,.9),.8); light('SUN',(0,0,5),3,rot=(.7,.3,.4)); cube('g',(0,0,-.05),(60,60,.1),mat('g',(.2,.2,.2),.9))
L=[('Male_Adult_04','m_run_neutral_01',.2),('Male_Adult_07','m_walk_neutral_01',.3),('Male_Adult_12','m_run_fast_01',.1),('Male_Adult_18','m_crouch_idle',0),('Male_Adult_20','m_cheer_01',4),('Female_Adult_07','f_run_neutral_01',.5),('Female_Adult_09','f_walk_slow_01',.4),('Female_Adult_11','f_idle_neutral_01',0),('Male_Adult_15','m_walk_neutral_01',.6),('Wood_Male_01','m_work_mid',3),('Male_Adult_03','m_sit_chair_breathe_01',0)]
S=common.S
for i,(a,c,p) in enumerate(L):
    A,ms=person(a,c,((i-5)*1.15,0,0),0,24,p,travel=False); S.frame_set(1); z=[]
    for f in (1,6,12,18): S.frame_set(f); z.append(round(lowest(A,ms),3))
    print('LOW',a,c,z)
S.frame_set(6); c=cam(40,8,False); c.location=(0,-12,1.7); aim(c,(0,0,.9)); S.render.filepath=f'{R}/stills/t_people.png'; bpy.ops.render.render(write_still=True)
