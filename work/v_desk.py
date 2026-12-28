# today: a stethoscope left on a school desk at first light. it is sharp. the room and the window behind it are not
from v_kit import *
def varnish(c0,c1,scale=1.,coat=.22,seed=0.):
    "worn varnished wood: grain in the colour, and the use of years in the shine: smears, hairline scratches in every direction, dull patches"
    m,t,q,o=newmat('varn'); c=nd(t,'NewGeometry').outputs['Position']; c=nd(t,'Mapping',[c,(seed,seed*.7,0),None,(scale,scale,scale)]).outputs[0]
    g1=q.noise(nd(t,'Mapping',[c,None,None,(2.2,46.,1.)]).outputs[0],1.,8,.62,.6); g2=q.noise(nd(t,'Mapping',[c,None,None,(9.,520.,1.)]).outputs[0],1.,4,.6); pore=q.ss(q.noise(nd(t,'Mapping',[c,None,None,(26.,900.,1.)]).outputs[0],1.,3,.6),.60,.68); col=q.mix(q.ss(q.add(q.mul(g1,.72),q.mul(g2,.28)),.36,.64),c0,c1); col=q.mix(q.mul(pore,.55),col,tuple(v*.30 for v in c0))
    sc=None
    for k,(a,th,s_) in enumerate(((.35,.700,1.),(1.25,.705,1.3),(-.70,.710,.8),(2.2,.705,1.1),(.02,.715,1.6))): # hairlines
        n=q.noise(nd(t,'Mapping',[c,(k*3.1,k*1.7,0),(0,0,a),(5.*s_,900.*s_,1.)]).outputs[0],1.,2,.5); w=q.mul(q.ss(n,th,th+.02),q.ss(q.noise(c,7.+k,3,.5),.50,.62)); sc=w if sc is None else q.m('MAXIMUM',sc,w)
    sm=q.noise(c,9.,7,.66,1.2); du=q.ss(q.noise(c,3.1,5,.6),.50,.70); ro=q.add(coat,q.add(q.mul(q.ss(sm,.42,.68),.16),q.add(q.mul(du,.16),q.mul(sc,.25)))); col=q.mix(q.mul(sc,.35),col,tuple(min(1,v*2.4) for v in c1)); col=q.mix(q.mul(du,.25),col,tuple(v*.62 for v in c1))
    p=nd(t,'BsdfPrincipled',{'Base Color':col,'Roughness':ro}); bp=nd(t,'Bump',{'Strength':.30,'Distance':.0003,'Height':q.sub(q.sub(q.mul(q.noise(c,60.,3,.5),.35),q.mul(sc,.9)),q.mul(pore,.5))}); t.links.new(bp.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o.inputs[0]); return m
def turned(prof,m,nm='turned',seg=120):
    b=bmesh.new(); L=[]
    for r_,z_ in prof: L.append([b.verts.new((math.cos(k/seg*6.28319)*r_,math.sin(k/seg*6.28319)*r_,z_)) for k in range(seg)])
    for A,B in zip(L,L[1:]): [b.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k])) for k in range(seg)]
    b.faces.new(L[0][::-1]); b.faces.new(L[-1]); o=obj(nm,b,[m]); [setattr(f,'use_smooth',True) for f in o.data.polygons]; return o
def rnd(P_,r=.0006,n=4):
    "round every corner of a profile"
    out=[]
    for i,p in enumerate(P_):
        if i in(0,len(P_)-1): out.append(p); continue
        a,b,c=Vector(P_[i-1]),Vector(p),Vector(P_[i+1]); d1,d2=(a-b),(c-b); k=min(r,d1.length*.45,d2.length*.45); s,e=b+d1.normalized()*k,b+d2.normalized()*k
        for j in range(n+1): u=j/n; q=s*(1-u)**2+b*2*u*(1-u)+e*u*u; out.append((q.x,q.y))
    return out
def tube(P_,r,m,res=24):
    cu=bpy.data.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.resolution_u=res; cu.use_fill_caps=True; sp=cu.splines.new('NURBS'); sp.points.add(len(P_)-1); [setattr(sp.points[k],'co',(*p,1)) for k,p in enumerate(P_)]; sp.order_u=4; sp.use_endpoint_u=True; cu.materials.append(m); return link(bpy.data.objects.new('tube',cu))
def desk(n,spp,WH):
    common.S.view_settings.exposure=float(os.environ.get('EX','-.45')); world((.16,.20,.30),.06); r=random.Random(3); common.S.cycles.transmission_bounces=6
    top=varnish((.115,.058,.026),(.225,.125,.060),1.,.20); d=cube('desk',(.05,.60,-.0125),(.76,.62,.025),top,bev=.004); edge=mat('tmold',(.028,.027,.026),.42); cube('edge',(.05,.288,-.0125),(.765,.004,.022),edge,bev=.0015)
    # steel, handled
    sm,t,q,o_=newmat('steel'); c=nd(t,'TexCoord').outputs['Object']; fp=q.ss(q.noise(c,120.,6,.65,1.5),.46,.66); hl=q.ss(q.noise(nd(t,'Mapping',[c,None,(.3,.2,.9),(60.,2600.,300.)]).outputs[0],1.,2,.5),.66,.70); p=nd(t,'BsdfPrincipled',{'Base Color':(.60,.585,.565,1),'Metallic':1.,'Roughness':q.add(.085,q.add(q.mul(fp,.16),q.mul(hl,.18)))}); bp=nd(t,'Bump',{'Strength':.12,'Distance':.0002,'Height':q.add(hl,q.noise(c,900.,2,.5))}); t.links.new(bp.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o_.inputs[0])
    rb,t,q,o_=newmat('rubber'); c=nd(t,'TexCoord').outputs['Object']; dst=q.ss(q.noise(c,500.,5,.75),.60,.72); p=nd(t,'BsdfPrincipled',{'Base Color':q.mix(q.mul(dst,.35),(.016,.017,.020),(.14,.13,.12)),'Roughness':q.add(.36,q.mul(q.noise(c,60.,5,.65),.22))}); bp=nd(t,'Bump',{'Strength':.25,'Distance':.0002,'Height':q.noise(c,700.,4,.6)}); t.links.new(bp.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o_.inputs[0])
    # chest piece: wide side down, bell up, the steel stem level with the tube
    e=link(bpy.data.objects.new('chest',None)); M_=.001
    parts=[(turned(rnd([(20.5*M_,0),(22.6*M_,.2*M_),(23.1*M_,1.6*M_),(22.6*M_,3.2*M_),(21.4*M_,3.5*M_)],.0005),rb,'ring')),turned(rnd([(21.*M_,3.2*M_),(22.2*M_,3.4*M_),(22.3*M_,5.0*M_),(20.6*M_,6.6*M_),(12.5*M_,8.6*M_),(8.4*M_,9.8*M_),(8.2*M_,17.6*M_),(9.4*M_,18.8*M_),(14.6*M_,21.6*M_),(16.6*M_,24.2*M_),(16.7*M_,25.4*M_),(15.2*M_,25.5*M_),(13.0*M_,23.4*M_),(4.2*M_,20.2*M_),(1.4*M_,19.9*M_)],.0005),sm,'head'),turned(rnd([(16.5*M_,25.0*M_),(17.5*M_,25.2*M_),(17.8*M_,26.4*M_),(17.1*M_,27.7*M_),(15.5*M_,27.6*M_),(14.8*M_,25.6*M_)],.0005),rb,'ring2')]
    for z_ in(4.2*M_,12.6*M_,15.0*M_): bpy.context.view_layer.update()
    st=turned(rnd([(3.9*M_,0),(3.9*M_,9*M_),(4.6*M_,9.4*M_),(4.6*M_,11.*M_),(3.6*M_,11.4*M_),(3.6*M_,20.*M_)],.0003),sm,'stem',64); st.rotation_euler=(0,math.radians(90),0); st.location=(7.4*M_,0,13.6*M_); parts.append(st)
    for o in parts: o.parent=e
    CX,CY,yw=.062,.520,math.radians(38); e.location=(CX,CY,.0002); e.rotation_euler=(math.radians(1.2),math.radians(-1.0),yw)
    dx,dy=math.cos(yw),math.sin(yw); T=[(CX+dx*(.0205+a),CY+dy*(.0205+a),.0138-.004*min(1,a/.05)) for a in(0,.012,.03,.055)]
    T+=[(.190,.610,.0074),(.222,.690,.0064),(.170,.775,.0062),(.050,.800,.0062),(-.050,.745,.0062),(-.105,.655,.0066),(-.050,.600,.0062),(.030,.655,.0074),(.055,.765,.0190),(-.020,.850,.0062),(-.120,.880,.0062)]
    tube(T,.0052,rb); yj=Vector((-.120,.880,.0062)) # the tube crosses itself once, then splits
    for s_ in(-1,1): tube([yj,yj+Vector((-.03,.012+.010*s_,0)),yj+Vector((-.075,.020+.030*s_,.002)),yj+Vector((-.115,.030+.045*s_,.004))],.0042,rb); tube([yj+Vector((-.110,.029+.044*s_,.004)),yj+Vector((-.17,.050+.070*s_,.006)),yj+Vector((-.23,.055+.075*s_,.012)),yj+Vector((-.27,.050+.040*s_,.012))],.0031,sm)
    # dust on the wood, a few crumbs of rubber from an eraser, one pencil out of focus
    dm=mat('fz',(.42,.39,.34),1.); D=[]
    for _ in range(5200):
        x,y=r.uniform(-.26,.38),r.uniform(.30,.88); s_=r.uniform(.00006,.00022)*(1 if r.random()<.97 else 2.2)
        if math.hypot(x-CX,y-CY)>.026: D.append((x,y,s_*.5,(s_*r.uniform(1,4),s_,s_*.6)))
    scatter('dst',D,dm,sub=1); pc=mat('pcl',(.55,.30,.045),.38); a_=math.radians(-24); p0=Vector((-.16,.560,.0036)); dv=Vector((math.cos(a_),math.sin(a_),0)); stick(p0-dv*.085,p0+dv*.075,.0036,pc,6); b=bmesh.new(); tip=[b.verts.new(p0+dv*.075+Vector((-dv.y*math.cos(k*1.0472)*.0036,dv.x*math.cos(k*1.0472)*.0036,math.sin(k*1.0472)*.0036))) for k in range(6)]; ap=b.verts.new(p0+dv*.094); [b.faces.new((tip[k],tip[(k+1)%6],ap)) for k in range(6)]; obj('ptip',b,[mat('cedar',(.42,.27,.15),.7)]); stick(p0-dv*.085,p0-dv*.098,.0039,sm,12)
    # the room, far out of focus: desks with the chairs put up on them, the window with half open blinds, first sun coming through
    ch=PH('SchoolChair_01'); dk=PH('SchoolDesk_01'); darken_all([m for T_ in(dk,ch) for x in T_[0] for m in x[3]],(.5,.48,.46)); FZ=-.74
    for x,y in((-1.25,2.05),(-.30,2.35),(.72,2.1),(1.75,2.4),(-1.9,3.2),(-.75,3.4),(.35,3.35),(1.35,3.5)): put_(dk,(x+r.gauss(0,.05),y+r.gauss(0,.06),FZ),r.gauss(0,.05)); put_(ch,(x+r.gauss(0,.04),y+.05,FZ+.74+.44),0,1,rot3=(math.pi,0,r.gauss(0,.1)))
    cube('fl',(0,2.8,FZ-.05),(9,8,.1),tex('concrete_floor_worn_001',.5,.42,(.40,.38,.36),.2)); wl=mat('cw',(.20,.19,.17),.8); YW=5.2; cube('w1',(0,YW,FZ+.42),(9,.15,.84),wl); cube('w2',(0,YW,FZ+2.85),(9,.15,.7),wl); fr=mat('wf',(.04,.04,.045),.5); [cube('mu',(x,YW-.02,FZ+1.67),(.075 if i%3 else .20,.12,1.7),fr) for i,x in enumerate(np.arange(-4.4,4.5,.88))]
    sk,t,q,o_=newmat('sky'); z_=nd(t,'SeparateXYZ',[nd(t,'NewGeometry').outputs['Position']]); up=q.ss(z_.outputs[2],FZ+.8,FZ+2.6); sd=q.ss(z_.outputs[0],-3.5,1.6); col=q.mix(up,q.mix(sd,(.62,.42,.34),(1.,.50,.20)),(.22,.30,.46)); t.links.new(nd(t,'Emission',[col,q.mul(q.sub(1.35,q.mul(up,.85)),q.add(.55,q.mul(sd,.75)))]).outputs[0],o_.inputs[0]); pl=cube('sky',(0,YW+.9,FZ+1.8),(12,.02,4.),sk); pl.visible_shadow=False
    bl=mat('bld',(.36,.34,.31),.6); b=bmesh.new()
    for k,x0 in enumerate(np.arange(-4.4,4.4,.88)):
        dz=r.choice((0,0,.35,.9,.2)); tl=.62+r.uniform(-.12,.12)
        for i in range(int((1.68-dz)/.05)): m0=len(b.verts); box(b,(0,0,0),(.84,.050,.0014)); b.verts.ensure_lookup_table(); Rm=Matrix.Rotation(tl+r.gauss(0,.02),3,'X'); [setattr(v_,'co',Rm@v_.co+Vector((x0+.44,YW-.16,FZ+2.49-i*.05))) for v_ in b.verts[m0:]]
    obj('bl',b,[bl]); su=light('SUN',(0,0,0),5.5,(1.,.60,.30),.01); aim(su,Vector((-.34,-1.,-.200))); su.data.angle=math.radians(.55)
    wn=light('AREA',(.4,YW-.35,FZ+1.7),float(os.environ.get('WN','95')),(.92,.72,.58),1.); wn.data.shape='RECTANGLE'; wn.data.size=5.; wn.data.size_y=1.5; wn.rotation_euler=(math.radians(-90),0,0); wn.visible_camera=False
    fi=light('AREA',(-.75,.05,.55),float(os.environ.get('FI','.55')),(.55,.68,1.),.5); aim(fi,(.06,.52,.01))
    for f in range(1,n+1,6): su.data.energy=lerp(3.2,6.4,f/n); su.data.keyframe_insert('energy',frame=f)
    volume((0,2.6,.5),(8,5.2,2.6),.030,(1,.95,.88),.6); dust(260,(.55,.8,.30),(0,.75,.2),3,n,(.00010,.00035))
    c=cam(60,2.8); camrun(c,n,lambda t,u:(-.010+.0032*t,.115+.0036*t,.118-.0010*t),lambda t,u:(.020+.001*t,.62,.0215),lambda t,u:.415-.0036*t,(.0015,.0012),.5)
