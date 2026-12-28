import bpy,bmesh,math,random,os,sys
from mathutils import Vector,Euler,noise,Matrix
R=os.path.dirname(os.path.abspath(__file__)); FPS=24
S=None
def init(samples=64,w=1440,h=604,view='AgX - Medium High Contrast',exposure=0,bloom=.35,bthr=1.0):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable('cycles')
    cp=bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type='METAL'; cp.refresh_devices()
    for d in cp.devices: d.use=d.type=='METAL'
    try: cp.kernel_optimization_level=os.environ.get('KOPT','OFF')
    except Exception as e: print('KOPT',e)
    S=s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='GPU'; c.samples=samples
    c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('ADT','.05')); c.volume_biased=True; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_prefilter='ACCURATE'
    try: c.denoising_use_gpu=True
    except Exception as e: print(e)
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.volume_bounces=0; c.transparent_max_bounces=8
    c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.5
    r.use_persistent_data=True; r.resolution_x=w; r.resolution_y=h; r.fps=FPS; r.use_motion_blur=True; r.motion_blur_shutter=.5
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.color_depth='16'; r.image_settings.compression=15
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=view
    except Exception as e: print(e)
    s.view_settings.exposure=exposure
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True
    comp(bloom,bthr); return s
def comp(b,thr):
    g=bpy.data.node_groups.new('comp','CompositorNodeTree'); S.compositing_node_group=g
    g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=g.nodes.new('CompositorNodeRLayers'); gl=g.nodes.new('CompositorNodeGlare'); ld=g.nodes.new('CompositorNodeLensdist'); o=g.nodes.new('NodeGroupOutput')
    gl.inputs['Type'].default_value='Bloom'; gl.inputs['Quality'].default_value='High'; gl.inputs['Threshold'].default_value=thr; gl.inputs['Strength'].default_value=b
    for k,v in (('Size',.6),('Maximum',30.0)):
        if k in gl.inputs: gl.inputs[k].default_value=v
    ld.inputs['Distortion'].default_value=.012; ld.inputs['Dispersion'].default_value=.008; ld.inputs['Fit'].default_value=True
    g.links.new(rl.outputs['Image'],gl.inputs['Image']); g.links.new(gl.outputs['Image'],ld.inputs['Image']); g.links.new(ld.outputs['Image'],o.inputs[0])
def bgnode(): return [n for n in S.world.node_tree.nodes if n.type=='BACKGROUND'][0]
def world(col=(0,0,0),st=1): b=bgnode(); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
def hdri(n,st=1,rot=0,tint=None):
    t=S.world.node_tree; b=bgnode(); e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{R}/assets/hdri/{n}.hdr')
    m=t.nodes.new('ShaderNodeMapping'); c=t.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value[2]=rot
    t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0])
    if tint:
        x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1)
        t.links.new(e.outputs[0],x.inputs[6]); t.links.new(x.outputs[2],b.inputs[0])
    else: t.links.new(e.outputs[0],b.inputs[0])
    b.inputs[1].default_value=st
def link(o): S.collection.objects.link(o); return o
def lib(n,skip=('wdg','cs_')):
    with bpy.data.libraries.load(f'{R}/assets/models/{n}/{n}.blend') as (a,b): b.objects=a.objects
    e=link(bpy.data.objects.new(n+'_E',None)); out=[]
    for o in b.objects:
        if not o or o.name.startswith(skip): continue
        link(o); out.append(o)
        if not o.parent: o.parent=e
    return e,out
def inst(objs,loc,rot=(0,0,0),sc=1):
    e=link(bpy.data.objects.new('i',None)); e.location=loc; e.rotation_euler=rot; e.scale=(sc,)*3
    for o in objs:
        if o.type!='MESH': continue
        c=link(bpy.data.objects.new(o.name,o.data)); c.matrix_basis=o.matrix_basis.copy(); c.parent=e
    return e
def P(m): return [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=None,es=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=P(m)
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if emit: p.inputs['Emission Color'].default_value=(*emit,1); p.inputs['Emission Strength'].default_value=es
    for a,v in k.items(): p.inputs[a].default_value=v
    return m
def grime(m,amt=.25,scale=8,bump=0):
    "break up roughness and colour with noise so nothing reads as clean CG"
    t=m.node_tree; p=P(m); c=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65
    t.links.new(c.outputs['Object'],n.inputs['Vector']); r=t.nodes.new('ShaderNodeMapRange'); b=p.inputs['Roughness'].default_value
    r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=max(.05,b-amt); r.inputs[4].default_value=min(1,b+amt)
    t.links.new(n.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Roughness'])
    x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; bc=p.inputs['Base Color'].default_value; x.inputs[6].default_value=bc
    x.inputs[7].default_value=(*[min(1,v*1.3+.035) for v in bc[:3]],1); t.links.new(n.outputs[0],x.inputs[0]); t.links.new(x.outputs[2],p.inputs['Base Color'])
    if bump:
        q=t.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.001; t.links.new(n.outputs[0],q.inputs['Height']); t.links.new(q.outputs[0],p.inputs['Normal'])
    return m
def tex(name,scale=1,rough_mul=1,tint=(1,1,1),bump=1,disp=0):
    m=bpy.data.materials.new(name+str(random.random())); m.use_nodes=True; t=m.node_tree; p=P(m); L=t.links.new
    c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(c.outputs['Object'],mp.inputs[0])
    def im(k,cs):
        for x in ('jpg','png'):
            f=f'{R}/assets/tex/{name}/{k}.{x}'
            if os.path.exists(f):
                n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f,check_existing=True); n.projection='BOX'; n.projection_blend=.1
                if cs: n.image.colorspace_settings.name='Non-Color'
                L(mp.outputs[0],n.inputs[0]); return n
    d=im('Diffuse',0); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); L(d.outputs[0],x.inputs[6]); L(x.outputs[2],p.inputs['Base Color'])
    r=im('Rough',1)
    if r: q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=rough_mul; L(r.outputs[0],q.inputs[0]); L(q.outputs[0],p.inputs['Roughness'])
    h=im('Displacement',1)
    if h and bump: b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=min(1,bump); b.inputs['Distance'].default_value=.02*bump; L(h.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal'])
    m['map']=mp.name; return m
def box(bm,c,s,mi=0,bev=0):
    "axis-aligned box, optionally chamfered; vertices are written directly so cost stays linear"
    h=[max(1e-6,v/2) for v in s]; e=min(bev,min(h)*.9); N=bm.verts.new
    if e<=0:
        v={(i,j,k):N((c[0]+i*h[0],c[1]+j*h[1],c[2]+k*h[2])) for i in(-1,1) for j in(-1,1) for k in(-1,1)}
        q=[((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((-1,1,-1),(-1,1,1),(1,1,1),(1,1,-1)),((-1,-1,-1),(-1,1,-1),(1,1,-1),(1,-1,-1)),((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
        for f in q: bm.faces.new([v[x] for x in f]).material_index=mi
        return
    v={}
    for sg in [(i,j,k) for i in(-1,1) for j in(-1,1) for k in(-1,1)]:
        for ax in range(3): v[sg,ax]=N([c[d]+sg[d]*(h[d] if d==ax else h[d]-e) for d in range(3)])
    fs=[]
    for ax in range(3):
        o=[d for d in range(3) if d!=ax]
        for s0 in(-1,1):
            r=[]
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): g=[0]*3; g[ax]=s0; g[o[0]]=a; g[o[1]]=b; r.append(v[tuple(g),ax])
            fs.append((r,[s0 if d==ax else 0 for d in range(3)]))
        for a in(-1,1):
            for b in(-1,1):
                g0=[0]*3; g0[o[0]]=a; g0[o[1]]=b; g1=list(g0); g0[ax]=-1; g1[ax]=1; g0=tuple(g0); g1=tuple(g1)
                fs.append(([v[g0,o[0]],v[g1,o[0]],v[g1,o[1]],v[g0,o[1]]],[0 if d==ax else g0[d] for d in range(3)]))
    for sg in {k[0] for k in v}: fs.append(([v[sg,0],v[sg,1],v[sg,2]],sg))
    for r,n in fs:
        if (r[1].co-r[0].co).cross(r[2].co-r[0].co).dot(Vector(n))<0: r=r[::-1]
        bm.faces.new(r).material_index=mi
def obj(name,bm,mats,loc=(0,0,0),rot=(0,0,0)):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=rot; return o
def cube(name,loc,size,m,rot=(0,0,0),bev=0):
    b=bmesh.new(); box(b,(0,0,0),size,0,bev); return obj(name,b,[m],loc,rot)
def scatter(name,pts,m,loc=(0,0,0),rot=(0,0,0),sub=1,smooth=True):
    "one mesh made of many small blobs; pts=[(x,y,z,(sx,sy,sz))]"
    t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=sub,radius=1); tv=[tuple(v.co) for v in t.verts]; t.verts.ensure_lookup_table(); tf=[[v.index for v in f.verts] for f in t.faces]; t.free(); V=[];F=[];k=len(tv)
    for i,(x,y,z,s) in enumerate(pts):
        V+=[(x+a*s[0],y+b*s[1],z+c_*s[2]) for a,b,c_ in tv]; F+=[[q+i*k for q in f] for f in tf]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(F)); o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=rot; return o
def light(kind,loc,energy,col=(1,1,1),size=.1,rot=(0,0,0),**k):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=col
    if kind=='AREA': l.size=size
    elif kind in('POINT','SPOT'): l.shadow_soft_size=size
    for a,v in k.items(): setattr(l,a,v)
    o=link(bpy.data.objects.new('l',l)); o.location=loc; o.rotation_euler=rot; return o
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(mm=35,f=2.8,dof=True):
    c=bpy.data.cameras.new('cam'); c.lens=mm; c.sensor_width=36; c.dof.use_dof=dof; c.dof.aperture_fstop=f; c.dof.aperture_blades=8; c.clip_start=.005; c.clip_end=60000
    o=link(bpy.data.objects.new('cam',c)); S.camera=o; return o
def lerp(a,b,t): return a+(b-a)*t
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def vl(a,b,t): return tuple(lerp(x,y,t) for x,y in zip(a,b))
def shake(t,amp,seed=0,freq=1.0): return Vector([noise.fractal(Vector((t*freq+seed*7.3,i*11.1,seed)),1.0,2.0,3)*amp for i in range(3)])
def lin(idb):
    a=idb.animation_data.action
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
def bake(n,fn,idbs):
    "fn(t seconds,u 0..1) sets values; idbs=[(id,[paths])]"
    for f in range(0,n+2):
        fn((f-1)/FPS,(f-1)/max(1,n-1))
        for i,ps in idbs:
            for p in ps: i.keyframe_insert(p,frame=f)
    for i in {id(x[0]):x[0] for x in idbs}.values(): lin(i)
def camrun(c,n,pos,look,focus=None,sh=(.0,.0),freq=.8,extra=None):
    prev=[None]
    def fn(t,u):
        p=Vector(pos(t,u))+shake(t,sh[0],1,freq); l=Vector(look(t,u))
        c.location=p; e=(l-p).to_track_quat('-Z','Y').to_euler(); s=shake(t,sh[1],2,freq); e=Euler((e.x+s.x,e.y+s.y*.6,e.z+s.z)); 
        if prev[0]: e.make_compatible(prev[0])
        prev[0]=e; c.rotation_euler=e
        fv=focus(t,u) if focus else (l-p).length
        c.data.dof.focus_distance=fv
        if extra: extra(t,u)
    bake(n,fn,[(c,['location','rotation_euler']),(c.data,['dof.focus_distance'])])
def volume(loc,size,dens,col=(1,1,1),aniso=.4):
    m=bpy.data.materials.new('vol'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); v=t.nodes.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=dens; v.inputs['Anisotropy'].default_value=aniso; t.links.new(v.outputs[0],o.inputs['Volume']); return cube('vol',loc,size,m)
def screen(m,rect,seq,n,strength,axis='XZ',start=0):
    "emit an image sequence from the prop's own screen glass, projected from the front; rect=(x0,x1,z0,z1) in object space"
    m=m.copy(); t=m.node_tree; L=t.links.new; p=P(m); c=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); L(c.outputs['Object'],s.inputs[0])
    def mr(k,a,b):
        q=t.nodes.new('ShaderNodeMapRange'); q.clamp=False; q.inputs[1].default_value=a; q.inputs[2].default_value=b; L(s.outputs[k],q.inputs[0]); return q
    u=mr(0,rect[0],rect[1]); v=mr(2,rect[2],rect[3]); j=t.nodes.new('ShaderNodeCombineXYZ'); L(u.outputs[0],j.inputs[0]); L(v.outputs[0],j.inputs[1])
    i=t.nodes.new('ShaderNodeTexImage'); i.extension='CLIP'; im=bpy.data.images.load(seq); i.image=im
    if n>1: im.source='SEQUENCE'; i.image_user.frame_duration=n; i.image_user.frame_start=1; i.image_user.frame_offset=start; i.image_user.use_auto_refresh=True
    L(j.outputs[0],i.inputs[0])
    g=t.nodes.new('ShaderNodeNewGeometry'); y=t.nodes.new('ShaderNodeMath'); y.operation='LESS_THAN'; y.inputs[1].default_value=rect[4] if len(rect)>4 else 0.0; L(s.outputs[1],y.inputs[0])
    k=t.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=strength; L(y.outputs[0],k.inputs[0])
    L(i.outputs[0],p.inputs['Emission Color']); L(k.outputs[0],p.inputs['Emission Strength']); return m
def go(n,out,frames=None):
    S.frame_start=1; S.frame_end=n
    if frames:
        for f in frames: S.frame_set(f); S.render.filepath=f'{R}/stills/{out}_{f:04d}.png'; bpy.ops.render.render(write_still=True)
    else:
        S.render.use_overwrite=False; S.render.use_placeholder=False; S.render.filepath=f'{R}/frames/{out}/f_####'; bpy.ops.render.render(animation=True)
