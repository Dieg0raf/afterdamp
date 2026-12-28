# the road opens: one shaft through every layer of the town
from ad_syc import *
from ad_old import omats,MO,HAT
from ad_mine import log
from ad_china import flick
import common
def loop_r(th,z,seed=2):
    "distance from the shaft axis to the wall; ledges where the ground is harder"
    c,s=np.cos(th),np.sin(th); a,b=3.7,4.9; e=2.6; r0=(np.abs(c/a)**e+np.abs(s/b)**e)**(-1/e); dz=-z; g=1+.10*np.clip(dz/14,0,1.5)
    n=.42*fbm(th*3.2+90,z,3.4,5,seed,.55)+.13*fbm(th*3.2+90,z,.8,6,seed+3,.62)-.07*np.abs(fbm(th*3.2+90,z,.45,5,seed+4,.6))
    led=0
    for z0,w,h in((.30,.35,.20),(1.4,.5,.10),(5.6,.55,.38),(9.2,.8,-.30),(14.5,.7,.42),(20.5,.6,-.42),(23.4,.5,.35),(31,1.,.5),(40,1.,-.4)): led=led-h*(1/(1+np.exp(-(dz-z0)/(w*.16)))-(0 if h<0 else .0))*.55
    return r0*g+n*np.clip(.35+dz*.5,.35,1)+led*.5
def strata():
    "one material, sorted by depth: asphalt, road base, clay, dune sand, river mud, sandstone, coal, rock"
    def im(name,sc,vec,t,q):
        n=q.img(f'{R}/assets/tex/{name}/Diffuse.jpg',vec=None); n.projection='BOX'; n.projection_blend=.25; mp=nd(t,'Mapping',[vec]); mp.inputs['Scale'].default_value=(sc,)*3; t.links.new(mp.outputs[0],n.inputs[0]); h=q.img(f'{R}/assets/tex/{name}/Displacement.jpg' if os.path.exists(f'{R}/assets/tex/{name}/Displacement.jpg') else f'{R}/assets/tex/{name}/Displacement.png',True); h.projection='BOX'; h.projection_blend=.25; t.links.new(mp.outputs[0],h.inputs[0]); return n.outputs[0],h.outputs[0]
    m,t,q,o=newmat('strata'); g=nd(t,'NewGeometry').outputs['Position']; s=nd(t,'SeparateXYZ',[g]); wob=q.add(q.mul(q.sub(q.noise(g,.22,3,.5),.5),2.2),q.mul(q.sub(q.noise(g,1.6,5,.6),.5),.55)); z=q.add(q.mul(s.outputs[2],-1.),wob); zt=q.add(q.mul(s.outputs[2],-1.),q.mul(q.sub(q.noise(g,2.5,4,.6),.5),.12))
    so,sh=im('excavated_soil_wall',.28,g,t,q); ro,rh=im('dark_rock',.30,g,t,q); gr,gh=im('dry_ground_rocks',.7,g,t,q); asp,ah=im('asphalt_04',.8,g,t,q)
    step=lambda v,a,w=.12: q.ss(v,a-w,a+w); c=q.mix(1.,asp,(.55,.55,.57),'MULTIPLY'); h=ah
    def lay(c,h,at,tx,tint,hh,w=.12,v=None): k=step(v if v is not None else z,at,w); return q.mix(k,c,q.mix(1.,tx,tint,'MULTIPLY')),q.add(q.mul(h,q.sub(1.,k)),q.mul(hh,k))
    c,h=lay(c,h,.20,gr,(.62,.58,.52),gh,.025,zt); c,h=lay(c,h,.62,so,(.62,.46,.34),sh,.05,zt); c,h=lay(c,h,2.6,so,(.50,.30,.19),sh); c,h=lay(c,h,5.4,so,(1.15,.92,.60),sh); c,h=lay(c,h,8.6,so,(.30,.29,.27),sh); c,h=lay(c,h,11.6,ro,(.95,.78,.58),rh); c,h=lay(c,h,17.0,ro,(.55,.45,.40),rh); c,h=lay(c,h,20.2,ro,(.045,.045,.05),rh,.07); c,h=lay(c,h,23.0,ro,(.70,.58,.46),rh,.07); c,h=lay(c,h,28.,ro,(.05,.05,.055),rh,.07); c,h=lay(c,h,29.4,ro,(.5,.42,.38),rh)
    fine=q.m('FRACT',q.add(q.mul(z,2.3),q.mul(q.noise(g,.8,3,.5),.8))); c=q.mix(q.mul(q.ss(fine,.0,.5),.34),c,(.02,.017,.014)); coal=q.m('MAXIMUM',q.mul(step(z,20.2,.07),q.sub(1.,step(z,23.,.07))),q.mul(step(z,28.,.07),q.sub(1.,step(z,29.4,.07)))); p=nd(t,'BsdfPrincipled'); t.links.new(c,p.inputs['Base Color']); t.links.new(q.sub(.88,q.add(q.mul(coal,.55),q.mul(q.ss(q.noise(g,.5,4,.6),.52,.66),.30))),p.inputs['Roughness']); b=nd(t,'Bump',{'Strength':1.,'Distance':.09,'Height':h}); t.links.new(b.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o.inputs[0]); return m
def shaft(depth=58,nt=1100,nz=1300,pw=1.7):
    u=np.linspace(0,1,nz)**pw; th=np.linspace(0,2*np.pi,nt+1)[:-1]; TH,Z=np.meshgrid(th,-depth*u); w=.5-.5*np.cos(np.clip(np.minimum(TH,2*np.pi-TH)/.5,0,1)*np.pi); Ra=loop_r(TH,Z)*w+loop_r(2*np.pi-TH*0-TH,Z)*(1-w) if 0 else loop_r(TH,Z); seam=np.clip(TH/.6,0,1); Ra=Ra*seam+loop_r(TH+2*np.pi,Z)*(1-seam); X=Ra*np.cos(TH); Y=Ra*np.sin(TH); i=np.arange(nz-1)[:,None]*nt+np.arange(nt)[None]; j=np.arange(nz-1)[:,None]*nt+(np.arange(nt)[None]+1)%nt; F=np.stack([i,i+nt,j+nt,j],-1).reshape(-1,4); m=strata(); npmesh('shaft',np.stack([X,Y,Z],-1).reshape(-1,3),F,m); return m
def slab(r,sz,th,mats,seed):
    "broken road plate: flat worn top, rough broken edge and underside"
    n=r.randint(6,9); a=sorted(r.uniform(0,6.283) for _ in range(n)); pts=[(math.cos(q)*sz*r.uniform(.65,1.),math.sin(q)*sz*r.uniform(.5,.9)) for q in a]; b=bmesh.new(); L=[]
    for x,y in pts: L.append((x,y))
    M_=[]; 
    for i in range(n):
        (x0,y0),(x1,y1)=L[i],L[(i+1)%n]
        for k in range(5): t=k/5; j=.06*sz*noise.noise(Vector((i*3.1+t*5,seed,1.))); M_.append((x0+(x1-x0)*t+j,y0+(y1-y0)*t+j*.7))
    T=[b.verts.new((x,y,0)) for x,y in M_]; mid=[b.verts.new((x*1.02+.02*r.gauss(0,1),y*1.02+.02*r.gauss(0,1),-th*r.uniform(.35,.55))) for x,y in M_]; B=[b.verts.new((x*.9+.03*r.gauss(0,1),y*.9+.03*r.gauss(0,1),-th*r.uniform(.8,1.25))) for x,y in M_]
    try:
        b.faces.new(T).material_index=0; b.faces.new(B[::-1]).material_index=1
        for A,C in((T,mid),(mid,B)):
            for i in range(len(A)): b.faces.new((A[i],C[i],C[(i+1)%len(A)],A[(i+1)%len(A)])).material_index=1
    except Exception as e: print('NOTE slab',e)
    b.normal_update(); return obj('slab',b,mats)
def hang(m,seed=4,n=46):
    "roots hanging out of the upper soil"
    r=random.Random(seed); rm=grime(mat('root',(.10,.065,.042),.85),.1,30,.6)
    for i in range(n):
        th=r.uniform(0,6.28); z=-r.uniform(.7,4.6); R0=float(loop_r(np.array([th]),np.array([z]))[0]); c=bpy.data.curves.new('r','CURVE'); c.dimensions='3D'; w=r.uniform(.006,.045)*(2 if i%9==0 else 1); c.bevel_depth=w; s=c.splines.new('POLY'); k=22; s.points.add(k); p=Vector((math.cos(th)*(R0+.35),math.sin(th)*(R0+.35),z)); d=Vector((-math.cos(th),-math.sin(th),-.15)); L=r.uniform(.05,.16)
        for j in range(k+1): s.points[j].co=(*p,1); s.points[j].radius=(1-j/k)**.8+.08; d=(d+Vector((r.gauss(0,.28),r.gauss(0,.28),-.10+r.gauss(0,.16)))).normalized(); p=p+d*L
        c.materials.append(rm); link(bpy.data.objects.new('root',c))
def pipes():
    cl=grime(mat('clay',(.20,.075,.04),.7),.2,12,.4); st=grime(mat('steelp',(.12,.10,.085),.5,.7),.25,9,.4); pv=grime(mat('pvc',(.42,.43,.40),.4),.15,20)
    def pipe(z,y,r,m,gap,yaw=0):
        for s in(-1,1):
            b=bmesh.new(); k=36; ri=r*.86; c=[]; 
            for q in range(k): a=q*6.283/k; j=.12*r*noise.noise(Vector((q*.5,z,s))); c.append([b.verts.new((s*(gap+j*2),math.cos(a)*r,math.sin(a)*r)),b.verts.new((s*9,math.cos(a)*r,math.sin(a)*r)),b.verts.new((s*(gap+j*2),math.cos(a)*ri,math.sin(a)*ri)),b.verts.new((s*9,math.cos(a)*ri,math.sin(a)*ri))])
            for q in range(k): A,B=c[q],c[(q+1)%k]; b.faces.new((A[0],A[1],B[1],B[0])); b.faces.new((A[2],B[2],B[3],A[3])); b.faces.new((A[0],B[0],B[2],A[2]))
            o=obj('pipe',b,[m],(0,y,z),(0,s*.03,yaw)); [setattr(p,'use_smooth',True) for p in o.data.polygons]
    pipe(-1.75,1.6,.32,cl,2.7); pipe(-1.15,-2.1,.09,st,2.2,.05); pipe(-2.5,-.6,.055,pv,2.9,-.06)
def deep_timber(z0=-24.):
    "the old mine, cut through: posts, caps and a stub of rail sticking out of the wall"
    omats(); wd=tex('rough_wood',.9,1,(.42,.33,.25),1.6); r=random.Random(5)
    for i in range(7):
        y=-3.6+i*1.2; log((-6.2,y,z0-2.),(-3.1+r.uniform(-.5,.6),y+.1,z0-1.9+r.uniform(-.2,.2)),.13,wd,i); log((-3.6+r.uniform(-.3,.3),y,z0-4.),(-3.5,y,z0-1.9),.12,wd,i+20)
    for i in range(6): y=-3.2+i*1.3; log((6.6,y,z0-7.),(3.4+r.uniform(-.6,.5),y,z0-6.9+r.uniform(-.2,.2)),.13,wd,i+40)
    for i in range(5): log((r.uniform(-5,-3),5.6,z0+3-i*1.4),(r.uniform(2.,4.),5.0,z0+2.4-i*1.3),.11,wd,i+60)
def roadpiece():
    "thrown road plate: aggregate, cracks, tar seam and the worn double yellow line"
    m=tex('asphalt_04',.9,1,(.30,.30,.315),1.6); t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; s=nd(t,'SeparateXYZ',[c]); bl=p.inputs['Base Color'].links[0].from_socket; n=q.noise(c,9.,6,.7); w=q.noise(c,1.7,5,.6)
    y=q.add(s.outputs[1],q.mul(q.sub(w,.5),.03)); ln=q.m('MAXIMUM',q.ss(q.m('ABSOLUTE',q.sub(y,.17)),.058,.050),q.ss(q.m('ABSOLUTE',q.sub(y,-.03)),.058,.050)); rnd=nd(t,'ObjectInfo').outputs['Random']; ln=q.mul(q.mul(ln,q.ss(n,.36,.50)),q.mul(q.ss(rnd,.72,.73),q.sub(1.,q.ss(rnd,.85,.86))))
    v=nd(t,'TexVoronoi',{'Vector':c,'Scale':2.6}); v.feature='DISTANCE_TO_EDGE'; v.inputs['Vector'].links or 0; wv=nd(t,'VectorMath',[c,nd(t,'CombineXYZ',[q.mul(w,.5),q.mul(n,.12),0.]).outputs[0]]); t.links.new(wv.outputs[0],v.inputs['Vector']); cr=q.ss(v.outputs['Distance'],.002,.022,.12,1.); g=nd(t,'CombineColor',[cr,cr,cr]).outputs[0]
    t.links.new(q.mix(1.,q.mix(ln,bl,(.30,.20,.04)),g,'MULTIPLY'),p.inputs['Base Color']); return m
def debris(n,frames,seed=6,zr=(-26,-3),speed=0.,rm=None):
    r=random.Random(seed); a=asphalt(); a2=rm; out=[]; pr=roadpiece()
    for i in range(n):
        s=r.choice((.12,.2,.3,.45,.7,1.1))*r.uniform(.8,1.2); th=r.uniform(0,6.28); d=r.random()**.6*3.3; o=slab(r,s,min(.22,s*.45),[pr,a2],i); o.location=(math.cos(th)*d,math.sin(th)*d*1.2,r.uniform(*zr)); e0=Vector((r.uniform(0,6),r.uniform(0,6),r.uniform(0,6))); w=Vector((r.gauss(0,1.6),r.gauss(0,1.6),r.gauss(0,.9)))/max(.5,s*1.6); v=speed*r.uniform(.75,1.25); z0=o.location.z; o.rotation_euler=e0
        for f in(1,frames): t=(f-1)/FPS; o.location.z=z0+v*t; o.rotation_euler=e0+w*t; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        lin(o); out.append(o)
    pts=[]
    for i in range(n*26): th=r.uniform(0,6.28); d=r.random()**.5*3.6; q=.012+r.random()**4*.07; pts.append((math.cos(th)*d,math.sin(th)*d*1.2,r.uniform(*zr),(q,q*r.uniform(.6,1),q*r.uniform(.5,1))))
    k=chunks('clods',pts,rm,seed)
    for f in(1,frames): k.location.z=speed*(f-1)/FPS; k.keyframe_insert('location',frame=f)
    lin(k); return out
def rim(m,seed=3):
    "the street around the hole: cracked plates tilting in at the edge, whole road beyond"
    r=random.Random(seed); pr=asphalt(); rp=roadpiece(); th=np.linspace(0,2*np.pi,721)[:-1]; R0=loop_r(th,np.zeros_like(th)); s0=np.clip(th/.6,0,1); R0=R0*s0+loop_r(th+2*np.pi,np.zeros_like(th))*(1-s0); rs=[0,.02,.35,1.2,4,14,40]; V=[]; 
    for k,q in enumerate(rs):
        zz=[-.16,0.,0.03*0-.0,0,0,0,0][k]-(.10*np.abs(np.sin(th*7)) if k<3 else 0); V.append(np.stack([(R0+q)*np.cos(th),(R0+q)*np.sin(th),np.zeros_like(th)+zz],-1))
    V=np.concatenate(V); nt=len(th); i=np.arange(len(rs)-1)[:,None]*nt+np.arange(nt)[None]; j=np.arange(len(rs)-1)[:,None]*nt+(np.arange(nt)[None]+1)%nt; npmesh('road',V,np.stack([i,i+nt,j+nt,j],-1).reshape(-1,4),pr,None,(0,0,0),False)
    yl=mat('yl',(.50,.34,.05),.7)
    for k in range(58):
        a=r.uniform(0,6.283); q=float(loop_r(np.array([a]),np.array([0.]))[0]); sz=r.uniform(.4,1.5); o=slab(r,sz,r.uniform(.15,.24),[rp,m],k+200); o.location=(math.cos(a)*(q-.05+sz*.12),math.sin(a)*(q-.05+sz*.12),-.05-r.uniform(0,.22)); t=r.uniform(.05,.75); o.rotation_euler=(math.sin(a)*-t,math.cos(a)*t,r.uniform(0,6.28)*0)
    b=bmesh.new(); [box(b,(sx,y,.012),(.10,8,.006)) for sx in(-.12,.12) for y in(-9.4,9.6)]; obj('line',b,[yl])
def studs(m,n=420,seed=8,z=(-9,-.4)):
    "stones set in the wall"
    r=random.Random(seed); rk=tex('dry_ground_rocks',.9,1,(.60,.56,.50),1.2); P_=[]
    for i in range(n): a=r.uniform(0,6.28); zz=r.uniform(*z); q=float(loop_r(np.array([a]),np.array([zz]))[0]); s=.03+r.random()**3*.22; P_.append((math.cos(a)*(q+s*.25),math.sin(a)*(q+s*.25),zz,(s,s*r.uniform(.6,1),s*r.uniform(.5,.85))))
    chunks('studs',P_,rk,seed)
def build(shot,spp,WH):
    n=dict(f1=96,f2=96).get(shot,96); common.init(spp,*WH,exposure=.45,bloom=.5,bthr=1.1); vol_settings(1.,64)
    if shot=='f1': # from inside the hole, looking up: the street tears open over us
        common.S.view_settings.exposure=.55; night(.9); m=shaft(30); hang(m,4,60); studs(m); pipes(); rim(m); [o.select_set(False) for o in ()]
        MT.setdefault('galv',grime(mat('galv',(.22,.22,.22),.45,.8),.15,9)); mats(); cobra(5.6,4.4,1,(1.,.60,.26),5200); cobra(-6.9,26,-1,(1.,.60,.26),5000)
        tr=template('island_tree_01',7.2,2,ph=True,keep=TREE); put_(tr,(-7.6,5.5,0),1.,1.25); put_(tr,(7.8,9.5,0),2.6,1.1); wm=mat('cable',(.01,.01,.01),.6); [wire((x,-14,z),(x+.8,22,z+.3),.7,wm,.013) for x,z in((-4.2,8.6),(-3.3,8.6),(-2.4,8.5),(-3.6,7.4))]
        volume((0,0,-4.),(15,17,26),.0075,(1,.95,.90),.6); l=light('POINT',(.8,.6,-19.),4000,(1.,.42,.15),1.6); flick(l,n,2.,.3); l=light('POINT',(-1.2,-1.5,-13.5),420,(1.,.50,.2),.8); k=light('AREA',(.6,-1.,-7.6),64,(.62,.76,1.),3.); k.rotation_euler=(math.radians(152),0,0); l=light('SPOT',(-1.6,-1.2,-5.2),900,(1.,.70,.42),.5); l.data.spot_size=math.radians(38); l.data.spot_blend=.8; aim(l,(.8,2.6,-.6)); debris(30,n,16,(-6.5,1.8),-2.6,m)
        e,parts=car('car80b',(0,0,0),0,(.12,.12,.125)); e.rotation_mode='XYZ'
        for q in(-.62,.62): h=light('SPOT',(2.40,q,.66),2600,(1.,.93,.80),.05); h.data.spot_size=math.radians(34); h.data.spot_blend=.5; h.parent=e; h.rotation_euler=(0,-math.pi/2-.03,0); d=scatter('hl',[(2.44,q,.66,(.012,.10,.075))],emitmat('hl',(1.,.94,.82),60),sub=3); d.parent=e
        for f in range(1,n+1): t=(f-1)/FPS; u=ease((t-.2)/3.4); e.location=(.75,3.75-1.45*u,.55-1.25*u-2.2*max(0,t-1.7)**2); e.rotation_euler=(.10+.1*t,.72+.62*u,-math.pi/2+.12); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
        a,ms=person('Male_Adult_18','m_idle_nervous_01',(-2.75,4.15,.0),math.radians(62),n,2.,tint=(.10,.10,.11)); a2,_=person('Female_Adult_07','f_run_neutral_01',(-5.0,-1.2,.0),math.radians(200),n,.3,tint=(.6,.6,.6),travel=False)
        c=cam(17.5,4.); pr=[None]
        def fn(t,u):
            p=Vector((-.2,-3.0,-8.8-.35*t))+shake(t,.05,1,2.); l=Vector((.05,1.75,-.4)); c.location=p; E=((l-p).to_track_quat('-Z','Y')@Euler((0,0,.10-.03*t)).to_quaternion()).to_euler()
            if pr[0]: E.make_compatible(pr[0])
            pr[0]=E; c.rotation_euler=E; c.data.dof.focus_distance=8.2
        bake(n,fn,[(c,['location','rotation_euler']),(c.data,['dof.focus_distance'])]); return n
    if shot=='f2': # looking down the shaft, a car going in below us
        mats(); night(.5); m=shaft(); hang(m); pipes(); deep_timber(); debris(62,n,6,(-30,-4.2),1.2,m)
        w=bmesh.new(); bmesh.ops.create_grid(w,x_segments=1,y_segments=1,size=30); o=obj('fogfloor',w,[emitmat('fl',(1.,.32,.06),2.2)],(0,0,-57)); volume((0,0,-29),(16,18,56),.030,(1,.93,.86),.5)
        l=light('POINT',(.6,.5,-50),52000,(1.,.42,.13),2.5); flick(l,n,3.,.25); light('POINT',(-1.8,-.5,-27.),900,(1.,.52,.2),.3)
        s=light('SPOT',(2.6,-3.0,9.),16000,(1.,.62,.30),.25); s.data.spot_size=math.radians(70); s.data.spot_blend=.4; aim(s,(-.8,1.2,-10)); k=light('AREA',(-1,2,3.),420,(.55,.70,1.),4.); k.rotation_euler=(0,0,0)
        e,parts=car('car80b',(0,0,0),0,(.20,.20,.205)); e.rotation_mode='XYZ'; H=[]
        for q in(-.62,.62): h=light('SPOT',(2.38,q,.66),2600,(1.,.93,.80),.05); h.data.spot_size=math.radians(46); h.data.spot_blend=.5; h.parent=e; h.rotation_euler=(0,-math.pi/2-.03,0); H.append(h); d=scatter('hl',[(2.44,q,.66,(.012,.10,.075))],emitmat('hl',(1.,.94,.82),90),sub=3); d.parent=e; t_=scatter('tl',[(-2.42,q*1.05,.72,(.012,.16,.05))],emitmat('tl',(1.,.03,.01),22),sub=3); t_.parent=e
        for f in range(1,n+1): t=(f-1)/FPS; e.location=(.35-.12*t,1.5+.1*t,-11.5-1.9*t); e.rotation_euler=(.50+.35*t,1.02+.16*t,.75+.12*t); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
        embers(160,(6,7,30),(0,0,-45),(.008,.02),40,3,n,(.3,.2,2.))
        c=cam(21,3.2); c.data.dof.aperture_fstop=5.6; pr=[None]
        def fn(t,u):
            p=Vector((-.9,-2.6,-.55-.5*t))+shake(t,.05,1,2.); l=Vector((.25,1.0,-15.)); c.location=p; E=((l-p).to_track_quat('-Z','Y')@Euler((0,0,-.22+.07*t)).to_quaternion()).to_euler(); 
            if pr[0]: E.make_compatible(pr[0])
            pr[0]=E; c.rotation_euler=E; c.data.dof.focus_distance=11.
        bake(n,fn,[(c,['location','rotation_euler']),(c.data,['dof.focus_distance'])]); return n
