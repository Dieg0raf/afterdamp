# a piece of heavy cotton dropped on the ground: real cloth simulation, saved once as a mesh (cache/drop_<k>.npz)
import bpy,sys,math,random,numpy as np
from mathutils import Vector,noise
for k,(w,h,seed) in enumerate(((1.05,.80,3),(.80,.62,8))):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_start=1; S.frame_end=70; S.gravity=(0,0,-9.81)
    nx,ny=68,52; r=random.Random(seed); V=[]; F=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx-.5,j/ny-.5; x=u*w*.46+.10*noise.noise(Vector((v*3.1,seed,0))); y=.13*math.sin(u*17+seed)*(.6+.4*math.sin(v*5))+.03*noise.noise(Vector((u*6,v*6,seed))); V.append((x,y+v*h*.34,.10+(v+.5)*h*.72+.03*noise.noise(Vector((u*5,v*5,seed+9)))))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me=bpy.data.meshes.new('c'); me.from_pydata(V,[],F); o=bpy.data.objects.new('c',me); S.collection.objects.link(o)
    c=o.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=6; s.mass=.35; s.tension_stiffness=s.compression_stiffness=20; s.shear_stiffness=8; s.bending_stiffness=.6; s.air_damping=1.2; q=c.collision_settings; q.collision_quality=3; q.distance_min=.004; q.use_self_collision=True; q.self_distance_min=.006; q.self_friction=8; q.friction=20; c.point_cache.frame_start=1; c.point_cache.frame_end=70
    g=bpy.data.meshes.new('g'); g.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('g',g); S.collection.objects.link(go); m=go.modifiers.new('col','COLLISION'); go.collision.thickness_outer=.004; go.collision.cloth_friction=40
    for f in range(1,71): S.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); P=np.array([v.co[:] for v in e.data.vertices]); print('DROP',k,P.min(0).round(3),P.max(0).round(3),flush=True); np.savez(f'cache/drop_{k}.npz',v=P,f=np.array(F))
