# pre-render volumes to EXR cards: RGB = flame light (white), A = smoke cover. pre_fire.py kind f0 f1 [w h]
import sys; sys.path.insert(0,'.')
from ad_kit import *
import common
a=sys.argv[sys.argv.index('--')+1:]; k=a[0]; f0,f1=int(a[1]),int(a[2])
W,H=dict(fire=(448,512),camp=(384,512),boom=(640,640),big=(768,768))[k]
common.init(24,W,H,bloom=0,view='None'); S=common.S; S.compositing_node_group=None; S.render.film_transparent=True; S.view_settings.view_transform='Raw'; S.cycles.use_denoising=True; S.render.use_motion_blur=False
i=S.render.image_settings; i.file_format='OPEN_EXR'; i.color_mode='RGBA'; i.color_depth='16'; world((0,0,0),0)
if k=='big': files=lambda f: sorted(__import__('glob').glob(f'sim/big/data/*{f:04d}.vdb'))[0]
c=cam(50,8,False); c.data.type='ORTHO'
if k=='big':
    v=bpy.data.volumes.new('f'); o=link(bpy.data.objects.new('f',v)); o.location=(-10,-6.3,0); c.data.ortho_scale=20; c.location=(0,-60,10.0); c.rotation_euler=(math.pi/2,0,0); sc=1
else:
    dim={'fire':120,'camp':176,'boom':200}[k]; e,o=fire(k,(0,0,0),2.,f0,1); v=o.data; c.data.ortho_scale=2.02*max(1,W/H); c.location=(0,-9,1.0); c.rotation_euler=(math.pi/2,0,0); v.materials.clear()
m,t,q,out=newmat('m'); fl=nd(t,'Attribute',attribute_name='flames' if k!='big' else 'flame').outputs['Fac']; dn=nd(t,'Attribute',attribute_name='density').outputs['Fac']; vp=nd(t,'VolumePrincipled'); vp.inputs['Density'].default_value=0; vp.inputs['Color'].default_value=(0,0,0,1)
K=dict(fire=(1.0,0),camp=(1.2,9.),boom=(1.6,3.2),big=(.16,.55))[k]; t.links.new(q.mul(q.pw(q.m('MAXIMUM',fl,0.),1.25),K[0]*3.),vp.inputs['Emission Strength'])
if k!='fire': t.links.new(q.mul(q.m('MAXIMUM',dn,0.),K[1]),vp.inputs['Density'])
t.links.new(vp.outputs[0],out.inputs['Volume']); v.materials.append(m); vol_settings(1.,512)
for f in range(f0,f1+1):
    p=f'{R}/cards/{k}/f_{f:04d}.exr'
    if os.path.exists(p): continue
    v.filepath=f'{R}/'+VB[k].format(f) if k!='big' else f'{R}/'+files(f); S.render.filepath=p; bpy.ops.render.render(write_still=True)
print('PREDONE',k)
