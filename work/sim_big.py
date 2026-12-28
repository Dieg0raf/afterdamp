# building-size fire: smoke and flame simulation, baked to VDB on the CPU
import bpy,math,random,os,sys
R=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_start=1; S.frame_end=150; S.render.fps=24; r=random.Random(4)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,10)); D=bpy.context.object; D.scale=(20,12,20); bpy.ops.object.transform_apply(scale=True); m=D.modifiers.new('f','FLUID'); m.fluid_type='DOMAIN'; d=m.domain_settings; d.domain_type='GAS'; d.resolution_max=176; d.use_adaptive_domain=False; d.time_scale=1.; d.cfl_condition=4; d.alpha=.9; d.beta=2.2; d.vorticity=.35; d.burning_rate=.62; d.flame_smoke=1.1; d.flame_vorticity=.75; d.flame_max_temp=3.2; d.flame_ignition=1.4; d.use_dissolve_smoke=True; d.dissolve_speed=95; d.cache_type='ALL'; d.cache_directory=f'{R}/sim/big'; d.cache_frame_start=1; d.cache_frame_end=150; d.cache_data_format='OPENVDB'; d.openvdb_cache_compress_type='ZIP' if hasattr(d,'openvdb_cache_compress_type') else None
for s in('front','back','left','right','top'): setattr(d,f'use_collision_border_{s}',False)
for i in range(16):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r.uniform(.35,.95),location=(r.uniform(-4.2,4.2),r.uniform(-1.6,1.6),r.uniform(.4,1.4))); o=bpy.context.object; q=o.modifiers.new('f','FLUID'); q.fluid_type='FLOW'; f=q.flow_settings; f.flow_type='FIRE'; f.flow_behavior='INFLOW'; f.fuel_amount=1.; f.temperature=1.8; f.use_initial_velocity=True; f.velocity_coord=(r.uniform(-.6,.6),0,r.uniform(.5,2.2))
    for k in range(1,151,6): f.fuel_amount=max(.0,r.gauss(1.05,.5)); f.keyframe_insert('fuel_amount',frame=k)
bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,4)); T=bpy.context.object.field; T.strength=5; T.size=2.2; T.noise=2
bpy.ops.object.effector_add(type='WIND',location=(-8,0,2),rotation=(0,math.pi/2,0)); bpy.context.object.field.strength=.9
bpy.context.view_layer.objects.active=D; D.select_set(True)
with bpy.context.temp_override(object=D,active_object=D,scene=S): print(bpy.ops.fluid.bake_all())
print('SIMDONE')
