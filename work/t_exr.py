import bpy,numpy as np,glob,os
for f in ['cards/fire/f_0043.exr','cards/fire/f_0060.exr']:
    i=bpy.data.images.load(os.path.abspath(f)); a=np.array(i.pixels[:]).reshape(-1,4); print('EXR',f,a.max(0).round(2),np.percentile(a[a[:,0]>.01][:,0],[10,50,90,99]).round(2))
for p in sorted(glob.glob('sim/big/data/*.vdb'))[70:74]:
    v=bpy.data.volumes.new('v'); v.filepath=os.path.abspath(p); v.grids.load(); o=bpy.data.objects.new('o',v); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); print('VDB',p,[(g.name) for g in v.grids],[[round(q,2) for q in c] for c in (o.bound_box[0],o.bound_box[6])],os.path.getsize(p)//1000)
