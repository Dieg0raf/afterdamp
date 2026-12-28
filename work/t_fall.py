# quick look at the falling figure: flat grey, no lighting, seen from the film camera and from the side
import sys,os; sys.path.insert(0,'.')
import v_syc,common
from ad_kit import *
from ad_people import *
from ad_syc import people
n=96; common.init(4,720,300)
exec(open('t_fall_cast.py').read())
S=common.S; S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.show_shadows=False; S.display.shading.color_type='SINGLE'; S.display.shading.single_color=(.25,.25,.25); S.world=None if False else S.world
cube('g',(0,30,-.0),(30,60,.04),mat('g',(.5,.5,.5),.9))
w=[(o.name) for o in bpy.data.objects if o.type=='MESH']; S.display.shading.color_type='OBJECT'
for o in bpy.data.objects:
    if o.type=='MESH': o.color=(.75,.7,.6,1) if o.name.startswith('g') else (.05,.05,.06,1)
c=cam(60,16); S.render.resolution_x=720; S.render.resolution_y=360; S.render.image_settings.file_format='PNG'
for f in [int(v) for v in sys.argv[sys.argv.index('--')+1].split(',')]:
    S.frame_set(f); p=cast[0][0].matrix_world.translation
    for k,(loc,lens) in dict(a=((-.35,.6,.82),190),b=((1.2,20.,5.),60)).items():
        c.location=loc; c.data.lens=lens; c.data.dof.use_dof=False; c.rotation_euler=(Vector((.9,29.5,.75))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'cache/fall/{k}_{f:03d}.png'; bpy.ops.render.render(write_still=True)
for f in (10,34,46,96): S.frame_set(f); print('LOW',f,round(lowest(*cast[0]),3),parts_low(*cast[0],.02))
