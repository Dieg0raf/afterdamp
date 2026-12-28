# Sycamore Drive, night. All street characters are invented.
from ad_kit import *
import common
def window(bm,bf,bl,x,y,z,w,h,face,lit):
    "sliding window on a wall facing +-X: frame, sill, glass"
    s=face; box(bf,(x+s*.03,y,z+h/2+.03),(.06,w+.12,.07)); box(bf,(x+s*.05,y,z-h/2-.04),(.12,w+.18,.07))
    for q in(-w/2-.03,0,w/2+.03): box(bf,(x+s*.03,y+q,z),(.06,.05,h))
    box(bl if lit else bm,(x-s*.02,y,z),(.03,w,h))
def apartment(x,y,L,face,seed,wall,D=11,H=5.7):
    "two-storey 1960s stucco block, long side along Y, front at x facing `face`; gallery walkway, steel rail, doors, windows, eaves"
    r=random.Random(seed); s=face; W=bmesh.new(); F=bmesh.new(); G=bmesh.new(); B=bmesh.new(); C=bmesh.new(); Dm=bmesh.new(); K=bmesh.new()
    box(W,(x-s*D/2,y,H/2),(D,L,H)); box(K,(x-s*(D/2-.5),y,H+.12),(D+2.2,L+1.,.24)); box(K,(x+s*.6,y,H-.02),(2.2,L+1.,.05)); box(C,(x+s*.75,y,2.85),(1.5,L,.20)); box(F,(x+s*1.5,y,3.92),(.05,L,.05)); box(F,(x+s*1.5,y,3.03),(.04,L,.04))
    k=int(L/.13)
    for i in range(k+1): box(F,(x+s*1.5,y-L/2+i*L/k,3.48),(.018,.018,.9))
    n=int(L/3.2)
    for i in range(n+1): box(F,(x+s*1.5,y-L/2+i*L/n,H/2),(.10,.10,H))
    lights=[]; u=6.4; m=int(L/u)
    for fl in(0,1):
        z0=fl*2.95
        for i in range(m):
            c=y-L/2+(i+.5)*L/m; box(Dm,(x+s*.02,c-1.9,z0+1.02),(.06,.92,2.04)); box(F,(x+s*.03,c-1.9,z0+2.09),(.08,1.06,.08))
            lit=r.random()<.38; 
            for yy,w in((c-.1,1.5),(c+1.95,1.2)): window(G,F,B if lit else G,x,yy,z0+1.45,w,1.15,s,lit)
            if r.random()<.6: lights.append((x+s*.18,c-1.25,z0+2.05)); 
            if r.random()<.35: box(C,(x+s*.22,c+1.95,z0+.72),(.42,.62,.40))
            if r.random()<.5: box(F,(x+s*.5,c+.9,z0+.25+.12*fl),(.4,.5,.45))
    # downpipes, meter boxes
    for q in(-L/2+.3,0,L/2-.3): box(F,(x+s*.06,y+q,H/2),(.09,.09,H))
    for q in range(4): box(F,(x+s*.10,y+L/2-.8-q*.42,1.4),(.18,.32,.5))
    obj('wall',W,[wall]); obj('roof',K,[MT['roof']]); obj('rail',F,[MT['trim']]); obj('glass',G,[MT['glass']]); obj('lit',B,[MT['lit']]); obj('slab',C,[MT['conc']]); obj('doors',Dm,[MT['door']])
    for p in lights:
        o=scatter('bulb',[(p[0],p[1],p[2],(.05,.05,.06))],MT['bulb'],sub=2); 
    return lights
MT={}
def mats():
    MT.update(roof=tex('grey_roof_01',.5,1,(.5,.45,.42)),trim=grime(mat('trim',(.11,.10,.09),.5),.2,14),conc=tex('concrete_pavement',.6,1,(.6,.58,.55)),door=grime(mat('door',(.10,.055,.04),.55),.2,5),bulb=emitmat('bulb',(1.,.62,.30),70),
        glass=mat('glass',(.012,.014,.018),.08,0,**{'Specular IOR Level':.6}),stucco=tex('white_stucco',.45,1,(.62,.52,.42),1.2),stucco2=tex('white_stucco',.45,1,(.50,.50,.47),1.2),stucco3=tex('white_stucco',.45,1,(.58,.44,.36),1.2))
    m,t,q,o=newmat('lit'); c=nd(t,'TexCoord').outputs['Object']; s=nd(t,'SeparateXYZ',[c]); w=q.m('FRACT',q.mul(s.outputs[2],17.)); bl=q.ss(w,.05,.30); n=q.noise(c,.35,1,.5); big=q.ss(n,.35,.65,.25,1.); col=q.mix(q.ss(q.noise(c,.21,1,.5),.42,.58),(1.,.55,.22),(.75,.85,1.)); t.links.new(nd(t,'Emission',[col,q.mul(q.mul(bl,big),1.5)]).outputs[0],o.inputs[0]); MT['lit']=m
def asphalt():
    "worn street: photo asphalt, polished tyre tracks, oil down the middle of each lane, patched seams"
    m=tex('asphalt_04',.33,1,(.52,.52,.54),1.3); t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; s=nd(t,'SeparateXYZ',[c]); x=q.m('ABSOLUTE',s.outputs[0]); trk=q.m('MAXIMUM',q.ss(q.m('ABSOLUTE',q.sub(x,1.05)),.45,.10),q.ss(q.m('ABSOLUTE',q.sub(x,2.75)),.45,.10)); n=q.noise(c,.6,6,.6); n2=q.noise(c,3.,5,.65)
    rl=p.inputs['Roughness'].links[0].from_socket; wet=q.ss(q.add(n,q.mul(q.ss(x,4.4,5.5),.22)),.54,.74); pud=q.ss(q.add(n,q.mul(q.ss(x,4.4,5.5),.22)),.64,.72); r=q.sub(q.sub(rl,q.mul(trk,q.mul(n,.34))),q.mul(wet,.0)); r=q.m('MAXIMUM',q.mul(r,q.sub(1.,q.mul(wet,.62))),q.add(.13,q.mul(n2,.16))); t.links.new(r,p.inputs['Roughness'])
    bl=p.inputs['Base Color'].links[0].from_socket; oil=q.mul(q.ss(q.m('ABSOLUTE',q.sub(x,1.9)),.5,.05),q.ss(n2,.42,.62)); k=q.sub(1.,q.m('MAXIMUM',q.mul(oil,.55),q.mul(wet,.45))); g=nd(t,'CombineColor',[k,k,k]).outputs[0]; t.links.new(q.mix(1.,bl,g,'MULTIPLY'),p.inputs['Base Color']); nl=p.inputs['Normal'].links[0].from_node; nl.inputs['Strength'].default_value=1.; t.links.new(q.sub(1.,q.mul(pud,.74)),nl.inputs['Strength']); return m
def cobra(x,y,s,col,e,on=True):
    "cobra-head street light: tapered pole, one curved arm running into the back of a cast housing, a glass bowl underneath"
    m=MT.setdefault('galv2',grime(mat('galv2',(.30,.30,.29),.48,.75),.15,9)); hm=MT.setdefault('cobh',grime(mat('cobh',(.34,.34,.32),.5,.5),.18,14)); g=bmesh.new(); r=random.Random(int(y*7+x)); nu=14
    def tube(P_,R_): # one skin along a path
        L=[]
        for i,p in enumerate(P_):
            d=(Vector(P_[min(i+1,len(P_)-1)])-Vector(P_[max(i-1,0)])).normalized(); u=d.cross(Vector((0,1,0))).normalized(); w=d.cross(u); L.append([g.verts.new(Vector(p)+u*R_[i]*math.cos(k/nu*6.2832)+w*R_[i]*math.sin(k/nu*6.2832)) for k in range(nu)])
        [g.faces.new((A[k],A[(k+1)%nu],B[(k+1)%nu],B[k])) for A,B in zip(L,L[1:]) for k in range(nu)]; g.faces.new(L[-1]); g.faces.new(L[0][::-1])
    tube([(x,y,z) for z in(0,.02,.55,.56,4.,8.75)],[.17,.17,.15,.115,.10,.075]); A=[(x-s*2.35*(k/12),y,7.95+1.22*math.sin(k/12*1.5708)**.9) for k in range(13)]; tube(A,[.066-.010*k/12 for k in range(13)]); tube([(x,y,8.72),(x,y,8.80)],[.09,.06]); tube([(x,y,7.80),(x,y,8.10)],[.105,.105])
    o=obj('cobra',g,[m]); [setattr(f,'use_smooth',True) for f in o.data.polygons]; b=bmesh.new(); secs=((2.15,.055,.05,0.),(2.32,.075,.065,.0),(2.45,.13,.085,.01),(2.70,.18,.10,.015),(2.98,.165,.085,.01),(3.12,.09,.045,-.01)); L=[]
    for q,w,h,dz in secs: L.append([b.verts.new((x-s*q,y+w*math.cos(k/20*6.2832),9.19+dz+(h if math.sin(k/20*6.2832)>0 else h*.55)*math.sin(k/20*6.2832))) for k in range(20)])
    [b.faces.new((A_[k],A_[(k+1)%20],B_[(k+1)%20],B_[k])) for A_,B_ in zip(L,L[1:]) for k in range(20)]; b.faces.new(L[0]); b.faces.new(L[-1]); h=obj('cobhead',b,[hm]); [setattr(f,'use_smooth',True) for f in h.data.polygons]
    if on:
        bw=scatter('bowl',[(0,0,0,(.21,.135,.075))],emitmat('lens',col,60),sub=3); bw.location=(x-s*2.76,y,9.135); bw.visible_shadow=False; l=light('SPOT',(x-s*2.76,y,9.03),e,col,.14); l.data.spot_size=math.radians(150); l.data.spot_blend=.55; up=light('POINT',(x-s*1.75,y,8.55),e*.045,col,.12); return l
TREE=lambda o:(o.matrix_world.translation.x>-4)
def street(L=150,seed=3,haze=.0055,lamps=True,road=True):
    mats(); r=random.Random(seed); ay=L/2-20
    a=bmesh.new(); bmesh.ops.create_grid(a,x_segments=2,y_segments=2,size=1) if road else None; [setattr(v,'co',Vector((v.co.x*5.5,v.co.y*L/2+ay,0.02*(1-abs(v.co.x))))) for v in a.verts]; obj('road',a,[asphalt()])
    c=MT['conc']; g=bmesh.new(); w=bmesh.new(); b=bmesh.new()
    for s in(-1,1):
        for i in range(int(L/1.5)): box(w,(s*6.45,-20+i*1.5+.75,.07+r.uniform(-.006,.006)),(1.52,1.485,.16),0,.012)
        for i in range(int(L/3)): box(g,(s*5.6,-20+i*3+1.5,.06),(.2,2.985,.2),0,.03)
        box(b,(s*5.3,ay,.012),(.42,L,.02)); 
    obj('walk',w,[c]); obj('curb',g,[c]); obj('gutter',b,[c])
    lawn=tex('sparse_grass',.35,1,(.42,.42,.32),1.4)
    for s in(-1,1): terrain('lawn',1,2,lambda X,Y:X*0,lawn).scale=(1,1,1); o=bpy.context.scene.objects[-1]
    for o in [q for q in bpy.data.objects if q.name.startswith('lawn')]: bpy.data.objects.remove(o)
    for s in(-1,1):
        x=np.linspace(7.2,30,46); y=np.linspace(-20,L-20,220); X,Y=np.meshgrid(x,y); Z=.14+.05*fbm(X,Y,3.,3,int(s+3))*np.clip((X-7.2)*2,0,1); i=np.arange(219)[:,None]*46+np.arange(45)[None]; F=np.stack([i,i+1,i+47,i+46],-1).reshape(-1,4); F=F if s>0 else F[:,::-1]; npmesh('lawn',np.stack([X*s,Y,Z],-1).reshape(-1,3),F,lawn)
    # centre line, worn
    m=mat('paint',(.55,.38,.06),.7); t=m.node_tree; p=P(m); q=M(t); cc=nd(t,'TexCoord').outputs['Object']; t.links.new(q.mul(q.ss(q.add(q.mul(q.noise(cc,46.,7,.72),.62),q.mul(q.noise(cc,1.7,4,.6),.38)),.40,.475),.94),p.inputs['Alpha']); t.links.new(q.mix(q.ss(q.noise(cc,9.,7,.7),.35,.7),(.40,.27,.055),(.20,.15,.055)),p.inputs['Base Color']); k=bmesh.new(); [box(k,(sx,ay,.024),(.10,L,.004)) for sx in(-.12,.12)]; obj('line',k,[m]) if road else k.free()
    W=[MT['stucco'],MT['stucco2'],MT['stucco3']]; lts=[]
    for s,off in((-1,0),(1,9)):
        y=-14+off; i=0
        while y<L-30: ln=r.choice((24,27,30)); lts+=apartment(s*12.5,y+ln/2,ln,-s,seed*10+i*2+s,W[(i+(s>0))%3]); y+=ln+r.choice((5.,7.)); i+=1
    if haze: v=volume((0,ay,8),(70,L+40,16),haze,(1,.97,.93),.55)
    return lts
def clutter(L=110,seed=5):
    "bins, bags, fence, poles and wires, trees, weeds along the kerb"
    r=random.Random(seed); T=template('metal_trash_can',None,ph=True,keep=lambda o:'ru' not in o.name and o.matrix_world.translation.x>0) if 0 else None
    bag=template('trashbag',.7,2,ph=True); bx=template('cardboard_box_01',.42,1,ph=True); tr=template('island_tree_01',7.2,2,ph=True,keep=TREE); po=[]
    darken_all([m for x in tr[0] for m in x[3]],(.8,.75,.6))
    for y,s in((9,1),(22,-1),(37,1),(49,-1),(66,1),(80,-1)): put_(tr,(s*r.uniform(8.6,9.6),y,.1),r.uniform(0,6),r.uniform(.85,1.25))
    for k in range(9): y=r.uniform(3,60); s=r.choice((-1,1)); [put_(bag,(s*r.uniform(5.95,6.9),y+j*.55,.15),r.uniform(0,6),r.uniform(.7,1.1)) for j in range(r.choice((1,2,3)))]
    for k in range(5): put_(bx,(r.choice((-1,1))*r.uniform(5.9,6.8),r.uniform(3,40),.15),r.uniform(0,6),r.uniform(.8,1.4))
    wd=tex('brown_planks_03',.6,1,(.4,.35,.3)); wm=mat('cable',(.01,.01,.01),.6); px=-7.9
    for y in range(-12,L,31): stick((px,y,0),(px+.05,y,10.6),.15,wd,12); cube('arm',(px,y,9.9),(2.3,.10,.12),wd); cube('arm',(px,y,9.1),(1.7,.10,.12),wd); stick((px+.35,y,8.0),(px+.35,y,8.9),.22,MT['trim'],14)
    for y in range(-12,L-31,31):
        for dx,z in((-1.05,10.02),(-.4,10.02),(.4,10.02),(1.05,10.02),(-.7,9.2),(.7,9.2),(0,7.6)): wire((px+dx,y,z),(px+dx,y+31,z),r.uniform(.5,.85),wm,.011)
    for y in(4,35): wire((px,y+15,7.6),(12.4,y+24,5.4),.7,wm,.009)
    pts=[(r.choice((-1,1))*(7.3+abs(r.gauss(0,1.6))),r.uniform(-4,45),.13) for _ in range(900)]; grassfield(pts,'grass_medium_01',sc=(.25,.6),tint=(.75,.62,.35))
def muzzle(loc,yaw,f,sz=.42,e=900):
    "one-frame flash: hot core, side petals, light on everything near; on only at the frames in f"
    m=emitmat('flash',(1.,.55,.20),140); r=random.Random(5); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=3,radius=1)
    for v in b.verts: d=v.co.normalized(); k=.10+.95*max(0,d.x)**9+.30*max(0,noise.noise(d*3.1))**1.2+.05*noise.noise(d*9); v.co=d*k
    o=obj('flash',b,[m],loc,(0,0,yaw)); o.scale=(sz,sz,sz); l=light('POINT',(loc[0]+math.cos(yaw)*.25,loc[1]+math.sin(yaw)*.25,loc[2]),e,(1.,.58,.25),.05); ks=sorted(set([1]+[x for q in f for x in(q,q+1)]))
    for k in ks:
        on=k in f
        for ob in(o,l): ob.hide_render=not on; ob.keyframe_insert('hide_render',frame=k)
    return o,l
def pistol_arm(loc,yaw):
    "forearm and hand holding a pistol out of the car window; dark, small in frame"
    T=template('service_pistol',.2,0,ph=True); e,_=put_(T,loc,yaw); sl=grime(mat('sleeve',(.018,.018,.02),.9),.05,20); f=Vector((math.cos(yaw),math.sin(yaw),0)); a=Vector(loc)-f*.05+Vector((0,0,-.02)); stick(a,a-f*.42+Vector((0,0,-.05)),.045,sl,10); return e
def people(n,cast):
    out=[]
    for av,cl,loc,yaw,ph,k in cast: a,ms=person(av,cl,loc,math.radians(yaw),n,ph,**k); out.append((a,ms))
    return out
def night(st=1.,glow=(.26,.13,.055),top=(.010,.017,.034)):
    "overcast city night: sodium glow low in the sky, deep blue above"
    t=S_().world.node_tree; bg=bgnode(); q=M(t); g=nd(t,'TexCoord').outputs['Generated']; s=nd(t,'SeparateXYZ',[g]); z=q.m('MAXIMUM',s.outputs[2],0.); n=q.noise(g,2.2,5,.55); k=q.exp(q.mul(z,-7.)); c=q.mix(q.mul(k,q.ss(n,.2,.8,.45,1.)),q.mix(q.ss(n,.35,.7),top,tuple(1.9*v for v in top)),glow); t.links.new(c,bg.inputs[0]); bg.inputs[1].default_value=st
def litter(n=70,seed=9,y=(2,45)):
    "flattened cups, paper and leaves, all lying on the ground"
    r=random.Random(seed); m=mat('paper',(.42,.40,.36),.8); lf=mat('leaf',(.16,.09,.03),.8); b=bmesh.new()
    for i in range(n*6):
        lv=i>=n; w=r.uniform(.025,.055) if lv else r.uniform(.04,.09); x=r.choice((-1,1))*(r.uniform(4.9,5.5) if r.random()<.6 else r.uniform(.3,5.4)); yy=r.uniform(*y); a=r.uniform(0,6.28)
        if lv: v=[b.verts.new((x+math.cos(a+k*1.57)*w*(1 if k%2 else .55),yy+math.sin(a+k*1.57)*w*(1 if k%2 else .55),.024+(r.uniform(.15,.5)*w if k%2==0 else r.uniform(0,.12)*w))) for k in range(4)]; b.faces.new((v[0],v[1],v[3])).material_index=1; b.faces.new((v[1],v[2],v[3])).material_index=1; continue
        N_=7; ca,sa=math.cos(a),math.sin(a); asp=r.uniform(.5,1.); G_={} # a creased, trodden scrap
        cr=[(r.uniform(0,6.28),r.uniform(-.6,.6),r.uniform(.05,.22)) for _ in range(5)]
        for p_ in range(N_):
            for q_ in range(N_):
                X_=(p_/(N_-1)*2-1)*w*(1+r.uniform(-.06,.06)); Y_=(q_/(N_-1)*2-1)*w*asp*(1+r.uniform(-.06,.06)); z_=sum(h_*w*max(0,1-abs((X_*math.cos(t_)+Y_*math.sin(t_))/w-o_)*2.6) for t_,o_,h_ in cr)
                G_[p_,q_]=b.verts.new((x+X_*ca-Y_*sa,yy+X_*sa+Y_*ca,.023+z_+r.uniform(0,.03)*w))
        [b.faces.new((G_[p_,q_],G_[p_+1,q_],G_[p_+1,q_+1],G_[p_,q_+1])) for p_ in range(N_-1) for q_ in range(N_-1)]
    obj('litter',b,[m,lf]); T=template('water_manhole_cover',.75,0,ph=True); [put_(T,(q,yy,.0165-T[1].z),.4+q) for q,yy in((1.7,9.6),(-1.7,24))]
def build(shot,spp,WH):
    if shot=='s3': # the shooting. low camera behind a parked car
        n=96; common.init(spp,*WH,exposure=.75,bloom=.5,bthr=1.2); night(); vol_settings(1.,64); street(); clutter(); litter()
        cobra(6.9,33,1,(1.,.60,.26),7200); cobra(-6.9,62,-1,(1.,.60,.26),7200); cobra(6.9,92,1,(1.,.60,.26),7200); cobra(-6.9,1,-1,(.72,.86,1.),1500)
        for c_,loc,yw,pt in(('car83',(4.35,5.0,0),90,(.10,.105,.11)),('suvg',(4.4,17.0,0),90,(.22,.22,.21)),('car80b',(4.35,23.5,0),90,(.16,.10,.06)),('wagon80',(-4.4,10.5,0),-90,(.03,.05,.08)),('car86',(-4.35,18.4,0),-90,(.14,.012,.012)),('car10',(-4.4,34,0),-90,(.45,.45,.46)),('car88',(4.4,44,0),90,(.02,.02,.022)),('suvg',(-4.4,48,0),-90,(.02,.03,.05))): car(c_,loc,math.radians(yw),pt)
        e,_=car('car80',(-1.55,28.,0.02),math.radians(-90),(.012,.012,.014))
        for f in(1,n): e.location.y=28.-(f-1)/FPS*2.6; e.keyframe_insert('location',frame=f)
        lin(e)
        cast=people(n,[('Male_Adult_20','m_run_neutral_01',(1.35,16.9,.02),4,.30,dict(fn=chain(skid(.60),topple(.58,.95,90,spin=16,knees=62,arms=26,cf=1.3),lie_flat(1.12,.44)),tint=(.8,.8,.8))),('Female_Adult_07','f_run_fast_01',(2.95,23.6,.02),1,.35,dict(fn=duck(16),tint=(.55,.5,.5))),('Male_Adult_12','m_run_fast_01',(-.75,20.4,.02),-38,.2,dict(fn=duck(18),tint=(.6,.6,.6))),('Male_Adult_18','m_run_neutral_01',(-3.0,27.5,.02),-150,.1,dict(fn=duck(20))),('Female_Adult_14','f_run_injured',(6.3,23.5,.16),-12,.2,dict(fn=duck(24),tint=(.5,.5,.5))),('Male_Adult_09','m_crouch_idle',(5.75,13.7,.16),150,1.,dict(tint=(.6,.6,.6))),('Male_Adult_07','m_run_fast_01',(3.3,33.5,.02),170,.4,dict(fn=duck(10)))])
        ground_fix(*cast[0],n,.02)
        g=pistol_arm((-.40,0,1.13),math.radians(-30)); fl=[16,17,24,25,31,32,45,46]; F,Lg=muzzle((-.12,0,1.17),math.radians(-30),fl,.42,520)
        for f in(1,n):
            for o,dy in((g,-1.85),(F,-2.0),(Lg,-2.12)): o.location.y=28.-(f-1)/FPS*2.6+dy; o.keyframe_insert('location',frame=f)
        for o in(g,F,Lg): lin(o)
        c=cam(48,2.2); camrun(c,n,lambda t,u:(2.35-.05*t,1.2,1.02),lambda t,u:(.25,22,1.32),lambda t,u:14.5,(.030,.010),2.2); return n
