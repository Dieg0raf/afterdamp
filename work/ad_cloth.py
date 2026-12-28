# real cloth for the period dresses: skirt and shawl are simulated over the moving actor, saved once, then played back in the render
# bake:  CLOTH=1 Blender -b -P ad_run.py -- ad_river d1 60
import hashlib
from ad_people import *
import common
from f2_kit import npmesh
ALL=[]; DIR=f'{R}/cache/cloth'
def tube(prof,nu,nv,amp=None,pl=40,seed=1,open_=0.):
    "cloth of revolution from (z,rx,ry,cx,cy) rows, evenly spaced along the cloth; amp = depth of the gathers top and bottom"
    P_=np.array(prof,float); l=np.concatenate([[0],np.cumsum(np.hypot(np.diff(P_[:,0]),np.diff(P_[:,1])))]); s=np.linspace(0,l[-1],nv); Q=np.stack([np.interp(s,l,P_[:,j]) for j in range(5)],-1); r=np.random.default_rng(seed); th=np.linspace(0,2*math.pi,nu,endpoint=False) if not open_ else np.linspace(-math.pi/2+open_,1.5*math.pi-open_,nu)
    w=np.interp(np.arange(pl+1),np.arange(pl+1),np.concatenate([[0],np.cumsum(r.uniform(.6,1.4,pl))])); w=w/w[-1]*2*math.pi; ph=np.interp(th%(2*math.pi),w,np.arange(pl+1))*2*math.pi; V=[]
    for i,(z,rx,ry,cx,cy) in enumerate(Q): a=0 if amp is None else amp[0]+(amp[1]-amp[0])*(i/(nv-1)); V.append(np.stack([cx+(rx+a*np.sin(ph))*np.cos(th),cy+(ry+a*np.sin(ph))*np.sin(th),np.full(nu,z)],-1))
    a=np.arange(nv-1)[:,None]*nu; j=np.arange(nu if not open_ else nu-1)[None]; F=np.stack([a+j,a+(j+1)%nu,a+nu+(j+1)%nu,a+nu+j],-1).reshape(-1,4); return np.concatenate(V),F
def key(a,part,n,seed): return hashlib.md5(repr((a['av'],a['cl'],round(a['ph'],3),n,part,seed,[round(v,3) for r in a.matrix_world for v in r])).encode()).hexdigest()[:14]
def pieces(av,part,seed,hoop=1.,loose=1.):
    p=rest(av,'Bip01 Pelvis'); s2=rest(av,'Bip01 Spine2'); nz=rest(av,'Bip01 Neck').z; hz=p.z+.10; x=p.x
    if part=='skirt': return tube([(hz+.05,.150,.120,x,p.y),(hz-.04,.215*hoop,.19*hoop,x,p.y+.01),(hz-.35,.31*hoop,.30*hoop,x,p.y+.03),(.45,.40*hoop,.40*hoop,x,p.y+.05),(.015,.47*hoop,.48*hoop,x,p.y+.06)],300,64,(.004,.030),44,seed),'Bip01 Pelvis',2
    if part=='under': return tube([(hz+.03,.132,.104,x,p.y),(hz-.05,.185*hoop,.16*hoop,x,p.y+.01),(hz-.35,.275*hoop,.265*hoop,x,p.y+.03),(.30,.37*hoop,.37*hoop,x,p.y+.05)],48,14),'Bip01 Pelvis',0
    return tube([(nz+.050,.070,.078,x,s2.y+.005),(nz+.012,.135*loose,.120*loose,x,s2.y+.015),(nz-.015,.250*loose,.185*loose,x,s2.y+.02),(nz-.10,.40*loose,.33*loose,x,s2.y+.025),(nz-.26,.56*loose,.48*loose,x,s2.y+.03),(nz-.40,.66*loose,.58*loose,x,s2.y+.035)],240,52,(.0,.022),19,seed,.05),'Bip01 Spine2',2
def garment(a,ms,av,part,m,n,seed,hoop=1.,loose=1.):
    "the finished piece if it has been simulated, else None (and it joins the list to bake)"
    k=key(a,part,n,seed); f=f'{DIR}/{k}.pc2'; (V,F),bone,pin=pieces(av,part,seed,hoop,loose)
    if not os.path.exists(f): ALL.append(dict(a=a,ms=ms,av=av,part=part,n=n,seed=seed,hoop=hoop,loose=loose,f=f)); print('NOTE cloth to bake',part,k); return None
    o=npmesh(part,V,F,m); q=o.modifiers.new('play','MESH_CACHE'); q.cache_format='PC2'; q.filepath=f; q.frame_start=1; q.interpolation='LINEAR'; s=o.modifiers.new('sub','SUBSURF'); s.levels=0; s.render_levels=1; t=o.modifiers.new('thick','SOLIDIFY'); t.thickness=.004; return o
def bake(limit=None):
    import struct,time
    os.makedirs(DIR,exist_ok=True); base=common.S; dg=None
    for it in ALL[:limit]:
        t0=time.time(); a,av,n=it['a'],it['av'],it['n']; S=bpy.data.scenes.new('sim'); S.render.fps=FPS; bpy.context.window.scene=S; S.gravity=(0,0,-9.81); obs=[a]+list(it['ms']); [S.collection.objects.link(o) for o in obs]; PRE=42
        def hold(bone,o):
            d=avatar(av); B=d['W']@d['arm'].data.bones[bone].matrix_local; e=bpy.data.objects.new('hold',None); S.collection.objects.link(e); k=e.constraints.new('COPY_TRANSFORMS'); k.target=a; k.subtarget=bone; [c.objects.unlink(o) for c in list(o.users_collection)]; S.collection.objects.link(o); o.parent=e; o.matrix_parent_inverse=Matrix(); o.matrix_basis=B.inverted()
        def coll(o,th=.008): c=o.modifiers.new('hit','COLLISION'); o.collision.thickness_outer=th; o.collision.thickness_inner=.03; o.collision.cloth_friction=8
        (V,F),bone,pin=pieces(av,it['part'],it['seed'],it['hoop'],it['loose']); nu=300 if it['part']=='skirt' else 240; o=npmesh('sim',V,F,None); hold(bone,o)
        if it['part']=='skirt': (Vu,Fu),b2,_=pieces(av,'under',1,it['hoop']); u=npmesh('under',Vu,Fu,None); hold(b2,u); coll(u,.006)
        else: [coll(m) for m in it['ms']]
        g=o.vertex_groups.new(name='pin'); g.add(list(range(nu*pin)),1.,'REPLACE'); c=o.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=7; s.mass=.32; s.tension_stiffness=s.compression_stiffness=18; s.shear_stiffness=6; s.bending_stiffness=.35; s.tension_damping=s.compression_damping=6; s.air_damping=1.6; s.vertex_group_mass='pin'; s.pin_stiffness=1.; q=c.collision_settings; q.use_collision=True; q.collision_quality=3; q.distance_min=.006; q.use_self_collision=it['part']=='shawl'; q.self_distance_min=.004; c.point_cache.frame_start=-PRE; c.point_cache.frame_end=n
        Zi=np.array(Matrix(a.matrix_world@avatar(av)['W'].inverted()).inverted()); out=[]
        for f in range(-PRE,n+1):
            S.frame_set(f)
            if f>=1: e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); w=np.empty(len(V)*3,np.float32); e.data.vertices.foreach_get('co',w); M_=np.array(e.matrix_world); w=w.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]; out.append(w.astype(np.float32))
        with open(it['f'],'wb') as h: h.write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,len(V),1.,1.,len(out))); [h.write(w.tobytes()) for w in out]
        z=out[-1]; print('NOTE baked',it['part'],os.path.basename(it['f']),len(out),'frames',round(time.time()-t0,1),'s  size',np.round(z.max(0)-z.min(0),2),'low',round(float(z[:,2].min()),2)); bpy.context.window.scene=base; bpy.data.scenes.remove(S)
