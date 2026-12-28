# Nortonville, 24 July 1876
from ad_old import *
from ad_china import flick
import common
MM={}
def mmats():
    omats(); m=tex("dark_rock",.55,1,(.30,.27,.25),1.6); t=m.node_tree; q=M(t); p=P(m); g=nd(t,'NewGeometry').outputs['Position']; s=nd(t,'SeparateXYZ',[g]); n=q.noise(g,.9,5,.6); band=q.ss(q.m('ABSOLUTE',q.sub(q.add(s.outputs[2],q.mul(q.sub(n,.5),.45)),1.05)),.52,.42); v=nd(t,'TexVoronoi',{'Scale':7.5}); v.feature='F1'; v2=nd(t,'TexVoronoi',{'Scale':21.}); 
    bc=p.inputs['Base Color'].links[0].from_socket; coal=q.mix(q.noise(g,9.,4,.6),(.004,.004,.0045),(.020,.019,.019)); t.links.new(q.mix(band,bc,coal),p.inputs['Base Color']); rl=p.inputs['Roughness'].links[0].from_socket; cr=nd(t,'SeparateColor',[v.outputs['Color']]).outputs[0]; t.links.new(q.add(q.mul(rl,q.sub(1.,band)),q.mul(band,q.add(.20,q.mul(cr,.42)))),p.inputs['Roughness'])
    b0=p.inputs['Normal'].links[0].from_socket; bp_=nd(t,'Bump',{'Strength':.85,'Distance':.05,'Height':q.mul(band,q.add(cr,q.mul(nd(t,'SeparateColor',[v2.outputs['Color']]).outputs[0],.35)))}); t.links.new(b0,bp_.inputs['Normal']); t.links.new(bp_.outputs[0],p.inputs['Normal']); MM['rock']=m
    MM['iron']=grime(mat('iron',(.05,.035,.028),.45,.8),.2,18,.4); MM['tin']=grime(mat('tin',(.10,.09,.08),.4,.9),.2,30); MM['cloth']=grime(mat('capc',(.045,.038,.032),.95),.05,60,.5); MM['flame']=emitmat('lampf',(1.,.52,.16),75); return MM
def tunnel(y0=-4,y1=34,w=1.45,h=2.25,seed=3,nu=260,bend=0.):
    "hewn drift: floor, walls and roof as one displaced skin, points spread evenly so no strip of rock is stretched"
    L=y1-y0; nv=int(L/.032); e=.42; a=np.linspace(-.02,1.02,6000); th=math.pi*(1.5-2*a); cs,sn=np.cos(th),np.sin(th); x=w*np.sign(cs)*np.abs(cs)**e; z=h/2+h/2*np.sign(sn)*np.abs(sn)**e; l=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(z)))]); S=np.linspace(0,l[-1],nu); x=np.interp(S,l,x); z=np.interp(S,l,z); yy=np.linspace(y0,y1,nv); S_g,Y=np.meshgrid(S,yy)
    tx,tz=np.gradient(x),np.gradient(z); k=np.maximum(np.hypot(tx,tz),1e-6); nx_,nz=-tz/k,tx/k; o=np.sign((x*nx_+(z-h/2)*nz).mean()); nx_,nz=nx_*o,nz*o # outward
    g=np.ones(9)/9; nx_=np.convolve(np.pad(nx_,4,'edge'),g,'valid'); nz=np.convolve(np.pad(nz,4,'edge'),g,'valid')
    def facets(cs_,tilt,sd): # rock broken by picks: each cell is one flat face at its own angle and depth
        rg=np.random.default_rng(sd); G=(int(S[-1]/cs_)+4,int(L/cs_)+4); jx,jy,h_,ta,tb=[rg.random(G) for _ in range(5)]; u=S_g/cs_+1; v=(Y-y0)/cs_*.8+1; iu,iv=np.floor(u).astype(int),np.floor(v).astype(int); bd=np.full(u.shape,9.); out=np.zeros(u.shape)
        for a_ in(-1,0,1):
            for b_ in(-1,0,1): p_=np.clip(iu+a_,0,G[0]-1); q_=np.clip(iv+b_,0,G[1]-1); du=u-(p_+jx[p_,q_]); dv=v-(q_+jy[p_,q_]); dd=du*du+dv*dv; k_=dd<bd; bd=np.where(k_,dd,bd); out=np.where(k_,(h_[p_,q_]-.5)*.8+tilt*((ta[p_,q_]-.5)*du+(tb[p_,q_]-.5)*dv),out)
        return out*cs_
    r=fbm(S_g,Y,1.6,3,seed,.45); wall=np.clip((z-.04)*4,0,1)[None]; d=(.12*r+.40*facets(.46,1.2,seed)+.36*facets(.17,1.2,seed+1)+.26*facets(.075,1.1,seed+2)+.05)*(.18+.82*wall); X=x[None]+d*nx_[None]; Z=z[None]+d*nz[None]; Z=np.where(Z<.03,Z*.35,Z); X=X+bend*(Y/20.)**2
    i=np.arange(nv-1)[:,None]*nu+np.arange(nu-1)[None]; F=np.stack([i,i+nu,i+nu+1,i+1],-1).reshape(-1,4); npmesh('tunnel',np.stack([X,Y,Z],-1).reshape(-1,3),F,MM['rock'],None,(0,0,0),False)
    return lambda y:bend*(y/20.)**2
def timbers(y0,y1,cx,w=1.38,h=2.12,step=1.35,seed=2):
    r=random.Random(seed); y=y0; i=0; wd=tex('rough_wood',.9,1,(.36,.29,.23),1.6); lg=tex('weathered_brown_planks',.8,1,(.30,.25,.21),1.4)
    while y<y1:
        c=cx(y); j=lambda s:r.gauss(0,s); log((c-w+j(.03),y+j(.05),-.05),(c-w+.10+j(.03),y+j(.03),h-.1),.105,wd,i); log((c+w+j(.03),y+j(.05),-.05),(c+w-.10+j(.03),y+j(.03),h-.1),.105,wd,i+50); log((c-w-.12,y+j(.02),h+j(.02)),(c+w+.12,y+j(.02),h+j(.03)),.125,wd,i+90)
        b=bmesh.new()
        for q in np.arange(-w+.05,w,.21):
            if r.random()<.78: box(b,(c+q+j(.02),y+step/2,h+.14+j(.012)),(.18,step+.25,.03))
        for s in(-1,1):
            for z in np.arange(.5,h,.27):
                if r.random()<.42: box(b,(c+s*(w+.07)+j(.012),y+step/2,z+j(.03)),(.03,step+.2,.2))
        obj('lag',b,[lg]); y+=step+j(.06); i+=1
def rails(y0,y1,cx,g=.45):
    r=random.Random(1); b=bmesh.new(); s=bmesh.new()
    for y in np.arange(y0,y1,.62): m=len(s.verts); box(s,(cx(y),y+r.gauss(0,.03),.035),(1.05,.15,.09),0,.01)
    for y in np.arange(y0,y1,.5):
        for q in(-g,g): box(b,(cx(y)+q,y+.25,.115),(.035,.505,.055)); box(b,(cx(y)+q,y+.25,.085),(.07,.505,.012))
    obj('rail',b,[MM['iron']]); obj('tie',s,[tex('rough_wood',.8,1,(.22,.18,.15),1.5)])
def nolight(l,obs):
    "the wick must not burn out the cap it sits on"
    k=bpy.data.collections.new('nl'); [k.objects.link(o) for o in obs]; l.light_linking.receiver_collection=k
    for q in k.collection_objects: q.light_linking.link_state='EXCLUDE'
def soot(ms,amt=.7,seed=0,col=(.022,.018,.015)):
    "coal dust worked into skin and cloth: patchy, heavier low on the body and in the folds"
    done={}
    for o in ms:
        for sl in o.material_slots:
            m=sl.material
            if not m or m.name in done or not m.use_nodes: continue
            done[m.name]=1; t=m.node_tree; q=M(t); p=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if not p: continue
            c=nd(t,'TexCoord').outputs['Generated']; n=q.add(q.mul(q.noise(c,5.+seed*.3,7,.72),.7),q.mul(q.noise(c,31.,4,.6),.3)); k=q.mul(q.add(.42,q.mul(q.ss(n,.42,.58),.58)),amt); L=p.inputs['Base Color'].links; b=L[0].from_socket if L else tuple(p.inputs['Base Color'].default_value)[:3]; t.links.new(q.mix(k,b,col),p.inputs['Base Color'])
def cap(a,av,lit=True,e=2.6,n=1,seed=0):
    "soft cloth cap with a small oil-wick lamp hooked on the front"
    z,x,y,dy,dx=headtop(av); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=16,radius=1)
    for v in b.verts: d=v.co.copy(); k=1+.13*noise.noise(d*3+Vector((seed,0,0))); v.co=Vector((d.x*(dx/2+.010)*k,d.y*(dy/2+.012)*k,(max(d.z,-.12)*(.066+.035*max(0,d.y)))))
    c=obj('cap',b,[MM['cloth']]); c.location=(x,y,z-.062); [setattr(p,'use_smooth',True) for p in c.data.polygons]; br=scatter('brim',[(0,0,0,(.085,.065,.007))],MM['cloth'],sub=3); br.location=(x,y-dy/2-.035,z-.072); L=(x,y-dy/2-.045,z-.015); t=scatter('lamp',[(0,0,0,(.021,.021,.026)),(0,0,.02,(.012,.012,.018)),(0,-.018,.018,(.006,.022,.006))],MM['tin'],sub=2); t.location=L; bpy.context.view_layer.update(); H='Bip01 Head'; P_=[c,br,t]
    if lit: f=scatter('wick',[(0,-.036,.036,(.007,.007,.019)),(0,-.038,.055,(.0035,.0035,.013))],MM['flame'],sub=2); f.location=L; P_.append(f); f.visible_shadow=False; l=light('POINT',(L[0],L[1]-.075,L[2]+.06),e,(1.,.55,.22),.02); P_.append(l); nolight(l,[c,br,t]); (flick(l,n,seed*7.+1,.25) if n>1 else None)
    bpy.context.view_layer.update()
    for o in P_: wear(a,av,H,o,Matrix())
MIN=[('Wood_Male_01',(.20,.18,.17)),('Male_Adult_02',(.16,.14,.12)),('Gardener_Male_01',(.35,.30,.26)),('Male_Adult_03',(.26,.23,.21)),('Business_Male_06',(.20,.18,.16))]
def miner(k,cl,loc,yaw,ph,n,fn=None,lit=True,e=2.6,so=.88,**kw): av,t=MIN[k%5]; a,ms=person(av,cl,loc,math.radians(yaw),n,ph,tint=t,fn=fn,**kw); soot(ms,so,k); cap(a,av,lit,e,n,k); return a,ms,av
def set_mine(y1=34,puddle=True):
    mmats(); cx=tunnel(y1=y1); timbers(-3.4,y1-1,cx); rails(-4,y1,cx); r=random.Random(8); world((.0,.0,.0),0)
    pts=[]; 
    for _ in range(900): s=r.choice((-1,1)); y=r.uniform(-3,y1-2); q=.02+r.random()**3*.10; pts.append((cx(y)+s*(1.32-abs(r.gauss(0,.22))),y,q*.4,(q,q*r.uniform(.6,1),q*r.uniform(.5,.9))))
    chunks('rubble',pts,MM['rock'],8)
    if puddle: w=mat('mw',(.008,.007,.006),.05); cube('pud',(0,14,.052),(2.5,40,.002),w)
    return cx
def handlamp(loc,e,n,seed=3,lean=None,on=True):
    "small tin oil lamp with an open wick: flame kept separate so it can lean, shrink and go out"
    t=scatter('hl',[(0,0,0,(.030,.030,.026)),(0,0,.022,(.026,.026,.012)),(0,0,.036,(.010,.010,.016)),(.0,-.026,.026,(.007,.022,.007))],MM['tin'],sub=3); t.location=loc; m,tr,q,o=newmat('wickm'); c=nd(tr,'TexCoord').outputs['Generated']; s=nd(tr,'SeparateXYZ',[c]); st=q.val('st',26.); r=q.mix(q.ss(s.outputs[2],.05,.42),(.10,.16,.9),(1.,.50,.13)); tr.links.new(nd(tr,'Emission',[r,q.mul(st,q.add(.25,q.ss(s.outputs[2],.1,.6)))]).outputs[0],o.inputs[0])
    b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=24,v_segments=24,radius=1)
    for v in b.verts: z=(v.co.z+1)/2; k=(1-z)**.75*z**.35*1.7; v.co=Vector((v.co.x*.0085*k/max(.05,math.sqrt(1-min(.9999,v.co.z**2))) if abs(v.co.z)<.999 else 0,v.co.y*.0085*k/max(.05,math.sqrt(1-min(.9999,v.co.z**2))) if abs(v.co.z)<.999 else 0,z*.050))
    f=obj('wick',b,[m],(loc[0],loc[1]-.046,loc[2]+.030)); [setattr(p,'use_smooth',True) for p in f.data.polygons]; f.visible_shadow=False; f.visible_diffuse=False; l=light('POINT',(loc[0],loc[1]-.046,loc[2]+.062),e,(1.,.55,.22),.012); nolight(l,[t]); return t,f,l,m
E_=lambda k,d:float(os.environ.get(k,d))
def palms(t,X,I,h):
    "fingers up and curled round the flame"
    for s,k in(('R',1),('L',-1)): turn(X,I,(f'Bip01 {s} Hand',f'Bip01 {s} Finger'),rot((0,0,1),math.radians(E_('PY',-18)*k))@rot((1,0,0),-math.radians(E_('PX',34)))); turn(X,I,(f'Bip01 {s} Finger',),rot((0,0,1),math.radians(E_('PF',26)*k)))
    return X,h
def build(shot,spp,WH):
    n=dict(m1=84,m2=96,m3=168,m4=84)[shot]; common.init(spp,*WH,exposure=.3,bloom=.5,bthr=1.1); vol_settings(1.,64)
    if shot=='m1': # a hand around the flame, moments before
        cx=set_mine(22); volume((0,9,1.2),(3.2,30,2.8),.020,(1,.90,.78),.5); from ad_syc2 import cup
        a,ms,av=miner(0,'m_idle_neutral_01',(-.02,1.55,.03),6,1.,n,chain(cup(up=E_('U',40),fore=E_('F',112),yaw=E_('Y',12)),palms),lit=False); miner(3,'m_work_mid',(-.75,5.4,.03),160,3.,n,None,True,3.); miner(2,'m_walk_slow_01',(.62,8.6,.03),4,.3,n,None,True,3.)
        bpy.context.view_layer.update(); common.S.frame_set(1); w=lambda b:a.matrix_world@a.pose.bones[b].head; L,R_=w('Bip01 L Hand'),w('Bip01 R Hand'); print('NOTE hands',[round(v,3) for v in L],[round(v,3) for v in R_],[round(v,2) for v in w('Bip01 Head')]); p=(L+R_)/2+Vector((0,-.055,-.02)); t,f,l,m=handlamp(p,1.7,n)
        for k in range(1,n+1): tt=(k-1)/FPS; g=ease((tt-1.7)/1.2); x=noise.noise(Vector((k*.35,1,0))); f.rotation_euler=(math.radians(8*x-34*g*(.8+.4*noise.noise(Vector((k*.6,5,0))))),math.radians(9*noise.noise(Vector((k*.3,7,0)))),0); f.scale=(1,1,1+.22*x+.35*g); l.data.energy=1.7*(1+.25*x+.3*g); f.keyframe_insert('rotation_euler',frame=k); f.keyframe_insert('scale',frame=k); l.data.keyframe_insert('energy',frame=k)
        c=cam(58,2.); camrun(c,n,lambda t,u:(p.x+.20-.02*t,p.y-1.02+.05*t,p.z+.10),lambda t,u:(p.x+.02,p.y+.1,p.z+.12),lambda t,u:.98-.05*t,(.008,.006),1.2)
    if shot=='m3': # after. the last lamp burns down in bad air
        cx=set_mine(20,False); volume((0,8,1.2),(3.2,28,2.8),.055,(1,.88,.74),.5); common.S.view_settings.exposure=.55; r=random.Random(3)
        pts=[(cx(y)+r.uniform(-1.2,1.2),y,q*.30,(q,q*r.uniform(.6,1),q*r.uniform(.5,.9))) for y,q in[(r.uniform(.6,9),.02+r.random()**4*.26) for _ in range(520)]]; pts=[p for p in pts if p[1]>2.7 or p[3][0]<.045 or abs(p[0]-cx(p[1]))>.85]; chunks('fall',pts,MM['rock'],5); wd=tex('rough_wood',.9,1,(.30,.25,.20),1.6); log((-1.2,4.4,1.7),(1.0,3.2,.12),.10,wd,3); log((1.2,6.,2.0),(-.6,5.,.1),.10,wd,8)
        P0=(-.17,1.58,.107); t,f,l,m=handlamp(P0,2.6,n); t.rotation_euler=(0,.0,.5)
        # a hand on the rail, still; the rest of him stays in the dark
        a,ms,av=miner(0,'m_idle_neutral_01',(.86,2.36,.03),-28,0,n,topple(-9,.5,87,arms=118,knees=10,thick=.10),lit=False,so=.55); ad=a.matrix_world.copy(); bpy.context.view_layer.update(); print('NOTE hand',[[round(v,2) for v in a.matrix_world@a.pose.bones[b].head] for b in('Bip01 L Hand','Bip01 R Hand','Bip01 Head')],'low',round(lowest(a,ms),3)); a.location.z-=lowest(a,ms)-.03; bpy.context.view_layer.update(); H_=a.matrix_world@a.pose.bones['Bip01 R Hand'].head; a.location.x+=.17-H_.x; a.location.y+=1.80-H_.y; a.location.z+=-.04; bpy.context.view_layer.update(); print('NOTE hand2',[[round(v,2) for v in a.matrix_world@a.pose.bones[b].head] for b in('Bip01 L Hand','Bip01 R Hand','Bip01 Head')])
        c_=blob('capf',MM['cloth'],(.115,.125,.052),4,.12); c_.location=(.17,2.02,.055)
        r2=random.Random(6); mo=emitmat('mote',(1.,.55,.25),.55); 
        for k in range(8): o=scatter('mote',[(r2.uniform(-.9,.7),r2.uniform(.7,3.2),r2.uniform(.0,1.1),(r2.uniform(.0006,.0018),)*3) for _ in range(90)],mo,sub=1); [setattr(o,'location',(.02*(q-1)/FPS*(k-4)*.3,-.01*(q-1)/FPS,.10-.035*(1+k*.1)*(q-1)/FPS)) or o.keyframe_insert('location',frame=q) for q in(1,n)]; lin(o)
        for k in range(1,n+1):
            tt=(k-1)/FPS; g=max(0.,1-.72*ease((tt-.8)/4.2)); d=1-ease((tt-5.5)/.75); g*=d; x=noise.noise(Vector((k*.42,2,0))); q=max(.001,g*(1+.28*x)); f.scale=(max(.001,q**.6),max(.001,q**.6),q); f.rotation_euler=(math.radians(10*x),math.radians(12*noise.noise(Vector((k*.3,6,0)))),0); l.data.energy=2.6*q**1.1; l.data.color=(1.,.55-.10*(1-g),.22-.10*(1-g)); f.hide_render=g<.004
            for ob,pr in((f,'scale'),(f,'rotation_euler'),(f,'hide_render')): ob.keyframe_insert(pr,frame=k)
            l.data.keyframe_insert('energy',frame=k)
        hl2=light('AREA',(-.1,1.2,.75),.8,(1.,.55,.26),.3); aim(hl2,(.4,1.9,.1)); c=cam(40,3.6); camrun(c,n,lambda t,u:(-.40+.012*t,.36+.03*t,.30),lambda t,u:(.02,2.2,.13),lambda t,u:lerp(1.22,1.10,u),(.002,.002),.5)
    if shot=='m4': # the pit head: families wait in the sun
        mmats(); common.S.view_settings.exposure=-.6; hdri('kloofendal_43d_clear_puresky',.75,2.2); sunlamp(Vector((-.62,.35,.62)).normalized(),4.6,(1.,.93,.80),.012); hills(drygrass(.92,.75),5,40,n=460,flat=46,trees=190,roll=1); dt=tex('dirt_floor',.3,1,(.62,.54,.46),1.4)
        X,Y=np.meshgrid(np.linspace(-34,34,260),np.linspace(-8,52,240)); Z=.07+.06*fbm(X,Y,3.,5,9)-.35*np.clip((np.hypot(X/34,(Y-22)/30)-.78)*4,0,1); i=np.arange(239)[:,None]*260+np.arange(259)[None]; npmesh('yard',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i,i+1,i+261,i+260],-1).reshape(-1,4),dt)
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=6,radius=1); [setattr(v,'co',Vector((v.co.x*17,v.co.y*11,max(-.2,v.co.z*6.2)))*(1+.13*noise.fractal(v.co*2.6,1.,2.,5))) for v in b.verts]; obj('tip',b,[tex('dark_rock',.5,1,(.20,.19,.19),1.5)],(25,44,-.6))
        wd=tex('rough_wood',.7,1,(.62,.54,.46),1.4); H=11.5; HX,HY=1.2,30.
        for s in(-1,1): log((HX+s*2.4,HY-2.2,0),(HX+s*1.1,HY-.6,H),.19,wd,1); log((HX+s*2.4,HY+6.5,0),(HX+s*1.1,HY+.4,H),.19,wd,3); log((HX+s*2.4,HY+1.5,0),(HX+s*1.1,HY,H),.17,wd,5); [log((HX+s*(2.4-1.3*z/H),HY-2.2+1.6*z/H,z),(HX+s*(2.4-1.3*z/H),HY+6.5-6.1*z/H,z),.10,wd,int(z)) for z in(2.6,5.4,8.2)]
        for z in(2.6,5.4,8.2,H-.1): q=2.4-1.3*z/H; log((HX-q-.2,HY-2.2+1.6*z/H,z),(HX+q+.2,HY-2.2+1.6*z/H,z),.12,wd,int(z*3)); log((HX-q,HY-2.2+1.6*z/H,z),(HX+q*.8,HY-2.2+1.6*min(H,z+2.7)/H,min(H,z+2.7)),.07,wd,int(z*5))
        w=bpy.data.curves.new('wh','CURVE'); w.dimensions='3D'; w.bevel_depth=.07; s_=w.splines.new('POLY'); s_.points.add(47); [setattr(s_.points[k],'co',(0,1.35*math.cos(k/48*6.283),1.35*math.sin(k/48*6.283),1)) for k in range(48)]; s_.use_cyclic_u=True; w.materials.append(MM['iron']); wo=link(bpy.data.objects.new('wh',w)); wo.location=(HX,HY-.2,H+.9); [setattr(stick((0,0,0),(0,1.33*math.cos(k*.785),1.33*math.sin(k*.785)),.03,MM['iron']),'parent',wo) for k in range(8)]; wire((HX,HY-1.5,H+.9),(HX,HY-1.5,.4),0,MM['iron'],.022); wire((HX,HY+.9,H+1.6),(9.5,HY+16,3.4),.3,MM['iron'],.022)
        from ad_china import smoke_v; house(9.5,HY+15,8,11,4.6,-1,5,'b1',porch=False); house(-9,HY+5,7,9,3.1,1,6,'b2'); house(-10,HY+17,6.5,8,3.,1,7,'b3'); house(-17,HY+30,6,8,3.,1,8,'b1'); house(14,HY+34,6,8,3.,-1,9,'b2')
        cube('st',(13.5,HY+20,4.5),(1.1,1.1,9.),tex('brick_wall_10',.5,1,(.7,.5,.42)))
        smoke_v((HX,HY+1.5,-.6),17,60,n,.55,1.1,(.05,.045,.042)); L_=[((-1.35,3.4,.08),176,1.,1,(.030,.026,.034),(.085,.030,.026),None),((.62,2.75,.08),183,2.,2,(.075,.055,.045),(.020,.022,.030),None),((1.95,4.6,.08),170,3.,3,(.035,.045,.075),(.10,.075,.05),None),((-3.0,6.6,.08),165,4.,4,(.075,.03,.025),(.045,.04,.035),(.12,.10,.08)),((3.6,8.2,.08),190,5.,5,(.03,.03,.03),(.09,.08,.07),(.05,.045,.045)),((-.6,10.4,.08),172,1.5,6,(.09,.07,.05),(.025,.022,.022),(.13,.11,.09))]
        for loc,yw,ph,sd,sk,sh,bo in L_: lady(n,loc,yw,ph,sd,sk=sk,sh=sh,bo=bo,cl='f_idle_neutral_01' if sd%2 else 'f_idle_neutral_03',loose=1.06)
        for av,cl,loc,yw,ph,h in(('Male_Adult_02','m_idle_neutral_01',(-2.1,8.4,.08),178,2.,'slouch'),('Wood_Male_01','m_idle_nervous_01',(2.7,12.,.08),185,1.,'bowler'),('Gardener_Male_01','m_run_slow_01',(-1.6,17.,.08),190,.3,'slouch'),('Male_Adult_03','m_idle_neutral_03',(5.2,14.5,.08),200,4.,'slouch'),('Business_Male_06','m_idle_neutral_01',(-5.0,13.,.08),150,3.,'bowler'),('Male_Adult_07','m_walk_neutral_01',(1.0,21.,.08),180,.6,'slouch')): townsman(n,av,cl,loc,yw,ph,h,(.36,.32,.28))
        blades(60000,lambda X,Y:.07+.06*fbm(X,Y,3.,5,9),-26,26,1.,26,(.05,.30),6,.8,col=(.50,.40,.22)); volume((0,60,14),(260,200,30),.0011,(1,.94,.84),.6)
        c=cam(38,2.8); camrun(c,n,lambda t,u:(-.35+.10*t,.2+.02*t,1.55),lambda t,u:(.35,20,3.5),lambda t,u:3.4,(.010,.004),1.)
    if shot=='m2': # the flame comes down the drift
        cx=set_mine(); C=(.12,-.4,1.38); volume((0,14,1.2),(3.2,40,2.8),.012,(1,.88,.75),.55)
        T=template('cart3',1.95,1); darken_all([m for x in T[0] for m in x[3]],(.55,.5,.46)); put_(T,(0,8.6,.13),0,.92)
        # three men, each in his own lane: two get past the lens, the last is still running when the front takes him and throws him down
        miner(2,'m_run_fast_01',(-.60,6.6,.03),5,.2,n,duck(12),lit=False); miner(0,'m_run_neutral_01',(.70,8.0,.03),2,.55,n,chain(aim_arms(-1,'L',118,10),duck(8))); miner(3,'m_run_fast_01',(-.30,15.9,.03),3,.1,n,chain(skid(2.96,.35),duck(14),topple(2.94,.55,88,spin=-14,knees=30,arms=95,cf=1.1)),speed=.76)
        # one front of burning gas: each stretch of the drift ignites as the front gets there, keeps burning, and the front stops at the lens
        front=lambda t:max(-.75,17.6-1.0*t-1.36*t*t); hitf=lambda y:next((f for f in range(1,n+1) if front((f-1)/FPS)<=y),n) if y<17.5 else -14
        def burn(born,seed): # card frame for film frame f: swell 6 to 46 in real time, then roll between 24 and 50 so it never burns out
            def g(f):
                k=max(0,f-born)*1.25+6
                if k<=46: return int(k)
                z=(k-46+seed*7)%44; return int(46-z) if z<22 else int(24+z-22)
            return g
        ys=[18.6,17.8,17.0]+[17.0-.86*i for i in range(1,20)]+[-.12,-.75]; r=random.Random(8)
        for i,y in enumerate(ys):
            near=y<4; born=hitf(y)-7; o=flame('boom',(cx(y)+r.uniform(-.28,.28)*(.5 if near else 1),y,-.35-.2*r.random()),4.5+.8*r.random(),20,n,C,st=3.8 if y>3 else 4.4 if y>1 else 6.5,hot=.55,smoke=0,solid=.93,sx=1.1,flip=bool(i%2),idx=burn(born,i))
            if born>1:
                for f,v in((1,True),(born,False)): o.hide_render=v; o.keyframe_insert('hide_render',frame=f)
        L1=light("POINT",(0,17,1.25),260,(1.,.42,.12),.7); L2=light("AREA",(0,20.,1.2),360,(1.,.46,.15),2.); L2.data.size=2.2; L2.rotation_euler=(math.radians(-90),0,0)
        for f in range(1,n+1,3):
            y=front((f-1)/FPS)
            for L,d,e0 in((L1,.7,260),(L2,3.,360)): L.location=(cx(y+d),y+d,1.25); L.data.energy=e0*(.55+.45*min(1,(17.6-y)/9)) ; L.keyframe_insert('location',frame=f); L.data.keyframe_insert('energy',frame=f)
        kl=light('POINT',(C[0]-1.0,C[1]+1.1,C[2]-.55),44,(1.,.60,.30),.05); flick(kl,n,5.,.2)
        embers(240,(2.4,14,2.),(0,15,.2),(.0015,.0045),40,2,n,(0,-3.2,.2))
        c=cam(30,2.4); camrun(c,n,lambda t,u:(C[0],C[1]-.35*t,C[2]),lambda t,u:(.02,12,1.12),lambda t,u:6.4-3.9*ease(min(1,max(0,(t-.4)/1.1))),(.03,.012),2.4)
    return n
