# AFTERDAMP scene kit: cars, fire, buildings, ground, plants, haze
from ad_people import *
import ad_people, common
rnd=random.Random(7)
VB=dict(fire='dl/vdb/fire01/Fire_01/embergen_fire_a_{}.vdb',camp='dl/vdb/campfire/smallCampfire/smallCampfireVDB/smallCampfire_{:04d}.vdb',boom='dl/vdb/ground/ground_explosion/ground_explosion_VDB/ground_explosion_{:04d}.vdb')
def glb(n):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{R}/dl/obj/glb/{n}.glb'); new=[o for o in bpy.data.objects if o not in b]; bpy.context.view_layer.update(); return new
def bounds(ms):
    P_=[o.matrix_world@Vector(q) for o in ms for q in o.bound_box]; return Vector([min(p[i] for p in P_) for i in range(3)]),Vector([max(p[i] for p in P_) for i in range(3)])
TPL={}
def template(n,size=None,axis=0,ph=False,keep=None,drop=(),yaw=0,base=True):
    "load a prop once, bake to flat list of (mesh, matrix) normalised: sitting on z=0, centred, longest `axis` = size metres"
    k=(n,size,keep,yaw)
    if k in TPL: return TPL[k]
    if ph: _,new=lib(n); bpy.context.view_layer.update()
    else: new=glb(n)
    ms=[o for o in new if o.type=='MESH' and not o.name.startswith(('Icosphere',)) and (keep is None or (keep(o) if callable(keep) else keep in o.name)) and not any(d in o.name for d in drop)]; Y=Matrix.Rotation(yaw,4,'Z'); 
    for o in ms: o['mw']=[v for r in (Y@o.matrix_world) for v in r]
    pts=[(Y@o.matrix_world)@Vector(q) for o in ms for q in o.bound_box]; lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); s=size/(hi-lo)[axis] if size else 1.; c=(lo+hi)/2; N=Matrix.Scale(s,4)@Matrix.Translation((-c.x,-c.y,-lo.z if base else -c.z)); out=[(o.data,N@Y@o.matrix_world,o.name,[m for m in o.data.materials]) for o in ms]
    for o in new: bpy.data.objects.remove(o)
    TPL[k]=(out,(hi-lo)*s); return TPL[k]
def put_(T,loc,yaw=0,sc=1,rot3=None,parent=None):
    e=link(bpy.data.objects.new('grp',None)); e.location=loc; e.rotation_euler=rot3 or (0,0,yaw); e.scale=(sc,)*3 if not isinstance(sc,tuple) else sc; e['parts']=0; L=[]
    for me,mw,nm,_ in T[0]: o=link(bpy.data.objects.new(nm,me)); o.parent=e; o.matrix_basis=mw; L.append(o)
    if parent: e.parent=parent
    return e,L
def dark(m,v=.0): pass
def darken_all(mats,mul=(.6,.6,.6),rough=None):
    for m in mats:
        if not m or not m.use_nodes or m.get('dk'): continue
        m['dk']=1; t=m.node_tree; q=M(t)
        for p in [n for n in t.nodes if n.type=='BSDF_PRINCIPLED']:
            s=p.inputs['Base Color']; src=s.links[0].from_socket if s.links else tuple(s.default_value)[:3]; t.links.new(q.mix(1.,src,mul,'MULTIPLY'),s)
            if rough is not None:
                for l in list(p.inputs['Roughness'].links): t.links.remove(l)
                p.inputs['Roughness'].default_value=rough
CAR=dict(car80=5.2,car80b=4.95,car86=4.45,car88=4.9,car83=4.55,car10=4.5,wagon80=5.1,suvg=4.4)
CARYAW=dict(car80=0,car80b=math.pi,car86=math.pi,car88=math.pi,car83=math.pi,car10=math.pi,wagon80=math.pi,suvg=math.pi)
def autoglass():
    "car glass at night: dark tint, a mirror at shallow angles, a film of dust and wiper haze that catches the lamps"
    m=bpy.data.materials.get('carglass')
    if m: return m
    m,t,q,o=newmat('carglass'); c=nd(t,'TexCoord').outputs['Object']; n=q.noise(c,5.,7,.65); f=q.noise(c,60.,4,.6); tr=nd(t,'BsdfTransparent',[(.50,.555,.535,1)]); gl=nd(t,'BsdfAnisotropic',{'Color':(.95,.97,1.,1),'Roughness':q.add(.025,q.mul(q.ss(n,.45,.75),.16))}); df=nd(t,'BsdfDiffuse',[(.30,.27,.23,1)]); fr=nd(t,'Fresnel',{'IOR':1.75}).outputs[0]; a=nd(t,'MixShader',[q.add(.015,q.mul(q.ss(q.add(q.mul(n,.7),q.mul(f,.3)),.42,.70),.085)),tr.outputs[0],df.outputs[0]]); mx=nd(t,'MixShader',[q.m('MINIMUM',q.mul(fr,1.25),1.),a.outputs[0],gl.outputs[0]]); t.links.new(mx.outputs[0],o.inputs[0]); return m
def stance(T,drop=.075):
    "this model comes with its front wheels turned and its body high: straighten the wheels and let the body down on its springs"
    for i,(me,mw,nm,ms) in enumerate(T[0]):
        if nm.startswith('Wheel'):
            v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); M_=np.array(mw); v=v.reshape(-1,3)@M_[:3,:3].T+M_[:3,3]; c=(v.min(0)+v.max(0))/2
            if v[:,1].max()-v[:,1].min()<.3: continue
            w=lambda a:np.ptp((v-c)@np.array([-math.sin(a),math.cos(a),0])); a=min(np.radians(np.arange(-40,40.5,.5)),key=w); C=Matrix.Translation(Vector(c.tolist())); inw=-.07*(1 if c[1]>0 else -1)
            T[0][i]=(me,Matrix.Translation((0,inw,0))@C@Matrix.Rotation(-a,4,'Z')@C.inverted()@mw,nm,ms); print('NOTE wheel',nm,'turned back',round(math.degrees(a),1),'width',round(float(w(a)),2))
        elif 'uspension' not in nm.lower(): T[0][i]=(me,Matrix.Translation((0,0,-drop))@mw,nm,ms)
def lampglass():
    "a headlamp that is off: a fluted lens over a silvered bowl, so it still picks up the street"
    m=bpy.data.materials.get('lampoff')
    if m: return m
    m,t,q,o=newmat('lampoff'); c=nd(t,'TexCoord').outputs['Object']; w=nd(t,'TexWave',{'Scale':34.,'Distortion':.03}); t.links.new(c,w.inputs[0]); b=nd(t,'Bump',{'Strength':.5,'Distance':.01,'Height':w.outputs[1]}); g=nd(t,'BsdfAnisotropic',{'Color':(.72,.72,.70,1),'Roughness':q.add(.16,q.mul(q.ss(q.noise(c,9.,6,.6),.4,.7),.2))}); t.links.new(b.outputs[0],g.inputs['Normal']); t.links.new(g.outputs[0],o.inputs[0]); return m
def isglass(m): k=m.name.lower(); return 'glass' in k and 'light' not in k and 'rim' not in k and k!='carglass'
def plateblank():
    "a number plate too dirty and too far away to read: pale, scuffed, a band of smudges where the letters are. no real plate"
    m=bpy.data.materials.get('plateblank')
    if m: return m
    m,t,q,o=newmat('plateblank'); g=nd(t,'NewGeometry').outputs['Position']; b=q.ss(q.noise(g,34.,3,.5),.50,.56); d=q.ss(q.noise(g,9.,7,.7),.35,.7); p=nd(t,'BsdfPrincipled',{'Base Color':q.mix(q.mul(b,.75),q.mix(d,(.52,.52,.49),(.24,.21,.17)),(.03,.04,.10)),'Roughness':.42}); t.links.new(p.outputs[0],o.inputs[0]); return m
def car(n,loc,yaw,paint=None):
    """parked or moving car, nose along +X at yaw 0 (checked in t_car), wheels on z=0. paint=(r,g,b) replaces the body colour"""
    T=template(n,CAR[n],0,yaw=CARYAW[n],drop=('badge','BADGE'))
    if n=='car80' and not T[0][0][2].startswith('ok_'): stance(T); T[0][0]=(T[0][0][0],T[0][0][1],'ok_'+T[0][0][2],T[0][0][3])
    mats=[m for x in T[0] for m in x[3] if m]
    if paint:
        T=([(x[0].copy(),x[1],x[2],x[3]) for x in T[0]],T[1]); done={}
        for me,_,nm,ms in T[0]:
            for i,m in enumerate(me.materials):
                if m and any(k in m.name.lower() for k in('body','paint','colour_body')) and not any(k in m.name.lower() for k in ('bottom','badge')):
                    if m.name not in done:
                        c=m.copy(); done[m.name]=c; p=P(c); t=c.node_tree; s=p.inputs['Base Color']
                        if s.links and n in('car83','car10','suvg'): t.links.new(M(t).mix(.85,s.links[0].from_socket,paint,'MIX'),s)
                        else:
                            for l in list(s.links): t.links.remove(l)
                            s.default_value=(*paint,1)
                        for l in list(p.inputs['Roughness'].links): t.links.remove(l)
                        p.inputs['Metallic'].default_value=.45; p.inputs['Coat Weight'].default_value=1.; p.inputs['Coat IOR'].default_value=1.6
                        nz=nd(t,'TexNoise',{'Scale':3.,'Detail':8.}); r=nd(t,'MapRange',[nz.outputs[0],.35,.75,.26,.42]); t.links.new(r.outputs[0],p.inputs['Roughness']); r2=nd(t,'MapRange',[nz.outputs[0],.45,.72,.025,.16]); t.links.new(r2.outputs[0],p.inputs['Coat Roughness']) # polish, with dull patches of road dust
                    me.materials[i]=done[m.name]
    for me,_,nm,ms in T[0]:
        if 'umberplate' in nm:
            for i in range(len(me.materials)): me.materials[i]=plateblank() if n!='car80' else (bpy.data.materials.get('noplate') or mat('noplate',(.012,.012,.013),.45)) # the moving car has no front plate
            continue
        for i,m in enumerate(me.materials):
            if m and isglass(m): me.materials[i]=autoglass()
            elif m and 'lights_glass' in m.name and nm.startswith('Headlight'): me.materials[i]=lampglass()
    return put_(T,loc,yaw)
def fire(kind,loc,h,frame0=20,n=1,st=6.,smoke=1.5,rot=(0,0,0),sx=1.,temp=(1.,.30,.05),rate=1.,loop=None,start=1):
    "EmberGen volume (CC0) as a flame h metres tall; one volume data-block per frame offset"
    p={'fire':(0,100),'camp':(0,190),'boom':(1,200)}[kind]; v=bpy.data.volumes.new('fire'); o=link(bpy.data.objects.new('fire',v)); dim={'fire':(120,120,120),'camp':(128,128,176),'boom':(184,216,200)}[kind]; k=h/dim[2]
    v.filepath=f'{R}/'+VB[kind].format(frame0); 
    if n>1: v.is_sequence=True; v.frame_start=start; v.frame_duration=p[1]-frame0; v.frame_offset=frame0-1 if kind!='camp' else frame0-1; v.sequence_mode='REPEAT'
    o.scale=(k*sx,k*sx,k); o.rotation_euler=rot; base={'fire':(-5,-29,-129),'camp':(-8,151,-160),'boom':(0,0,-160)}[kind]; e=link(bpy.data.objects.new('firepivot',None)); e.location=loc; e.rotation_euler=rot; o.rotation_euler=(0,0,0); o.parent=e; o.location=(-base[0]*k*sx,-base[1]*k*sx,-base[2]*k)
    m,t,q,out=newmat('firemat'); a=nd(t,'Attribute',attribute_name='flames'); d=nd(t,'Attribute',attribute_name='density' if kind!='fire' else 'temperature'); f=a.outputs['Fac']; s=1/k
    ramp=t.nodes.new('ShaderNodeValToRGB'); r=ramp.color_ramp; r.elements[0].position=.0; r.elements[0].color=(.0,.0,.0,1); r.elements[1].position=1.; r.elements[1].color=(1.,.72,.34,1)
    for pos,c in((.08,(.30,.018,.0,1)),(.35,(1.,.16,.012,1)),(.7,(1.,.42,.09,1))): x=r.elements.new(pos); x.color=c
    t.links.new(q.mul(f,1.),ramp.inputs[0]); vs=nd(t,'VolumePrincipled'); vs.inputs['Color'].default_value=(.05,.045,.04,1); t.links.new(q.mul(q.ss(d.outputs['Fac'],.02,.6),smoke/h if kind!='fire' else .15/h),vs.inputs['Density']); vs.inputs['Anisotropy'].default_value=.2; t.links.new(ramp.outputs[0],vs.inputs['Emission Color']); t.links.new(q.mul(q.pw(f,1.4),st/h*2.2),vs.inputs['Emission Strength']); t.links.new(vs.outputs[0],out.inputs['Volume']); v.materials.append(m); 
    v.render.step_size=0; return e,o
def vol_settings(step=1.,maxs=128,b=0):
    c=common.S.cycles
    for k,vv in(('volume_step_rate',step),('volume_max_steps',maxs),('volume_bounces',b)):
        try: setattr(c,k,vv)
        except Exception as e: print('NOTE',e)
def ground(name,size,n,fn,m,loc=(0,0,0)): return terrain(name,size,n,fn,m,loc)
def grassfield(pts,kind='grass_medium_01',pick=('_d','_e','_f','_g'),sc=(.7,1.4),tint=None,rnd=rnd,tilt=.15):
    "scatter real grass clumps as instances; pts=[(x,y,z)]"
    if (kind,'g') not in TPL:
        _,ob=lib(kind); ob=[o for o in ob if o.type=='MESH']; bpy.context.view_layer.update(); good=[o for o in ob if ('LOD' not in o.name or 'LOD1' in o.name or 'LOD0' in o.name) and o.dimensions.x<1.2 and len(o.data.polygons)>3]; good=[o for o in good if o.dimensions.z<.9*max(.3,o.dimensions.x*4)]; TPL[kind,'g']=[o.data for o in good if len(o.data.polygons)<6000]
        if tint: darken_all({m for o in good for m in o.data.materials},tint)
        for o in ob: bpy.data.objects.remove(o)
        print('NOTE grass',kind,[(d.name,len(d.polygons)) for d in TPL[kind,'g']][:12])
    D=TPL[kind,'g']
    for x,y,z in pts: o=link(bpy.data.objects.new('gr',rnd.choice(D))); o.location=(x,y,z); o.rotation_euler=(rnd.gauss(0,tilt),rnd.gauss(0,tilt),rnd.uniform(0,6.28)); s=rnd.uniform(*sc); o.scale=(s,s,s*rnd.uniform(.8,1.2))
def embers(n,vol,ctr,size=(.004,.014),st=60,seed=1,frames=1,wind=(.3,0,1.6),turb=.8):
    "glowing sparks: mostly specks, a few big ones, each group its own heat and its own wandering path in the wind"
    r=random.Random(seed); obs=[]; K=12
    for c in range(K):
        heat=r.random()**1.5; m=emitmat('ember',(1.,.10+.26*heat,.012+.07*heat),st*(.10+1.15*heat)); P_=[(ctr[0]+r.uniform(-.5,.5)*vol[0],ctr[1]+r.uniform(-.5,.5)*vol[1],ctr[2]+(r.random()**1.5)*vol[2],(lambda s:(s*r.uniform(.7,1.2),s*r.uniform(.7,1.2),s*r.uniform(.7,1.3)))(size[0]*.6+(size[1]-size[0]*.6)*r.random()**3.2)) for _ in range(max(1,n//K))]; o=scatter('emb',P_,m,sub=1); obs.append(o); g=r.uniform(.55,1.35); s_=r.uniform(0,90)
        if frames>1:
            for f in range(1,frames+3,3):
                t=(f-1)/FPS; w=[turb*.35*noise.noise(Vector((t*1.1+s_,i*7.,c*3.))) for i in range(3)]; o.location=(wind[0]*g*t-.5*wind[0]+w[0],wind[1]*g*t+w[1],wind[2]*g*t-.8+w[2]); o.rotation_euler=(.05*w[1],.05*w[0],.25*w[2]); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
            lin(o)
        o.visible_shadow=False
    return obs
def facade_mat(name,tint,scale=.5,rough=1): return tex(name,scale,rough,tint)
def stick(a,b,r,m,seg=8,name='stick'):
    "round bar between two points"
    a,b=Vector(a),Vector(b); bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=(b-a).length); o=obj(name,bm,[m]); o.location=(a+b)/2; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o
def wire(a,b,sag,m,r=.012,n=16):
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=r; s=c.splines.new('POLY'); s.points.add(n)
    for i in range(n+1): u=i/n; p=Vector(a).lerp(Vector(b),u); p.z-=sag*4*u*(1-u); s.points[i].co=(*p,1)
    c.materials.append(m); return link(bpy.data.objects.new('w',c))
def rig(sc,s_,spp=26,w=1440,h=604): pass
CARDS=dict(fire=(.875,(0,100),1.),camp=(.75,(20,190),1.),boom=(1.,(2,199),1.),big=(1.,(30,150),1.))
FM={}
FR_=random.Random(77)
def firemat(kind,f0,n,st,hot,smoke,flip,fade=.10,slow=1.,idx=None,solid=0.):
    asp,(a,b),_=CARDS[kind]
    if idx is None and n>1 and kind in('fire','camp'): # skip the round puffs of the first second, and never run off the end and jump back to them
        g=FR_.random(); lo=dict(fire=44,camp=30)[kind]; f0=int(lo+18*g) if kind=='fire' else int(min(max(f0,lo),b-.5*(n-1)-10*g)); f0=max(f0,lo); g2=FR_.random(); en=b-(24 if kind=='fire' else 14)*g2; flip=FR_.random()<.5; slow=min(slow,(en-f0)/(n-1))
    m,t,q,o=newmat('card'); uv=nd(t,'TexCoord').outputs['UV']; i=t.nodes.new('ShaderNodeTexImage'); im=bpy.data.images.load(f'{R}/cards/{kind}/f_{f0:04d}.exr',check_existing=False); i.image=im; i.extension='CLIP'; im.colorspace_settings.name='Non-Color' if 'Non-Color' in [x.name for x in im.colorspace_settings.bl_rna.properties['name'].enum_items] else im.colorspace_settings.name
    if n>1: # show card frame a + (f0-a + f*slow) mod length: never runs past the last card on disk
        im.source='SEQUENCE'; u=i.image_user; u.frame_duration=100000; u.frame_start=1; u.use_cyclic=False; u.use_auto_refresh=True; L_=b-a+1
        for f in range(1,n+1): u.frame_offset=int((idx(f) if idx else a+int(f0-a+(f-1)*slow)%L_)-f); u.keyframe_insert('frame_offset',frame=f)
        an=t.animation_data.action if t.animation_data else None
        if an:
            for l in an.layers:
                for st_ in l.strips:
                    for cb in st_.channelbags:
                        for fc in cb.fcurves: [setattr(k,'interpolation','CONSTANT') for k in fc.keyframe_points]
    s=nd(t,'SeparateXYZ',[uv]); x=q.sub(1.,s.outputs[0]) if flip else s.outputs[0]; c=nd(t,'CombineXYZ',[x,s.outputs[1]]); t.links.new(c.outputs[0],i.inputs[0]); v=nd(t,'SeparateColor',[i.outputs[0]]).outputs[0]; v=q.mul(v,q.mul(q.mul(q.ss(s.outputs[1],.0,fade),q.ss(s.outputs[1],1.,.80)),q.mul(q.ss(s.outputs[0],0.,.10),q.ss(s.outputs[0],1.,.90)))) # soft on every side: no straight edge where a card ends
    r=t.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp; e.elements[0].position=0; e.elements[0].color=(0,0,0,1); e.elements[1].position=1.; e.elements[1].color=(1.,.60,.15,1)
    for p,cc in((.05,(.10,.012,.0008,1)),(.20,(.52,.13,.008,1)),(.50,(.95,.36,.035,1))): k=e.elements.new(p); k.color=cc
    t.links.new(q.mul(v,.30*hot),r.inputs[0]); em=nd(t,'Emission',[r.outputs[0],q.mul(q.add(.35,q.mul(v,.55)),st)]); tr=nd(t,'BsdfTransparent'); ad=nd(t,'AddShader',[tr.outputs[0],em.outputs[0]]); sh=ad.outputs[0]
    if solid: # thick burning gas on a log scale: every curl shows, and it hides what burns behind it
        l=q.m('MINIMUM',q.div(q.m('LOGARITHM',q.add(v,1.),2.71828),5.6),1.); r2=t.nodes.new('ShaderNodeValToRGB'); e2=r2.color_ramp; e2.elements[0].position=.10; e2.elements[0].color=(.17,.024,.002,1); e2.elements[1].position=1.; e2.elements[1].color=(1.,.66,.26,1)
        for p,cc in((.36,(.58,.095,.006,1)),(.58,(.92,.24,.018,1)),(.80,(1.,.40,.06,1))): k=e2.elements.new(p); k.color=cc
        t.links.new(l,r2.inputs[0]); em=nd(t,'Emission',[r2.outputs[0],q.mul(q.add(.09,q.m('POWER',l,3.0)),q.mul(st,q.ss(v,.1,2.5)))]); mx=nd(t,'MixShader',[q.mul(q.ss(v,1.5,30.),solid),tr.outputs[0],None]); t.links.new(em.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
    elif smoke:
        cv=q.mul(q.mul(i.outputs[1],smoke),q.mul(q.ss(s.outputs[1],0.,.12),q.mul(q.ss(s.outputs[0],0.,.1),q.mul(q.ss(s.outputs[0],1.,.9),q.ss(s.outputs[1],1.,.82))))); sc=nd(t,'Emission',[(.020,.014,.011,1),1.]); g=q.mix(q.exp(q.mul(s.outputs[1],-3.2)),(.013,.0095,.0066),(.15,.058,.018)); t.links.new(g,sc.inputs[0]); mx=nd(t,'MixShader',[cv,ad.outputs[0],None]); as_=nd(t,'AddShader',[sc.outputs[0],em.outputs[0]]); t.links.new(as_.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
    t.links.new(sh,o.inputs[0]); return m
def flame(kind,loc,h,f0,n,campos,st=4.6,hot=.62,smoke=0.,sx=1.,flip=False,lean=0.,slow=None,idx=None,solid=0.):
    "a flame card h metres tall standing at loc and facing the camera"
    asp=CARDS[kind][0]; w=h*asp*sx; b=bmesh.new(); vs=[b.verts.new((x*w/2,0,z*h)) for x,z in((-1,0),(1,0),(1,1),(-1,1))]; f=b.faces.new(vs); uv=b.loops.layers.uv.new('UVMap')
    for l,c in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): l[uv].uv=c
    o=obj('flame',b,[firemat(kind,f0,n,st,hot,smoke,flip,slow=slow or min(1.,max(.4,(2.4/h)**.5)),idx=idx,solid=solid)],loc); d=Vector(campos)-Vector(loc); o.rotation_euler=(0,lean,math.atan2(d.y,d.x)+math.pi/2); o.visible_shadow=False; o.visible_diffuse=False; return o

def chunks(name,pts,m,seed=1,kinds=14,smooth=False,worn=0.):
    "broken stone: each piece is one of a few jagged hulls; pts=[(x,y,z,(sx,sy,sz))]"
    r=random.Random(seed); K=[]
    for k in range(kinds):
        b=bmesh.new(); vs=[b.verts.new(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*(r.uniform(.6,1.15)*(1-worn)+r.uniform(.88,1.04)*worn)) for _ in range(r.randint(10,17)+int(14*worn))]; h=bmesh.ops.convex_hull(b,input=vs); [b.verts.remove(v) for v in list(b.verts) if not v.link_faces]; bmesh.ops.triangulate(b,faces=b.faces[:]); bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=1); 
        for v in b.verts: v.co*=1+.10*noise.noise(v.co*3.3+Vector((k,0,0)))
        b.verts.ensure_lookup_table(); [setattr(v,'index',i) for i,v in enumerate(b.verts)]; b.verts.index_update(); K.append((np.array([v.co[:] for v in b.verts]),np.array([[v.index for v in f.verts] for f in b.faces]))); b.free()
    V=[];F=[];n=0
    for x,y,z,s in pts: v,f=K[r.randrange(kinds)]; R3=np.array(Euler((r.uniform(0,6),r.uniform(0,6),r.uniform(0,6))).to_matrix()); V.append((v*np.array(s))@R3.T+np.array((x,y,z))); F.append(f+n); n+=len(v)
    return npmesh(name,np.concatenate(V),np.concatenate(F),m,None,(0,0,0),smooth)
