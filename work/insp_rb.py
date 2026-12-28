import sys; sys.path.insert(0,'.')
from f2_kit import *
import glob
common.init(16,1400,700)
def fbx(p):
    b=set(bpy.data.objects); a=set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=p,use_anim=True); return [o for o in bpy.data.objects if o not in b],[x for x in bpy.data.actions if x not in a]
o,_=fbx('dl/rb/Avatars/Adults/Male_Adult_04/Export/Male_Adult_04.fbx')
for x in o: print('OBJ',x.name,x.type,[round(v,3) for v in x.scale],[round(v,2) for v in x.rotation_euler],[round(v,2) for v in x.dimensions],len(x.data.polygons) if x.type=='MESH' else '',[m.name for m in x.data.materials] if x.type=='MESH' else '')
arm=[x for x in o if x.type=='ARMATURE'][0]; print('BONES',len(arm.data.bones),[b.name for b in arm.data.bones][:70])
for m in bpy.data.materials: print('MAT',m.name,[(n.image.name) for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
for f in sorted(glob.glob('dl/rb/Animations/*/*.fbx')):
    b,a=fbx(f); ar=[x for x in b if x.type=='ARMATURE'][0]; A=a[0] if a else None
    if A:
        fr=A.frame_range; 
        def root(fm): S_().frame_set(int(fm)); return (ar.matrix_world@ar.pose.bones['Bip01'].matrix).translation
        r0=root(fr[0]).copy(); r1=root(fr[1]).copy(); print('ANIM',f.split('/')[-1][:-8],[int(v) for v in fr],len(a),'root move',[round(v,2) for v in r1-r0],'slots',len(A.slots),'miss',len({q.name for q in ar.data.bones}-{q.name for q in arm.data.bones}),S_().render.fps)
    for x in b: bpy.data.objects.remove(x)
