# version 2, before the car: river, the table, Chinatown
from v_kit import *
from v_edl import NEED
import ad_china as AC, ad_river as AR, v_land as LD
def oaktree(x,y,z,s,yaw): return AR.oak(x,y,z,s,yaw)
def tuleboat2(x,y,z,yaw,L=3.5):
    "canoe of three tule bundles, drawn reed by reed and tied with cord"
    r=np.random.default_rng(3); m,t,q,o=newmat('tulereed'); g=nd(t,'NewGeometry').outputs['Random Per Island']; c=q.mix(q.ss(g,0.,1.),(.050,.040,.020),(.20,.155,.080)); c=q.mix(q.ss(q.noise(nd(t,'TexCoord').outputs['Object'],3.,5,.6),.45,.7),c,q.mix(1.,c,(.45,.45,.42),'MULTIPLY')); p=nd(t,'BsdfPrincipled',{'Base Color':c,'Roughness':.62}); t.links.new(p.outputs[0],o.inputs[0]); V=[];F=[];nv=0; ns=46
    e=link(bpy.data.objects.new('tb',None))
    for off,zz,R_,cnt in((-.23,.10,.165,260),(.23,.10,.165,260),(0,.0,.20,260)):
        for k in range(cnt):
            a=r.random()*6.283; rr=R_*(1+r.normal(0,.035)); w=r.uniform(.0045,.0085); u=np.linspace(-1+r.uniform(-.03,.10),1-r.uniform(-.03,.10),ns); s=np.clip(1-np.abs(u)**3.2,.012,1)**.5; tie=1-.10*np.exp(-((np.abs((u*L/2+.25)%.5-.25))/.035)**2); wob=r.uniform(0,9); cy=off*(1-np.abs(u)**2.5)+np.cos(a+.10*np.sin(u*3+wob))*rr*s*tie; cz=zz+.44*np.abs(u)**3.4+np.sin(a+.10*np.sin(u*3+wob))*rr*s*tie; P_=np.stack([u*L/2,cy,cz],-1); n1=np.array([0,math.cos(a),math.sin(a)]); n2=np.array([0,-math.sin(a),math.cos(a)]); ring=np.stack([P_+n1*w,P_+n2*w,P_-n1*w*.4,P_-n2*w],1).reshape(-1,3); i=np.arange(ns-1)[:,None]*4+np.arange(4)[None]; j=np.arange(ns-1)[:,None]*4+(np.arange(4)[None]+1)%4; V.append(ring); F.append(np.stack([i,j,j+4,i+4],-1).reshape(-1,4)+nv); nv+=len(ring)
    ob=npmesh('tuleb',np.concatenate(V),np.concatenate(F),m); ob.parent=e; cd=mat('cord',(.05,.035,.02),.9)
    for off,zz,R_ in((-.23,.10,.165),(.23,.10,.165),(0,.0,.20)):
        for q_ in np.arange(-1.5,1.51,.5):
            u=q_/(L/2); s=(1-abs(u)**3.2)**.5; cu=bpy.data.curves.new('cd','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.006; sp=cu.splines.new('POLY'); sp.points.add(23); [setattr(sp.points[k],'co',(q_+.01*math.sin(k),off*(1-abs(u)**2.5)+math.cos(k/24*6.283)*R_*s*.945,zz+.44*abs(u)**3.4+math.sin(k/24*6.283)*R_*s*.945,1)) for k in range(24)]; sp.use_cyclic_u=True; cu.materials.append(cd); ob=link(bpy.data.objects.new('cd',cu)); ob.parent=e
    core=bpy.data.materials.get('dkcore') or mat('dkcore',(.02,.015,.008),1.)
    for off,zz,R_ in((-.23,.10,.150),(.23,.10,.150),(0,.0,.18)):
        us=np.linspace(-.97,.97,60); a=np.linspace(0,6.283,25)[:-1]; s=np.clip(1-np.abs(us)**3.2,.01,1)**.5; VV=np.stack([np.repeat(us*L/2,24),(off*(1-np.abs(us)**2.5))[:,None].repeat(24,1).ravel()+(np.cos(a)[None]*R_*s[:,None]).ravel(),(zz+.44*np.abs(us)**3.4)[:,None].repeat(24,1).ravel()+(np.sin(a)[None]*R_*s[:,None]).ravel()],-1); i=np.arange(59)[:,None]*24+np.arange(24)[None]; j=np.arange(59)[:,None]*24+(np.arange(24)[None]+1)%24; ob=npmesh('core',VV,np.stack([i,j,j+24,i+24],-1).reshape(-1,4),core); ob.parent=e
    e.location=(x,y,z); e.rotation_euler=(0,0,yaw); return e
def shore_bits(zg,r,cut):
    "what lies on a landing people use: flattened tules, gravel, driftwood, bark"
    b=bmesh.new(); gx=np.arange(-7,7.01,.04); gy=np.arange(.4,9.41,.04); GG=zg(*np.meshgrid(gx,gy))
    def z(x,y): u=min(max((x+7)/.04,0),len(gx)-1.01); v=min(max((y-.4)/.04,0),len(gy)-1.01); i,j=int(u),int(v); u-=i; v-=j; return float((GG[j,i]*(1-u)+GG[j,i+1]*u)*(1-v)+(GG[j+1,i]*(1-u)+GG[j+1,i+1]*u)*v)
    for _ in range(2600):
        x=r.uniform(-5.5,5.5); y=r.uniform(1.2,8.2); a=r.gauss(1.2,.9); L=r.uniform(.12,.75); w=r.uniform(.002,.006); pr=None; cv=r.gauss(0,.5)
        for k in range(7): u=k/6; aa=a+cv*u; q=Vector((x+math.cos(aa)*L*u,y+math.sin(aa)*L*u,0)); q.z=z(q.x,q.y)+.006+.014*math.sin(3.14*u)*r.random(); d=Vector((-math.sin(aa),math.cos(aa),.25*r.gauss(0,1)))*w*(1-.6*u); c=(b.verts.new(q-d),b.verts.new(q+d)); (b.faces.new((pr[0],pr[1],c[1],c[0])) if pr else None); pr=c
    obj('flat',b,[mat('tuleflat',(.085,.066,.036),.85)]); st=tex('dark_rock',.8,1,(.80,.72,.62)); P_=[]
    for _ in range(3800): x=r.uniform(-5,5); y=1.0+r.random()**1.5*7.4; q=.0025+r.random()**7*.042; P_.append((x,y,z(x,y)-q*r.uniform(-.15,.35),(q,q*r.uniform(.6,1),q*r.uniform(.35,.6))))
    chunks('grav',[(a_,b_,c_-d_[2]*.35,d_) for a_,b_,c_,d_ in P_],st,6,smooth=True,worn=.9); dw=tex('weathered_planks',1.2,1,(.46,.42,.37),1.4); [log((x,y,z(x,y)+.03),(x+dx,y+dy,z(x+dx,y+dy)+.05),rr,dw,sd) for x,y,dx,dy,rr,sd in((-2.6,5.2,1.3,.35,.045,3),(3.2,4.4,-.9,.5,.030,8),(1.1,7.6,.8,-.12,.028,5))]
def build(shot,spp,WH):
    n=NEED[shot]; common.init(spp,*WH,exposure=.2,bloom=.45,bthr=1.1); vol_settings(1.,64)
    if shot in('d3','d4'): # the table after the picnic: everyone has gone, one lantern is still lit
        DB=float(os.environ.get('DB','222')); omats(); common.S.view_settings.exposure=.55; skydusk((.010,.017,.040),(.040,.040,.058),(.42,.17,.062),.62,5.6,.42); fn=lambda X,Y:.05*fbm(X,Y,7.,4,4,.5)+.015*fbm(X,Y,1.2,3,5)-6.*np.clip((Y-20+2*fbm(X,Y,20.,3,6))/16,0,1)**1.4; terrain('bluff',90,300,fn,drygrass(.8),(0,20,0)); wt=mat('riv',(.010,.014,.018),.05); terrain('rw',1300,500,lambda X,Y:.05*fbm(X,Y,11.,4,2,.5)+.02*fbm(X,Y,2.4,3,5),wt,(0,680,-5.2)); LD.skyline(38.0184,-121.8195,DB,1.,(.014,.014,.016),(.105,.062,.050),13000.,r0=700.,half=80,z=-6.)
        blades(150000,fn,-16,16,.4,26,(.08,.42),5,1.,holes=[(-1.75,1.95,1.9,4.2)],col=(.40,.31,.15)); oaktree(3.6,9.0,0,.95,.6)
        wd=tex('brown_planks_09',.42,1,(.40,.31,.23),1.1); wd2=tex('weathered_brown_planks',.7,1,(.50,.42,.34),1.4); b=bmesh.new(); r=random.Random(4)
        for i in range(5): box(b,(r.gauss(0,.01),2.60+i*.172,.755+r.gauss(0,.0015)),(3.5,.168,.032),0,.004)
        obj('top',b,[wd]); b=bmesh.new(); [(box(b,(x,2.94,.70),(.09,.80,.07)),box(b,(x,2.70,.36),(.08,.08,.70)),box(b,(x,3.18,.36),(.08,.08,.70))) for x in(-1.45,1.45)]
        for y in(2.02,3.86): box(b,(0,y,.43),(3.2,.27,.040),0,.004); [box(b,(x,y,.21),(.05,.22,.42)) for x in(-1.35,1.35)]
        obj('frame',b,[wd2]); G=PH('brass_goblets'); Z=.772
        L=Lamp((-.52,2.98,Z),2.7 if shot=='d3' else 2.5,.6,n=n,seed=2); L.run()
        for nm,x,y,a,ro in(('brass_goblet_01',-.16,3.13,.3,None),('brass_goblet_02',.62,2.74,.4,(1.5,.0,.9))): T=part(G,nm); put_(T,(x,y,Z+(.022 if ro else 0)),a,.74,rot3=ro)
        cup=PH('tea_set_01'); print('NOTE cups',sorted({(x[2],) for x in cup[0]}))
        put_(PH('carved_wooden_plate',.24),(-.86,2.80,Z),.4); put_(PH('wooden_bowl_01',.20),(-1.02,3.10,Z),.8); put_(PH('wooden_bowl_01',.16),(.34,3.06,Z),2.); put_(PH('wicker_basket_02',.44),(1.12,3.0,Z),.5); put_(PH('wooden_bowl_01',.15),(1.42,2.84,Z),1.)
        H1=template('hatold',.38,0); darken_all([m for x in H1[0] for m in x[3]],(.62,.54,.46)); put_(H1,(-.10,2.03,.452),.7,1.); H2=template('bowler',.30,0); darken_all([m for x in H2[0] for m in x[3]],(.7,.64,.58)); put_(H2,(-.13,2.74,Z),2.1,.96); put_(H1,(1.0,2.02,.452),2.4,.95)
        cl=cloth((.20,.175,.145),3)
        def drape(x,y,w,d,ang,seed): # napkin left in a heap
            g=np.linspace(-1,1,70); X,Y=np.meshgrid(g,g); rr=np.hypot(X,Y); Zz=.020*np.abs(fbm(X*.5,Y*.5,.62,4,seed,.5))*3*np.exp(-rr*.7)+.002; i=np.arange(69)[:,None]*70+np.arange(69)[None]; o=npmesh('nap',np.stack([X*w,Y*d,Zz],-1).reshape(-1,3),np.stack([i,i+1,i+71,i+70],-1).reshape(-1,4),cl,None,(x,y,Z+.001)); o.rotation_euler=(0,0,ang); return o
        drape(.22,2.98,.13,.09,.4,3)
        fs=light('AREA',(-1.2,6.5,3.2),34,(.62,.60,.80),3.); aim(fs,(.2,2.9,.8)); volume((0,60,8),(300,240,30),.0022,(1,.82,.66),.6)
        if shot=='d3': c=cam(35,2.8); camrun(c,n,lambda t,u:(-1.98+.06*t,1.62+.045*t,1.17),lambda t,u:(.55,3.72,.93),lambda t,u:2.0-.07*t,(.003,.002),.5)
        else: c=cam(70,2.2); camrun(c,n,lambda t,u:(-1.42+.022*t,2.02+.018*t,.985),lambda t,u:(-.02,3.06,.865),lambda t,u:lerp(1.28,1.66,ease((t-1.2)/1.6)),(.0014,.0012),.5)
    if shot=='c5': # 29 April 1876, a clock, almost three
        omats(); common.S.view_settings.exposure=.4; world((.012,.016,.024),1.); pl=tex('wood_plank_wall',.8,1,(.42,.36,.30),1.3); cube('wall',(0,1.62,1.5),(6,.06,3),pl); sh=tex('dark_planks',.8,.8,(.50,.40,.32),1.2); cube('shelf',(0,1.42,.985),(2.2,.34,.035),sh,bev=.004); T=PH('mantel_clock_01'); put_(T,(.02,1.42,1.003),0.0,1.)
        S_=PH('tea_set_01'); print('NOTE parts',sorted({x[2] for x in S_[0]})); 
        gm,t,q,o_=newmat('dome'); cg=nd(t,'TexCoord').outputs['Object']; nz_=q.noise(cg,38.,8,.72); sm=q.ss(q.noise(nd(t,'Mapping',[cg,None,(0,0,.6),(1.,1.,.32)]).outputs[0],26.,6,.6),.50,.70); du=q.add(.010,q.add(q.mul(q.ss(nz_,.52,.72),.040),q.mul(sm,.035))); mx=nd(t,'MixShader',[q.m('MINIMUM',q.add(.045,q.mul(nd(t,'Fresnel',{'IOR':1.5}).outputs[0],.9)),1.),nd(t,'BsdfTransparent').outputs[0],nd(t,'BsdfAnisotropic',{'Color':(1,1,1,1),'Roughness':q.add(.03,q.mul(sm,.16))}).outputs[0]]); m2=nd(t,'MixShader',[du,mx.outputs[0],nd(t,'BsdfDiffuse',[(.55,.50,.42,1)]).outputs[0]]); t.links.new(m2.outputs[0],o_.inputs[0])
        dc=[o for o in bpy.data.objects if o.type=='MESH' and 'clock' in o.name.lower() or (o.type=='MESH' and 'clock' in o.data.name.lower())]; bpy.context.view_layer.update(); print('NOTE clock',[(o.name,o.data.name,[round(v,3) for v in o.dimensions],[round(v,3) for v in (o.matrix_world@(sum((Vector(c_) for c_ in o.bound_box),Vector())/8))]) for o in dc])
        R0,CX_,CY_,CZ_=[float(v) for v in os.environ.get('DOME','.0530,.020,1.3625,1.094').split(',')]; db=bmesh.new(); Rg=[[db.verts.new((CX_+R0*k_/14*math.cos(a_/64*6.28319),CY_-.0050*(1-(k_/14)**2),CZ_+R0*k_/14*math.sin(a_/64*6.28319))) for a_ in range(64)] for k_ in range(1,15)]; ct=db.verts.new((CX_,CY_-.0050,CZ_)); [db.faces.new((ct,Rg[0][(a_+1)%64],Rg[0][a_])) for a_ in range(64)]; [db.faces.new((A[a_],A[(a_+1)%64],B[(a_+1)%64],B[a_])) for A,B in zip(Rg,Rg[1:]) for a_ in range(64)]; dg=obj('dome',db,[gm]); dg.visible_shadow=False; [setattr(f_,'use_smooth',True) for f_ in dg.data.polygons]
        wm=emitmat('wnd',(.42,.52,.72),2.2); [setattr(cube('wnd',(-.62+(i_-.5)*.30,-1.3,1.62+(j_-1)*.32),(.26,.01,.28),wm),'visible_diffuse',False) for i_ in(0,1) for j_ in(0,1,2)]
        l=light('SPOT',(-2.2,-.9,2.0),240,(1.,.66,.36),.03); l.data.spot_size=math.radians(26); l.data.spot_blend=.25; aim(l,(.0,1.5,1.09)); volume((0,.6,1.2),(5,2.6,2.4),.05,(1,.9,.8),.6); dust(700,(1.8,1.2,.9),(-.3,.75,1.2),3,n)
        c=cam(75,2.4); camrun(c,n,lambda t,u:(.16-.012*t,.44+.012*t,1.105),lambda t,u:(.03,1.4,1.082),lambda t,u:.93-.012*t,(.0012,.0012),.5)
    if shot=='r2': # the river at dusk, from inside the tules: they are sharp. a tule boat and one far fire behind them are not
        r=random.Random(4); omats(); common.S.view_settings.exposure=.60; skydusk((.012,.021,.050),(.050,.056,.082),(.50,.235,.11),.62,6.,.42)
        wt=mat('riv',(.010,.014,.017),.03); terrain('rw',1300,900,lambda X,Y:.026*fbm(X,Y,7.,4,2,.5)+.012*fbm(X*.55,Y,1.1,3,5),wt,(0,649,0)); q=M(wt.node_tree); bp_=nd(wt.node_tree,'Bump',{'Strength':.62,'Distance':.05,'Height':q.noise(nd(wt.node_tree,'Mapping',[nd(wt.node_tree,'TexCoord').outputs['Object'],None,None,(.6,1.5,1.)]).outputs[0],1.5,6,.60)}); wt.node_tree.links.new(bp_.outputs[0],P(wt).inputs['Normal'])
        for f in(1,n): bpy.data.objects['rw'].location.x=.10*(f-1)/FPS; bpy.data.objects['rw'].keyframe_insert('location',frame=f)
        lin(bpy.data.objects['rw']); AR.far_shore(940,0,4,(.012,.014,.016),2.2,2600,3.0); LD.skyline(38.0290,-121.8080,226,.8,(.016,.017,.021),(.135,.088,.080),15000.)
        # tules: round stems taller than a person, leaning together, old ones broken over, a loose brown flower head near the tip
        tm=grime(mat('tulest',(.085,.082,.034),.55),.35,30); dm=mat('tuledry',(.20,.150,.075),.75); hd_=mat('tulehd',(.115,.062,.028),.9); KP=[]
        def tule(x,y,h,rad,sway,dry=False,z0=-.25):
            b=bmesh.new(); a=r.uniform(0,6.283); ln=(abs(r.gauss(0,.15))+.03)*h; br=r.uniform(.45,.80) if r.random()<(.30 if dry else .04) else 9.; N_=34; w1,w2_,a3=r.gauss(0,.022)*h,r.gauss(0,.010)*h,a+r.uniform(.8,2.3); pr=None; P_=[]
            for k in range(N_+1):
                u=k/N_; v=min(u,br); p_=Vector((math.cos(a)*ln*v**2.1,math.sin(a)*ln*v**2.1,h*v))
                if u>br: e_=(u-br)*h; p_+=Vector((math.cos(a+.4)*e_*.80,math.sin(a+.4)*e_*.80,-e_*.58-.10*e_*e_))
                sw_=w1*math.sin(math.pi*u)+w2_*math.sin(2.7*math.pi*u); P_.append(p_+Vector((math.cos(a3)*sw_+.003*math.sin(u*9+a),math.sin(a3)*sw_+.003*math.cos(u*7+a),0)))
            for k,p_ in enumerate(P_):
                u=k/N_; d=(P_[min(k+1,N_)]-P_[max(k-1,0)]).normalized(); e1=d.cross(Vector((0,1,0))).normalized(); e2=d.cross(e1); w_=rad*(1-.72*u**1.6)*(1.+.05*math.sin(k*2.1+a)); rg=[b.verts.new(p_+(e1*math.cos(t_*1.0472)+e2*math.sin(t_*1.0472))*w_) for t_ in range(6)]
                if pr: [b.faces.new((pr[t_],pr[(t_+1)%6],rg[(t_+1)%6],rg[t_])) for t_ in range(6)]
                pr=rg
            o=obj('tule',b,[dm if dry else tm],(x,y,z0)); [setattr(f_,'use_smooth',True) for f_ in o.data.polygons]
            if br>1 and r.random()<.62: # a loose drooping spray: thin curved branches, each ending in a few pointed brown spikelets
                hb=bmesh.new(); tp=P_[-2]; big=r.uniform(.65,1.25)
                def spike(c_,d_,L_,w_):
                    d_=d_.normalized(); e1=d_.cross(Vector((.3,1,.2))).normalized(); e2=d_.cross(e1); pr_=None
                    for k_ in range(8):
                        v_=k_/7; w2=w_*math.sin(math.pi*(.06+.94*v_)**.72)*(1.-.35*v_)*(1+.16*(k_%2))+.0001; rg_=[hb.verts.new(c_+d_*(L_*v_)+(e1*math.cos(t_*1.0472+k_*.5)+e2*math.sin(t_*1.0472+k_*.5))*w2) for t_ in range(6)]
                        if pr_: [hb.faces.new((pr_[t_],pr_[(t_+1)%6],rg_[(t_+1)%6],rg_[t_])) for t_ in range(6)]
                        pr_=rg_
                sidea=r.uniform(0,6.283)
                for i_ in range(r.randint(6,13)):
                    a2=sidea+r.gauss(0,1.25); l_=r.choice((r.uniform(.010,.024),r.uniform(.024,.075)))*big; up=r.uniform(.25,1.0); Q_=[tp+Vector((math.cos(a2)*l_*.85*u_,math.sin(a2)*l_*.85*u_,l_*(up*u_-(up+.55)*u_*u_))) for u_ in np.linspace(0,1,6)]; pr_=None
                    for k_,p_ in enumerate(Q_):
                        d_=(Q_[min(k_+1,5)]-Q_[max(k_-1,0)]).normalized(); e1=d_.cross(Vector((0,1,.1))).normalized(); e2=d_.cross(e1); rg_=[hb.verts.new(p_+(e1*math.cos(t_*2.0944)+e2*math.sin(t_*2.0944))*(.0008-.0004*k_/5)) for t_ in range(3)]
                        if pr_: [hb.faces.new((pr_[t_],pr_[(t_+1)%3],rg_[(t_+1)%3],rg_[t_])) for t_ in range(3)]
                        pr_=rg_
                    e_=(Q_[-1]-Q_[-2]).normalized()
                    for _ in range(r.choice((1,2,3,3,4,5))): spike(Q_[-1]-e_*.001,e_+Vector((r.gauss(0,.55),r.gauss(0,.55),r.gauss(-.1,.45))),r.uniform(.006,.0135),r.uniform(.0016,.0027))
                bv=(P_[-1]-P_[-3]).normalized(); q0=tp; w3=rad*.32; q1=tp+bv*r.uniform(.03,.07)+Vector((r.gauss(0,.006),r.gauss(0,.006),0)); hb.faces.new([hb.verts.new(c_) for c_ in(q0+Vector((-w3,0,0)),q0+Vector((w3,0,0)),q1)]) # the stiff bract that carries on past the flowers
                ho=obj('tulehead',hb,[hd_]); ho.parent=o
            if sway: KP.append((o,r.uniform(0,6.28),r.uniform(.7,1.25),r.uniform(.5,1.2)))
            return o
        CZ=.52; f65=36/65.
        for x,y,h in((-.74,2.35,1.62),(-.62,2.52,1.36),(-.55,2.46,1.08),(-.80,2.60,2.3),(-.47,2.58,.92),(-.86,2.45,1.9),(-.68,2.72,1.75),(-.38,2.50,.72),(-.78,2.42,1.25),(-.58,2.66,1.5),(.88,2.55,1.9),(.80,2.48,1.12),(.93,2.70,1.5),(.72,2.60,.80),(.98,2.62,2.3)): tule(x,y,h,r.uniform(.0042,.0070),True)
        for x,y,h in((-.66,2.56,1.4),(-.84,2.50,1.6),(.90,2.62,1.3),(-.52,2.45,1.0),(-.72,2.50,.9),(.84,2.55,.9)): tule(x,y,h,r.uniform(.0035,.0055),True,True)
        for _ in range(150): s_=r.choice((-1,-1,1)); y=r.uniform(3.2,7.5); tule(s_*(.30*y+abs(r.gauss(0,.22))*y*.55),y,r.uniform(.8,2.7),r.uniform(.004,.007),False,r.random()<.25)
        for _ in range(620): s_=r.choice((-1,1)); y=r.uniform(9.,26.); tule(s_*(.255*y+abs(r.gauss(0,.30))*y*.5),y,r.uniform(1.2,2.9),r.uniform(.006,.010),False,r.random()<.25)
        for o,ph,w_,am in KP:
            o.rotation_mode='XYZ'
            for f in range(1,n+3,3): t_=(f-1)/FPS; g_=.6+.4*math.sin(t_*.55+1.); o.rotation_euler=(math.radians(.42*am*math.sin(t_*w_*2.1+ph*.35)),math.radians(am*g_*(.55+.75*math.sin(t_*w_*1.7+ph*.4))),0); o.keyframe_insert('rotation_euler',frame=f)
        # the boat, tied up and riding a little
        BX,BY,BA=1.95,12.9,17; B=tuleboat2(BX,BY,.02,math.radians(BA)); B.rotation_mode='XYZ'
        for f in range(1,n+4,4): t_=(f-1)/FPS; B.location=(BX+.012*math.sin(t_*.7),BY,.02+.008*math.sin(t_*1.25)); B.rotation_euler=(math.radians(.8*math.sin(t_*1.1+.6)),math.radians(.35*math.sin(t_*.9)),math.radians(BA+.5*math.sin(t_*.5))); B.keyframe_insert('location',frame=f); B.keyframe_insert('rotation_euler',frame=f)
        # the far bank: low mud, more tules, three round houses, one tended fire
        FX,FY=-3.0,47.; C=(0.,0.,CZ); mud=tex('brown_mud_03',.3,1,(.34,.30,.26),1.4); X,Y=np.meshgrid(np.linspace(-60,60,240),np.linspace(FY-3.,FY+40,90)); Zb=-.5+.85*np.clip((Y-FY+2.6+1.0*fbm(X,Y,9.,3,8))/2.6,0,1)+.12*fbm(X,Y,4.,3,3,.5); i=np.arange(89)[:,None]*240+np.arange(239)[None]; npmesh('bank',np.stack([X,Y,Zb],-1).reshape(-1,3),np.stack([i,i+1,i+241,i+240],-1).reshape(-1,4),mud)
        t_=mat('tulecut',(.24,.185,.10),.85); AR.dome(FX-4.6,FY+4.5,1.9,t_,3); AR.dome(FX+4.4,FY+6.5,1.8,t_,5); AR.dome(FX-10.5,FY+7.5,1.8,t_,7); b=bmesh.new()
        for _ in range(9000):
            x=r.uniform(-60,60); y=FY+r.uniform(-1.,16.)
            if abs(x-FX)<7.5 and y<FY+9: continue
            h=r.uniform(1.2,2.8); a=r.uniform(0,3.1); w_=.012; lx=r.gauss(0,.12)*h; b.faces.new([b.verts.new(c_) for c_ in((x-w_*math.cos(a),y-w_*math.sin(a),.2),(x+w_*math.cos(a),y+w_*math.sin(a),.2),(x+lx,y,.2+h))])
        obj('farreeds',b,[mat('tule',(.060,.056,.028),.75)])
        flame('camp',(FX,FY,.42),1.45,22,n,C,st=2.1,hot=.60,sx=.85,slow=.76,smoke=.25); flame('camp',(FX+.16,FY+.05,.42),1.0,60,n,C,st=1.8,hot=.58,sx=.85,flip=True,slow=.6)
        l=light('POINT',(FX,FY-.1,1.0),900,(1.,.42,.13),.35); l.visible_glossy=False; AC.flick(l,n,2.,.26); embers(26,(.6,.6,3.2),(FX,FY,.8),(.004,.008),30,2,n,(.05,.0,.42))
        k_=light('AREA',(-3.2,7.2,1.5),9.,(1.,.46,.17),.8); aim(k_,(-.2,2.5,.8)); AC.flick(k_,n,2.,.26); k_.visible_glossy=False # the same fire, on the edge of the near stems
        volume((0,300,3.2),(900,640,8.),.0060,(.86,.92,1.),.5); volume((0,40,.7),(120,70,1.6),.016,(.9,.94,1.),.5)
        c=cam(50,2.4); camrun(c,n,lambda t,u:(-.03+.018*t,.0+.012*t,CZ+.002*t),lambda t,u:(-.06+.018*t,12,CZ+.34),lambda t,u:2.50-.012*t,(.0035,.0015),.5)
    if shot in('c6','c8'):
        if shot=='c8': # what was dropped in the road: one copper pot, and the row burning behind it
            C=(-.10,-.05,.34); AC.set_china(n,True,C,False); common.S.view_settings.exposure=-.55; r=random.Random(6)
            AC.grounded(put_(PH('brass_pot_01',.26,0),(.20,1.24,.06),0,1,rot3=(1.25,.35,.5))); put_(PH('chinese_stool',.40,0),(-.95,3.0,.16),0,1,rot3=(1.52,.12,2.5)); put_(PH('wicker_basket_01',.5,0),(1.15,3.4,.20),0,1,rot3=(1.35,.1,.8))
            for i in range(7): x,y=r.uniform(-.7,.7),r.uniform(1.0,2.4); a=r.uniform(0,3.1); l_=r.uniform(.10,.34); stick((x-math.cos(a)*l_/2,y-math.sin(a)*l_/2,.028),(x+math.cos(a)*l_/2,y+math.sin(a)*l_/2,.034),r.uniform(.008,.020),MO['char'],7)
            # trodden earth under the lens, stone and straw in it, damp only in the low places
            gx,gy=np.meshgrid(np.linspace(-1.9,1.9,90),np.linspace(.15,4.4,100)); gz_=np.vectorize(lambda a_,b_:MO['gz'](a_,b_,.05))(gx,gy); st_=.006; X,Y=np.meshgrid(np.arange(-1.9,1.9,st_),np.arange(.15,4.4,st_)); fx=(X+1.9)/3.8*89; fy=(Y-.15)/4.25*99; ix,iy=np.clip(fx.astype(int),0,88),np.clip(fy.astype(int),0,98); ax_,ay_=fx-ix,fy-iy; base_=(gz_[iy,ix]*(1-ax_)+gz_[iy,ix+1]*ax_)*(1-ay_)+(gz_[iy+1,ix]*(1-ax_)+gz_[iy+1,ix+1]*ax_)*ay_
            Zg=base_+.008+.010*fbm(X,Y,.34,4,5,.5)+.0045*np.abs(fbm(X,Y,.085,4,6,.55))+.0016*fbm(X,Y,.022,3,7,.6); gm=tex('dirt_floor',1.1,1,(.40,.43,.42),1.5); t=gm.node_tree; q=M(t); p_=P(gm); ps_=nd(t,'NewGeometry').outputs['Position']; wt=q.ss(q.noise(ps_,1.9,5,.6),.57,.70); rl=p_.inputs['Roughness'].links[0].from_socket; t.links.new(q.m('MAXIMUM',q.mul(q.add(rl,.12),q.sub(1.,q.mul(wt,.50))),.30),p_.inputs['Roughness']); bc=p_.inputs['Base Color'].links[0].from_socket; t.links.new(q.mix(q.mul(wt,.5),bc,(.03,.022,.016)),p_.inputs['Base Color'])
            w_=X.shape[1]; i_=np.arange(X.shape[0]-1)[:,None]*w_+np.arange(w_-1)[None]; npmesh('earth',np.stack([X,Y,Zg],-1).reshape(-1,3),np.stack([i_,i_+1,i_+w_+1,i_+w_],-1).reshape(-1,4),gm,None,(0,0,0),True); at_g=lambda a_,b_:float(Zg[min(Zg.shape[0]-1,max(0,int((b_-.15)/st_))),min(w_-1,max(0,int((a_+1.9)/st_)))]); rk_=tex('rock_face',3.,1,(.75,.72,.66),1.2)
            chunks('peb',[(a_,b_,at_g(a_,b_)+s_*.2,(s_,s_*r.uniform(.6,1),s_*r.uniform(.4,.8))) for a_,b_,s_ in[(r.uniform(-1.5,1.5),r.uniform(.45,3.8),.0018+r.random()**5*.020) for _ in range(2600)]],rk_,4,10,True,.85); sw=mat('straw2',(.34,.25,.12),.8)
            [stick((a_,b_,at_g(a_,b_)+.003),(a_+math.cos(c_)*l_,b_+math.sin(c_)*l_,at_g(a_+math.cos(c_)*l_,b_+math.sin(c_)*l_)+.004),.0011,sw,5) for a_,b_,c_,l_ in[(r.uniform(-1.2,1.2),r.uniform(.7,3.2),r.uniform(0,6.28),r.uniform(.04,.16)) for _ in range(90)]]
            ash=mat('ash',(.16,.15,.14),1.); scatter('ash',[(a_,b_,at_g(a_,b_)+.002,(lambda s_:(s_,s_*r.uniform(.5,1),s_*.25))(.0015+.0085*r.random()**3)) for a_,b_ in[(r.uniform(-1.3,1.3),r.uniform(.6,3.4)) for _ in range(900)]],ash,sub=1)
            k=light('AREA',(-1.4,3.4,2.4),95,(1.,.50,.21),1.2); aim(k,(0,1.4,0)); AC.flick(k,n,8.,.35); k2=light('AREA',(1.6,.2,1.2),2.2,(1.,.5,.2),.8); aim(k2,(0,1.4,.1)); embers(210,(3.2,5,2.2),(0,2.8,.1),(.0008,.0030),45,2,n,(.42,-.12,.40)); volume((0,22,6),(60,70,14),.0055,(1,.88,.78),.45)
            c=cam(48,2.2); camrun(c,n,lambda t,u:(C[0]+.03*t,C[1]+.03*t,C[2]-.02*t),lambda t,u:(.04,1.45,.15),lambda t,u:1.36,(.004,.004),1.1); return n
        common.S.view_settings.exposure=.55; AC.set_china(n,False,(0,-1.2,1.),False); skydusk((.012,.018,.040),(.038,.040,.062),(.20,.105,.075),.55); C_=lambda n_,sz,ax: PH(n_,sz,ax); G_=AC.grounded
        # the one light: an open door on the left, a lamp still lit inside, its glow across the wet mud
        DY=float(os.environ.get('DY','4.80')); fl=C_('chinese_stool',.42,0); put_(fl,(-5.75,DY+.12,.13),.3); L=Lamp((-5.75,DY+.12,.13+fl[1].z),2.6,.4,n=n,seed=7,throw=20.); L.run(); dl=light('AREA',(-6.9,DY+.1,1.7),260,(1.,.54,.22),.8); aim(dl,(1.2,DY-2.6,.2)); AC.flick(dl,n,3.,.10)
        dr=bmesh.new(); [box(dr,(.0,q*.215-.32,1.03),(.035,.205,1.98),0,.004) for q in range(4)]; [box(dr,(.03,-.0,z_),(.03,.80,.10),0) for z_ in(.4,1.65)]; do=obj('door',dr,[MO['b1']]); do.location=(-4.85+.43*math.cos(.30),DY+.50+.43*math.sin(.30),.12); do.rotation_euler=(0,0,.30-math.pi/2)
        CX,CY=2.3,1.9; TX,TY=-4.9,DY-.05; dl_=math.hypot(TX-CX,TY-CY); ux,uy=(TX-CX)/dl_,(TY-CY)/dl_; X=lambda d,off:(CX+ux*d+uy*off,CY+uy*d-ux*off) # d metres from the lens toward the door, off metres to the right
        def at_(T,d,off,z,ro,fn=G_): x,y=X(d,off); return fn(put_(T,(x,y,z),0,1,rot3=ro))
        def sunk(q0,k): q0[0].location.z-=k; return q0 # it has settled into the mud
        sunk(at_(C_('brass_pot_01',.27,0),2.95,.66,.10,(.62,.16,.9)),.035); at_(C_('wooden_bowl_01',.16,0),2.72,.24,.05,(.16,.10,1.)); sunk(at_(C_('wicker_basket_01',.44,0),4.1,1.35,.20,(1.5708,.0,.5)),.05); at_(C_('chinese_stool',.40,0),4.6,-.75,.2,(1.5708,0,.75))
        for k_,(d,off,cl,yw) in enumerate(((3.12,-.02,(.36,.33,.27),.9),(3.95,.52,(.06,.085,.15),2.2))): # clothes dropped in the road: a real cloth simulation, soaked where it touches the mud
            z_=np.load('cache/drop_%d.npz'%k_); m_=cloth(cl,k_); t_=m_.node_tree; q_=M(t_); ou_=next(x for x in t_.nodes if x.type=='OUTPUT_MATERIAL'); tl_=nd(t_,'BsdfTranslucent',{'Color':(cl[0]*1.1,cl[1]*.95,cl[2]*.75,1)}); mx_=nd(t_,'MixShader',[.38,P(m_).outputs[0],tl_.outputs[0]]); t_.links.new(mx_.outputs[0],ou_.inputs[0]); hz=nd(t_,'SeparateXYZ',[nd(t_,'TexCoord').outputs['Object']]).outputs[2]; wet=q_.ss(q_.add(hz,q_.mul(q_.noise(nd(t_,'TexCoord').outputs['Object'],14.,5,.6),.05)),.075,.030); bc_=P(m_).inputs['Base Color'].links[0].from_socket; t_.links.new(q_.mix(wet,bc_,(.030,.022,.016)),P(m_).inputs['Base Color']); t_.links.new(q_.mix(wet,.93,.38) if 0 else q_.sub(.93,q_.mul(wet,.50)),P(m_).inputs['Roughness'])
            v_=z_['v'].copy(); v_[:,:2]-=v_[:,:2].mean(0); v_[:,2]=np.where(v_[:,2]>.10,.10+(v_[:,2]-.10)*.28,v_[:,2]); o=npmesh('drop',v_,z_['f'],m_); so_=o.modifiers.new('t','SOLIDIFY'); so_.thickness=.0016; sb_=o.modifiers.new('s','SUBSURF'); sb_.levels=sb_.render_levels=1; o.rotation_euler=(0,0,yw); X_,Y_=X(d,off); o.location=(X_,Y_,max(MO['gz'](X_+.14*math.cos(a_),Y_+.14*math.sin(a_),.05) for a_ in(0,1.57,3.14,4.71))-.012)
        xl,yl=X(1.7,1.0); lf_=light('AREA',(xl,yl,1.15),float(os.environ.get('FI','2.6')),(.62,.72,1.),.9); aim(lf_,(*X(3.1,.1),.1)) # what is left of the daylight
        volume((0,24,4),(60,64,9),.022,(.92,.95,1.),.55); c=cam(40,1.4); camrun(c,n,lambda t,u:(CX+ux*.060*t,CY+uy*.060*t,.46),lambda t,u:(TX,TY+.35,.50),lambda t,u:2.98-.060*t,(.004,.002),.5)
    if shot=='c7': # across the slough: the whole row burning, and its reflection
        if os.environ.get('UB'): common.S.cycles.volume_biased=False
        else: vol_settings(float(os.environ.get('VS','4')),int(os.environ.get('VM','20')))
        common.S.view_settings.exposure=-1.25; omats(); r=random.Random(12); skydusk((.004,.007,.016),(.012,.012,.020),(.050,.026,.018),.6); C=(0.,0.,2.1); X0=0
        # built along Y, then the whole set is seen from +X
        y=-24.; k=0; RX=-46. # width, height, wood, burnt share, fire inside, fire out of the windows, flame length, roof fire (0 = whole roof still on)
        W_=[(5.2,3.1,'b1',.30,.10,.0,1.,0.),(5.8,5.5,'b3',.85,3.8,.62,2.4,7.4),(4.4,3.0,'b2',.62,2.2,.45,1.5,3.2),(4.8,3.3,'b1',.12,.05,.0,1.,0.),(6.6,5.8,'b3',.70,4.4,.70,2.9,9.2),(5.4,3.1,'b2',.40,.55,.12,.9,0.),(4.6,5.2,'b1',.55,1.7,.30,1.6,4.0),(6.4,3.1,'b3',.20,.12,.0,1.,0.)]
        for w,h,wd,b,ins,p_,lk,rf in W_:
            col=(1.,.24+.05*(k%3),.035+.012*(k%2)); ops,_=house(RX,y+w/2,w,8.,h,1,40+k,wd,b,True,True,False,(col,ins,n)); m0=set(bpy.data.objects); AC.blaze(ops,1,n,r,C,p=p_,lick=lk,roof=((RX-6.5,RX-2.),(y+.3,y+w-.3),h-.75,4,rf*1.12) if rf else None,e=52*(.4+.3*ins) if p_ else 0.); y+=w+r.uniform(.5,1.3); k+=1
        # one tall column of fire where the roof has gone, and black smoke rolling off everything
        flame('fire',(RX-7,3.4,4.6),15.5,20,n,C,st=2.7,smoke=.6); flame('fire',(RX-2.5,2.1,1.6),10.5,60,n,C,st=2.2,smoke=.5,flip=True); flame('fire',(RX-2.5,-16.2,1.4),9.,75,n,C,st=2.1,smoke=.5); flame('camp',(RX-3.,11.6,1.6),6.5,90,n,C,st=2.0,smoke=.5); flame('camp',(RX-6,-15.6,4.4),10.5,55,n,C,st=2.6,smoke=.6,flip=True)
        for yy,xx,h_,f0,op,fl_ in((-16.,-9.,21,30,.85,False),(-11.,-12.,27,70,.7,True),(3.5,-10.,25,45,.9,True),(9.5,-13.,30,90,.7,False),(16.,-9.,18,60,.7,False)): flame('boom',(RX+xx,yy,5.),h_,f0,n,C,st=0.,smoke=op,sx=1.15,flip=fl_,slow=.35) # smoke rolling off, red underneath and black above, as flat sheets: a volume here cost two minutes a frame
        # the ridge of the big house lets go: burnt beams tip, drop, and throw sparks
        for j,(yy,t0,ln_,ro) in enumerate(((1.6,2.3,4.4,.5),(3.2,2.55,3.8,-.9),(5.0,2.7,3.0,.8),(2.4,3.0,2.2,-.4))):
            o=stick((0,-ln_/2,0),(0,ln_/2,0),.13,MO['char'],7)
            o.location=(RX-1.2-.5*j,yy,6.6+.3*j); 
            for f in range(1,n+1): t=max(0.,(f-1)/FPS-t0); tip=min(1.,t/.55); z=6.6+.3*j-.5*tip*tip-4.9*max(0,t-.45)**2; o.location=(RX-1.2-.5*j+.35*t,yy,max(.4,z)); o.rotation_mode='XYZ'; o.rotation_euler=(ro*tip*(1+.6*max(0,min(1.2,t-.45))),0,.1*j); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
            lin(o)
        l=light('POINT',(RX+5,1.,5),1100,(1.,.40,.11),3.); AC.flick(l,n,5.)
        for yy,ee,sd in((-13.,2600,3.),(6.5,4200,8.),(14.5,2400,13.),(-21.,2000,17.),(-6.5,2300,5.),(-1.,2300,11.)): q_=light('AREA',(RX+6.5,yy,6.5),ee,(1.,.40,.12),2.5); aim(q_,(RX,yy-1.5,2.)); AC.flick(q_,n,sd,.30)
        for yy,ee,sd in((-15.,900,4.),(3.4,1500,9.)): q_=light('POINT',(RX-7.,yy,13.),ee,(1.,.36,.09),3.); AC.flick(q_,n,sd,.25)
        mud=tex('brown_mud_03',.3,1,(.5,.42,.36),1.4); cube('bank',(RX-10,0,-.35),(36,170,.7),mud); [log((RX+7.9+r.gauss(0,.2),yy,-1.4),(RX+7.9+r.gauss(0,.2),yy+r.gauss(0,.1),r.uniform(.3,.9)),.13,MO['beam'],int(yy*3)) for yy in np.arange(-30,30,2.3)]
        wt=mat('riv',(.006,.007,.008),.035); terrain('rw',900,900,lambda X,Y:.022*fbm(X,Y,9.,4,2,.5)+.006*fbm(X,Y,1.7,3,5),wt,(RX+8+450,0,-.45)); q=M(wt.node_tree); bp_=nd(wt.node_tree,'Bump',{'Strength':.22,'Distance':.04,'Height':q.noise(nd(wt.node_tree,'TexCoord').outputs['Object'],1.1,4,.55)}); wt.node_tree.links.new(bp_.outputs[0],P(wt).inputs['Normal'])
        for f in(1,n): bpy.data.objects['rw'].location.y=.16*(f-1)/FPS; bpy.data.objects['rw'].keyframe_insert('location',frame=f)
        lin(bpy.data.objects['rw']); embers(620,(12,50,18),(RX-3,0,4.),(.008,.020),40,2,n,(.9,1.6,2.4)); volume((RX,0,9),(60,140,22),.0050,(1,.86,.74),.5); [setattr(o,'visible_glossy',False) for o in bpy.data.objects if o.type=='LIGHT']
        # low over the water behind two old piles and the reeds: they are sharp, the burning row behind them is not
        CX,CY,CZ=1.5,-6.,.34; WZ=-.45; pw=tex('weathered_planks',1.6,1,(.20,.17,.14),1.5); rw=mat('reedblk',(.030,.026,.014),.7)
        def pile(x,y,top,rad,lean,sd):
            na,nz_=56,150; a_=np.linspace(0,2*np.pi,na+1)[:-1]; z_=np.linspace(-1.6,top,nz_); A_,Z_=np.meshgrid(a_,z_); rr=random.Random(sd); ch=np.zeros_like(A_)
            for _ in range(16): ph,wd_,dp=rr.uniform(0,6.28),rr.uniform(.03,.09),rr.uniform(.006,.028); dd=np.abs((A_-ph-.10*np.sin(Z_*2.3+ph)+np.pi)%(2*np.pi)-np.pi); ch-=dp*np.exp(-(dd/wd_)**2)*np.clip((Z_-rr.uniform(-1.2,top-.2))/.5,0,1)
            R_=rad*(1+.05*np.sin(A_*2+sd)+.03*np.sin(A_*3-sd))+ch+.006*fbm(A_*.6,Z_,.25,4,sd,.5)-.020*np.exp(-((Z_-WZ-.12)/.16)**2); e_=np.clip((Z_-top+.16)/.16,0,1); R_=R_*(1-.16*np.clip((Z_-top+.05)/.05,0,1)**2); lip=.045*np.sin(A_+sd)+.022*np.sin(2*A_+sd*2.1)+.012*fbm(np.cos(A_),np.sin(A_)+sd,.6,3,sd,.5); lip=lip-sum(d_*np.exp(-(((A_-a0+np.pi)%(2*np.pi)-np.pi)/.055)**2) for a0,d_ in((1.1+sd,.075),(2.9+sd,.05),(4.6+sd,.09))); Z2=Z_+lip*e_**1.5
            V_=np.stack([np.cos(A_)*R_+lean[0]*(Z_-WZ),np.sin(A_)*R_+lean[1]*(Z_-WZ),Z2],-1).reshape(-1,3); i_=np.arange(nz_-1)[:,None]*na+np.arange(na)[None]; j_=np.arange(nz_-1)[:,None]*na+(np.arange(na)[None]+1)%na; F_=np.stack([i_,j_,j_+na,i_+na],-1).reshape(-1,4); V_=np.vstack([V_,[[lean[0]*(top-WZ),lean[1]*(top-WZ),top-.03]]]); base=(nz_-1)*na
            o_=npmesh('pile',V_,F_,pw,None,(x,y,0),True); cap=bmesh.new(); ring=[cap.verts.new(V_[base+k_]) for k_ in range(na)]; ct=cap.verts.new(V_[-1]); [cap.faces.new((ring[k_],ring[(k_+1)%na],ct)) for k_ in range(na)]; obj('cap',cap,[pw],(x,y,0)); return o_
        P1=(CX-6.6,CY+1.62,.62); P2=(CX-7.5,CY+2.42,.36); pile(*P1,.135,(.03,.045),3); pile(*P2,.115,(-.02,-.09),8)
        def rope(p,q_,sag,rad=.013,turns=60): # three strands laid together, hanging slack
            for st_ in range(3):
                cu=bpy.data.curves.new('rope','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad*.56; sp=cu.splines.new('POLY'); N_=520; sp.points.add(N_-1)
                for k_ in range(N_): u_=k_/(N_-1); a_=u_*turns*6.283+st_*2.094; sp.points[k_].co=(p[0]+(q_[0]-p[0])*u_+math.cos(a_)*rad*.55,p[1]+(q_[1]-p[1])*u_+.015*math.sin(u_*7),p[2]+(q_[2]-p[2])*u_-sag*4*u_*(1-u_)+math.sin(a_)*rad*.55,1)
                cu.materials.append(pw); link(bpy.data.objects.new('rope',cu))
        rope((P1[0]+.10,P1[1]+.150,.33),(P1[0]+.13,P1[1]+.215,-.62),-.012,.013,58); rope((P2[0]+.11,P2[1]-.03,.09),(P2[0]+.15,P2[1]+.05,-.60),.010,.012,44)
        for j,(px,py,pz,pr) in enumerate(((P1[0]+.03,P1[1]+.045*.8,.34,.150),(P2[0]-.015,P2[1]-.07,.10,.128))):
            for w_ in range(3):
                cu=bpy.data.curves.new('wrap','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.013; sp=cu.splines.new('POLY'); sp.points.add(47); [setattr(sp.points[k_],'co',(px+math.cos(k_/48*6.283)*pr,py+math.sin(k_/48*6.283)*pr,pz-.026*w_+.012*math.sin(k_/48*6.283+w_),1)) for k_ in range(48)]; sp.use_cyclic_u=True; cu.materials.append(pw); link(bpy.data.objects.new('wrap',cu))
        b=bmesh.new(); rr=random.Random(21)
        def blade(x,y,h,z0,w):
            a=rr.uniform(0,6.28); lx,ly=rr.gauss(0,.13)*h,rr.gauss(.05,.13)*h; bend=rr.random()<.22; pr=None
            for k in range(9):
                u=k/8; dz=h*u if not bend or u<.6 else h*(.6-(u-.6)*.55); q2=(x+lx*u**2+(.5*h*(u-.6) if bend and u>.6 else 0)*math.cos(a),y+ly*u**2+(.5*h*(u-.6) if bend and u>.6 else 0)*math.sin(a),z0+dz); ww=w*(1-u**3)*.5+.0006; c2=(b.verts.new((q2[0]-ww*math.cos(a+1.2),q2[1]-ww*math.sin(a+1.2),q2[2])),b.verts.new((q2[0]+ww*math.cos(a+1.2),q2[1]+ww*math.sin(a+1.2),q2[2]))); (b.faces.new((pr[0],pr[1],c2[1],c2[0])) if pr else None); pr=c2
        for _ in range(520): d=rr.uniform(5.2,9.5); blade(CX-d,CY+.093*d-.277*d*(1.12-abs(rr.gauss(0,.16))),rr.uniform(.6,1.0+.75*rr.random()),WZ-.2,rr.uniform(.006,.014))
        for _ in range(150): d=rr.uniform(6.0,9.5); blade(CX-d,CY+.093*d+.277*d*(1.08-abs(rr.gauss(0,.10))),rr.uniform(.5,1.15),WZ-.2,rr.uniform(.006,.012))
        obj('reeds',b,[rw])
        for yy,e_ in((-10.,1500),(3.,2200),(10.,900)): q_=light('AREA',(RX+9,yy,5.),e_,(1.,.42,.13),4.); aim(q_,(CX-6.6,CY+1.,.2)); AC.flick(q_,n,yy+20.,.30); q_.visible_glossy=False
        rc=bpy.data.collections.new('nearonly'); [rc.objects.link(o_) for o_ in bpy.data.objects if o_.name.split('.')[0] in('pile','cap','rope','wrap','reeds')] # the fire's edge on wood, rope and reeds, without lighting the fog
        for y_,x_,z_,e_ in((CY-1.6,CX-11.,1.6,150),(CY+5.2,CX-10.5,1.4,110)): q_=light('AREA',(x_,y_,z_),e_,(1.,.40,.11),1.2); aim(q_,(CX-7.,CY+1.9,.1)); AC.flick(q_,n,y_+31.,.35); q_.light_linking.receiver_collection=rc
        c=cam(65,1.4); camrun(c,n,lambda t,u:(CX-.05*t,CY+.035*t,CZ+.004*t),lambda t,u:(RX,-1.6+.10*t,CZ+1.35),lambda t,u:6.55-.05*t,(.006,.002),.5)
    return n
