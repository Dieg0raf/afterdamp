# runner: Blender -b -P ad_run.py -- file shot all|f f f [spp] [WxH]
import sys,os; sys.path.insert(0,'.')
import importlib,time
a=sys.argv[sys.argv.index('--')+1:]; mod=importlib.import_module(a[0]); from ad_kit import *
import common
shot=a[1]; rest=a[2:]; WH=(1440,604); spp=None; tag=''
for x in list(rest):
    if x[0].isdigit() and 'x' in x: WH=tuple(int(v) for v in x.split('x')); rest.remove(x)
    elif x.startswith('spp'): spp=int(x[3:]); rest.remove(x)
    elif x.startswith('tag'): tag=x[3:]; rest.remove(x)
t0=time.time(); n=mod.build(shot,spp or 26,WH); print('BUILT',shot,n,round(time.time()-t0,1),'s objs',len(bpy.data.objects))
import json; import ad_kit; os.makedirs('cache/used',exist_ok=True); json.dump(dict(models=sorted({k[0] for k in ad_kit.TPL}),files=sorted({bpy.path.abspath(i.filepath) for i in bpy.data.images if i.filepath}|{bpy.path.abspath(v.filepath) for v in bpy.data.volumes if v.filepath}),actions=sorted(a.name for a in bpy.data.actions)[:200],arm=sorted(o.name for o in bpy.data.objects if o.type=='ARMATURE')),open(f'cache/used/{a[0]}_{shot}.json','w'))
S=common.S; S.frame_start=1; S.frame_end=n
if os.environ.get('FRAMES')=='frames2': from v_edl import NEED; n=NEED[shot]; S.frame_end=n
if os.environ.get('CLOTH'): import ad_cloth; ad_cloth.bake(int(os.environ['CLOTH']) or None); sys.stdout.flush(); os._exit(0)
import ad_hair; ad_hair.groom(shot)
if rest==['all']:
    S.render.use_overwrite=False; S.render.use_placeholder=False; S.render.filepath=f"{R}/{os.environ.get('FRAMES','frames')}/{shot}/f_####"; bpy.ops.render.render(animation=True)
elif rest and rest[0].startswith('every'):
    k=int(rest[0][5:]); S.render.use_overwrite=False
    for f in range(1,n+1,k):
        p=f"{R}/{os.environ.get('PREV','prev')}/{shot}/f_{f:04d}.png"
        if not os.path.exists(p): S.frame_set(f); S.render.filepath=p; bpy.ops.render.render(write_still=True)
elif rest and rest[0].startswith('range'):
    a_,b_=rest[0][5:].split('-'); D=f'{R}/ai/src/{shot}{tag}'; os.makedirs(D,exist_ok=True)
    for f in range(int(a_),int(b_)+1):
        p=f'{D}/f_{f:04d}.png'
        if not os.path.exists(p): S.frame_set(f); S.render.filepath=p; bpy.ops.render.render(write_still=True)
else:
    for f in rest: t1=time.time(); S.frame_set(int(f)); S.render.filepath=f'{R}/stills/{shot}{tag}_{int(f):04d}.png'; bpy.ops.render.render(write_still=True); print('FRAME',shot,f,round(time.time()-t1,1),'s')
