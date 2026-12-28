import bpy,glob
for p in ['dl/vdb/fire01/Fire_01/embergen_fire_a_60.vdb']+sorted(glob.glob('dl/vdb/campfire/smallCampfire/smallCampfireVDB/*.vdb'))[60:61]+[x for x in sorted(glob.glob('dl/vdb/ground/ground_explosion/**/*.vdb',recursive=True)) ][20:140:40]:
    v=bpy.data.volumes.new('v'); import os; v.filepath=os.path.abspath(p); v.grids.load(); o=bpy.data.objects.new('o',v); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    print('VDB',p.split('/')[-1],[(g.name,g.data_type) for g in v.grids],[[round(q,2) for q in c] for c in (o.bound_box[0],o.bound_box[6])],os.path.getsize(p)//1000,'k')
