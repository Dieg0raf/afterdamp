import sys; sys.path.insert(0,'.')
from f2_kit import *
common.init(16,420,300,bloom=0); S=common.S; world((.75,.82,1),.9); light('SUN',(0,0,5),3.2,rot=(.8,.2,.6)); g=cube('g',(0,0,-.05),(900,900,.1),mat('g',(.25,.25,.25),.9)); c=cam(50,8,False); a=sys.argv[sys.argv.index('--')+1:]
for n in a:
    b=set(bpy.data.objects)
    try:
        if n.startswith('ph:'): lib(n[3:])
        else: bpy.ops.import_scene.gltf(filepath=f'dl/obj/glb/{n}.glb')
    except Exception as e: print('ERR',n,e); continue
    new=[o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); ms=[o for o in new if o.type=='MESH' and not o.hide_render]; P_=[o.matrix_world@Vector(q) for o in ms for q in o.bound_box]; lo=Vector([min(p[i] for p in P_) for i in range(3)]); hi=Vector([max(p[i] for p in P_) for i in range(3)]); d=hi-lo; r=max(d)
    print('GLB',n,[round(v,2) for v in lo],[round(v,2) for v in hi],len(ms),sum(len(o.data.polygons) for o in ms),[o.name[:18] for o in ms][:7]); m=(lo+hi)/2; g.location.z=lo.z-.05; c.location=m+Vector((r*1.15,-r*1.5,r*.55)); aim(c,m); c.data.clip_end=r*60; c.data.clip_start=r*.01
    S.render.filepath=f'{R}/stills/glb/{n.replace(":","_")}.png'; bpy.ops.render.render(write_still=True)
    for o in new: bpy.data.objects.remove(o)
