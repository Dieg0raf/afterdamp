# extra helpers for film 2: node maths, planets, star sky, monoliths, terrain, ship, astronaut, rover
from common import *
import common, numpy as np
def nd(t,ty,ins=(),**k):
    "node with inputs given positionally; sockets are linked, numbers are set"
    n=t.nodes.new('ShaderNode'+ty)
    for a,v in k.items(): setattr(n,a,v)
    for i,v in (ins.items() if isinstance(ins,dict) else enumerate(ins)):
        if v is None: continue
        if isinstance(v,bpy.types.NodeSocket): t.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    return n
class M:
    "tiny maths language over shader nodes"
    def __init__(s,t): s.t=t
    def m(s,op,*a,c=False): return nd(s.t,'Math',a,operation=op,use_clamp=c).outputs[0]
    def add(s,a,b): return s.m('ADD',a,b)
    def sub(s,a,b): return s.m('SUBTRACT',a,b)
    def mul(s,a,b): return s.m('MULTIPLY',a,b)
    def div(s,a,b): return s.m('DIVIDE',a,b)
    def pw(s,a,b): return s.m('POWER',a,b)
    def exp(s,a): return s.m('EXPONENT',a)
    def ss(s,a,lo,hi,o0=0.,o1=1.): return nd(s.t,'MapRange',[a,lo,hi,o0,o1],interpolation_type='SMOOTHSTEP').outputs[0]
    def dot(s,a,b): return nd(s.t,'VectorMath',[a,b],operation='DOT_PRODUCT').outputs['Value']
    def mix(s,f,a,b,bt='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=bt
        for i,v in((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,n.inputs[i])
            else: n.inputs[i].default_value=v if i==0 else (*v[:3],1)
        return n.outputs[2]
    def noise(s,vec,scale,detail=6,rough=.55,dist=0): n=nd(s.t,'TexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}); return n.outputs[0]
    def img(s,path,data=False,vec=None,ext='REPEAT'):
        n=s.t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(path,check_existing=True); n.extension=ext
        if data: n.image.colorspace_settings.name='Non-Color'
        if vec is not None: s.t.links.new(vec,n.inputs[0])
        return n
    def val(s,name,v=0.): n=s.t.nodes.new('ShaderNodeValue'); n.name=name; n.outputs[0].default_value=v; return n.outputs[0]
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); o=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); return m,m.node_tree,M(m.node_tree),o
def emitmat(name,col,st): m,t,q,o=newmat(name); t.links.new(nd(t,'Emission',[(*col,1),st]).outputs[0],o.inputs[0]); return m
def globe(name,R,m,nu=1024,nv=512,loc=(0,0,0)):
    "latitude/longitude sphere with exact map coordinates"
    lo=np.linspace(-np.pi,np.pi,nu+1); la=np.linspace(-np.pi/2,np.pi/2,nv+1); A,B=np.meshgrid(lo,la); V=np.stack([np.cos(B)*np.cos(A),np.cos(B)*np.sin(A),np.sin(B)],-1).reshape(-1,3)*R
    i=np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None]; F=np.stack([i,i+1,i+nu+2,i+nu+1],-1).reshape(-1,4); U=np.stack([(A+np.pi)/(2*np.pi),(B+np.pi/2)/np.pi],-1).reshape(-1,2)
    return npmesh(name,V,F,m,U,loc)
def npmesh(name,V,F,m,U=None,loc=(0,0,0),smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); k=F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(F),k,np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth))
    if U is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',U[F.ravel()].astype(np.float32).ravel())
    me.update(calc_edges=True); me.validate(); 
    if m: me.materials.append(m)
    o=link(bpy.data.objects.new(name,me)); o.location=loc; return o
def place(lat,lon,T,Nn):
    "rotation putting (lat,lon) at direction T with north pointing along Nn"
    a,b=math.radians(lat),math.radians(lon); g=Vector((math.cos(a)*math.cos(b),math.cos(a)*math.sin(b),math.sin(a))); n=Vector((-math.sin(a)*math.cos(b),-math.sin(a)*math.sin(b),math.cos(a))); e=n.cross(g)
    T=Vector(T).normalized(); Nn=Vector(Nn); Nn=(Nn-T*Nn.dot(T)).normalized(); E=Nn.cross(T); A=Matrix((g,n,e)).transposed(); B=Matrix((T,Nn,E)).transposed(); return (B@A.transposed()).to_euler()
def stars(st=1.0,rot=(0,0,0)):
    t=S_().world.node_tree; b=bgnode(); e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{R}/space/stars.exr'); c=nd(t,'TexCoord'); m=nd(t,'Mapping',[c.outputs['Generated']]); m.inputs['Rotation'].default_value=rot; t.links.new(m.outputs[0],e.inputs[0])
    q=M(t); g=nd(t,'VectorMath',[e.outputs[0],(.004,.004,.004)],operation='SUBTRACT').outputs[0]; g=nd(t,'VectorMath',[g,(0,0,0)],operation='MAXIMUM').outputs[0]; t.links.new(g,b.inputs[0]); b.inputs[1].default_value=st
def S_(): return common.S
def earthmat(sun,lights=1.0,day=1.0,wave=False):
    m,t,q,o=newmat('earth'); uv=nd(t,'TexCoord').outputs['UV']; g=nd(t,'NewGeometry'); sd=q.dot(g.outputs['Normal'],tuple(sun)); D=q.img(f'{R}/space/day8.jpg',vec=uv).outputs[0]; C=q.img(f'{R}/space/clouds_sss.jpg',True,uv).outputs[0]; NI=q.img(f'{R}/space/night.jpg',vec=uv).outputs[0]
    p=nd(t,'BsdfPrincipled'); cl=q.ss(C,.10,.85); base=q.mix(cl,q.mix(.12,D,(.05,.10,.22)),(.92,.94,.97)); t.links.new(base,p.inputs['Base Color']); blue=nd(t,'SeparateColor',[D]); sea=q.ss(q.sub(blue.outputs[2],blue.outputs[0]),.0,.10); t.links.new(q.add(q.mul(q.mul(sea,-.42),q.sub(1.,cl)),.85),p.inputs['Roughness'])
    if day!=1: pass
    nl=nd(t,'SeparateColor',[NI]); lum=q.m('MAXIMUM',q.sub(q.add(q.mul(nl.outputs[0],.75),q.mul(nl.outputs[1],.25)),.035),0.); lum=q.pw(lum,1.35); nm=q.ss(sd,.06,-.14); e=q.mul(q.mul(lum,nm),q.sub(1.,q.mul(cl,.62)))
    if wave:
        w=q.val('wave',0.); oc=nd(t,'TexCoord').outputs['Object']; n1=q.noise(oc,.035,3,.5); n2=q.noise(oc,.55,2,.6); ph=q.add(q.mul(n1,1.0),q.mul(n2,.55)); k=q.ss(q.sub(ph,w),-.03,.03); e=q.mul(e,k)
    em=nd(t,'Emission',[(1,1,1,1),q.mul(e,lights)]); t.links.new(q.mix(q.ss(lum,.02,.5),(1.,.52,.20),(1.,.80,.52)),em.inputs[0]); a=nd(t,'AddShader',[p.outputs[0],em.outputs[0]]); t.links.new(a.outputs[0],o.inputs[0]); return m
def atmo(R0,sun,H=.0055,k=1.0,blue=(.22,.48,1.),warm=(1.,.36,.10),Ra=1.035,loc=(0,0,0),night=.012):
    m,t,q,o=newmat('atmo'); g=nd(t,'NewGeometry'); c=q.m('ABSOLUTE',q.dot(g.outputs['Normal'],g.outputs['Incoming'])); b=q.mul(q.m('SQRT',q.sub(1.,q.mul(c,c))),Ra); h=q.sub(b,1.)
    outd=q.exp(q.div(q.m('MAXIMUM',h,0.),-H)); ind=q.add(q.mul(q.exp(q.div(q.m('MINIMUM',h,0.),.030)),.50),.05); d=q.m('MULTIPLY',outd,q.add(q.mul(q.ss(h,-.0015,.0),.5),q.mul(ind,1.0))); sl=q.sub(q.mul(c,Ra),q.m('SQRT',q.m('MAXIMUM',q.sub(1.,q.mul(b,b)),0.))); pt=nd(t,'VectorMath',[nd(t,'VectorMath',[g.outputs['Normal'],(Ra,Ra,Ra)],operation='MULTIPLY').outputs[0],nd(t,'VectorMath',{0:g.outputs['Incoming'],'Scale':sl},operation='SCALE').outputs[0]],operation='SUBTRACT').outputs[0]; pt=nd(t,'VectorMath',[pt],operation='NORMALIZE').outputs[0]; sd=q.dot(pt,tuple(sun)); day=q.add(q.ss(sd,-.17,.16),night); col=q.mix(q.ss(sd,-.10,.12),warm,blue)
    e=nd(t,'Emission',[col,q.mul(q.mul(d,day),k)]); f=q.sub(1.,g.outputs['Backfacing']); tr=nd(t,'BsdfTransparent'); e2=nd(t,'MixShader',[f,tr.outputs[0],None,None]); a=nd(t,'AddShader',[tr.outputs[0],e.outputs[0]]); t.links.new(a.outputs[0],e2.inputs[2]); t.links.new(e2.outputs[0],o.inputs[0]); return globe('atmo',R0*Ra,m,512,256,loc)
def sundisc(d,dist,r,st,col=(1,.93,.82)):
    m=emitmat('sun',col,st); o=globe('sun',r,m,48,24); o.location=Vector(d).normalized()*dist; o.visible_diffuse=o.visible_glossy=False; return o
def sunlamp(d,st,col=(1,.96,.9),ang=.0093):
    l=light('SUN',(0,0,0),st,col); l.data.angle=ang; l.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); return l
def terrain(name,size,n,fn,m,loc=(0,0,0)):
    x=np.linspace(-size/2,size/2,n); X,Y=np.meshgrid(x,x); Z=fn(X,Y); i=np.arange(n-1)[:,None]*n+np.arange(n-1)[None]; F=np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4); return npmesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),F,m,None,loc)
def fbm(X,Y,L,oct=6,seed=0,H=.55):
    "smooth value-noise fractal on arrays, period-free enough for terrain"
    from numpy.random import default_rng
    r=default_rng(seed); o=np.zeros_like(X); a=1.
    for i in range(oct):
        T=r.standard_normal((256,256)); u=X/L*2**i+r.uniform(0,99); v=Y/L*2**i+r.uniform(0,99); iu=np.floor(u).astype(int); iv=np.floor(v).astype(int); fu=u-iu; fv=v-iv; fu=fu*fu*fu*(fu*(fu*6-15)+10); fv=fv*fv*fv*(fv*(fv*6-15)+10); g=lambda i,j:T[(iv+j)%256,(iu+i)%256]
        o+=a*((g(0,0)*(1-fu)+g(1,0)*fu)*(1-fv)+(g(0,1)*(1-fu)+g(1,1)*fu)*fv); a*=H
    return o
def hazed(m,col,L,maxf=1.0,power=1.0):
    "aerial perspective: fade the finished surface to a colour with distance from camera"
    t=m.node_tree; q=M(t); o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; s=o.inputs[0].links[0].from_socket; z=nd(t,'CameraData').outputs['View Distance']; f=q.mul(q.sub(1.,q.exp(q.mul(q.pw(q.div(z,L),power),-1.))),maxf); lp=nd(t,'LightPath').outputs['Is Camera Ray']; f=q.mul(f,lp)
    e=nd(t,'Emission',[(*col,1) if not isinstance(col,bpy.types.NodeSocket) else col,1.]); x=nd(t,'MixShader',[f,s,e.outputs[0]]); t.links.new(x.outputs[0],o.inputs[0]); return m
def towers(pts,mb,ml,rnd,slit=.35,gap=0):
    "black monoliths with thin lit seams; pts=[(x,y,z,w,d,h)]"
    a=bmesh.new(); b=bmesh.new()
    for x,y,z,w,d,h in pts:
        box(a,(x,y,z+h/2),(w,d,h),0,w*.006)
        for sx,sy in((1,0),(-1,0),(0,1),(0,-1)):
            W=w if sy else d
            for k in range(rnd.choice((1,1,2))):
                u=rnd.uniform(-.40,.40)*W; hh=h*rnd.uniform(.25,.86); zc=z+h*.06+hh/2; s=slit
                if sx: box(b,(x+sx*(w/2),y+u,zc),(slit*.5,s,hh))
                else: box(b,(x+u,y+sy*(d/2),zc),(s,slit*.5,hh))
        for k in range(rnd.randint(2,6)): box(a,(x+rnd.uniform(-.35,.35)*w,y+rnd.uniform(-.35,.35)*d,z+h+w*.03),(w*.12,w*.2,w*.08))
    return obj('towers',a,[mb]),obj('seams',b,[ml])
def imp(n,drop=('Icosphere',)):
    b=set(bpy.data.objects); a0=set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'{R}/nasa3d/{n}.glb'); new=[o for o in bpy.data.objects if o not in b]; e=link(bpy.data.objects.new(n+'_root',None)); d={}
    for o in new:
        if o.name.split('.')[0] in drop: bpy.data.objects.remove(o); continue
        d[o.name]=o
        if o.parent is None: o.parent=e
    return e,d
def key(idb,path,ks):
    for f,v in ks: 
        tgt,p=(idb,path) if '.' not in path else (idb.path_resolve(path.rsplit('.',1)[0]),path.rsplit('.',1)[1]); setattr(tgt,p,v); tgt.keyframe_insert(p,frame=f)
