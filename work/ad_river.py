# 4 July 1851: the picnic that named the town. And the river before any town.
from ad_old import *
from ad_china import flick
import common
def far_shore(y,z,seed,col,h=26,x=1500,base=8):
    hy=fbm(np.linspace(-.6*x,.6*x,400)[None],np.zeros((1,400)),230.,5,seed,.5)[0]; b=bmesh.new(); xs=np.linspace(-x,x,400); v0=[b.verts.new((q,y,z-6)) for q in xs]; v1=[b.verts.new((q,y,z+base+h*k)) for q,k in zip(xs,hy)]; [b.faces.new((v0[i],v0[i+1],v1[i+1],v1[i])) for i in range(399)]; return obj('hz',b,[mat('hz',col,1.)])
def bluff(seed=4):
    "dry high ground above the river: flat near, dropping to the water beyond y=46"
    def fn(X,Y): return .10*fbm(X,Y,7.,4,seed,.5)+.03*fbm(X,Y,1.2,3,seed+1)-9.*np.clip((Y-34+3*fbm(X,Y,30.,3,seed+2)-.0008*X**2)/26,0,1)**1.4
    return fn
def ground1851():
    common.S.view_settings.exposure=-.5; hdri('kloofendal_43d_clear_puresky',.75,.6); sunlamp(Vector((-.60,.42,.60)).normalized(),4.5,(1.,.93,.80),.012); omats(); fn=bluff(); terrain('bluff',300,420,fn,drygrass(1.0)); wt=mat('riv',(.030,.055,.070),.08); terrain('rw',1300,700,lambda X,Y:.06*fbm(X,Y,11.,4,2,.5)+.02*fbm(X,Y,2.4,3,5),wt,(0,690,-8.)); far_shore(900,-8,4,(.045,.055,.03),2.,1500,2); far_shore(1450,-8,9,(.085,.11,.13),46,2200,24)
    z=lambda x,y:float(fn(np.array([[float(x)]]),np.array([[float(y)]]))[0,0]); blades(230000,fn,-34,34,1.0,34,(.10,.52),5,1.1,holes=[(-1.6,2.1,7.,9.6)]); return z
def oak(x,y,z,s,yaw):
    tr=template('island_tree_01',9.5,2,ph=True,keep=lambda o:o.matrix_world.translation.x>-4); darken_all([q for t in tr[0] for q in t[3]],(.50,.55,.34)); return put_(tr,(x,y,z-.2),yaw,(1.35*s,1.35*s,s))
# waistcoats, wool coats and plain shirts; nothing in the cast wears denim or a modern print. (avatar, hat, tint, how much colour is kept)
FOLK=[('Business_Male_04','slouch',(.62,.54,.44),.5),('Male_Adult_03','bowler',(.60,.52,.44),.7),('Gardener_Male_01','slouch',(.62,.58,.52),.8),('Business_Male_06','slouch',(.50,.45,.38),.6),('Business_Male_01','bowler',(1.3,1.1,.95),.3),('Business_Male_03','slouch',(1.5,1.25,1.0),.3)]
def grp(cx,cy,who,seed=0,r_=.62):
    "people in conversation: they stand round a point and face it, never evenly. who=[(kind, bearing, clip)]"
    r=random.Random(seed*7+1); o=[]
    for k,a,cl in who: a=math.radians(a+r.uniform(-9,9)); d=r_*r.uniform(.85,1.2); o.append((k,cx+d*math.sin(a),cy+d*math.cos(a),math.degrees(math.atan2(-math.sin(a),math.cos(a)))+r.uniform(-14,14),0,cl))
    return o
def folk(n,z,L,seed=2,hands=()):
    "adults in 1850s dress; kind m or f"
    r=random.Random(seed); PAL=[((.060,.075,.13),(.14,.11,.08),None),((.13,.045,.035),(.06,.055,.05),(.34,.31,.26)),((.10,.085,.06),(.04,.045,.055),None),((.035,.035,.04),(.12,.05,.04),(.10,.09,.08)),((.16,.13,.09),(.05,.06,.09),(.36,.33,.27))]; O=[]
    for i,q in enumerate(L):
        k,x,y,yaw,up_=q[:5]; cl=q[5] if len(q)>5 else None; sc=r.uniform(.94,1.05)
        fn=None
        if up_: p0=r.random(); a_=158+r.uniform(-14,8); t0=up_; fn=(lambda a_,t0,s:(lambda t,X,I,h:(turn(X,I,ARM(s),rot((1,0,0),-math.radians(a_*ease((t-t0)/.55)+2.5*math.sin(t*2.1+a_)))),h)))(a_,t0,r.choice('LR'))
        if k=='m': av,h,c,sat=FOLK[(i*5+seed)%6]; a,ms=person(av,cl or r.choice(('m_idle_waiting_01','m_idle_neutral_05','m_idle_neutral_07')),(x,y,z(x,y)),math.radians(yaw),n,r.uniform(0,6),tint=c,fn=fn,sc=sc,sat=sat); hat(a,av,h,(.25,.22,.2) if i%3 else (.42,.36,.28),tilt=r.uniform(-6,7))
        else: sk,sh,bo=PAL[i%5]; a,ms=lady(n,(x,y,z(x,y)),yaw,r.uniform(0,6),i+1,r.choice(('Female_Adult_09','Female_Adult_09','Female_Adult_14')),sk,sh,bo,cl or r.choice(('f_idle_waiting_01','f_idle_neutral_05','f_idle_neutral_07')),fn)
        O.append((a,ms))
    return O
def table(z,x,y,yaw=.1):
    "trestle table with a cloth, a jug, bread and tin plates"
    e=link(bpy.data.objects.new('tb',None)); zz=z(x,y); W=cloth((.46,.43,.36),7); b=bmesh.new(); nx,ny=90,40; V=[[None]*ny for _ in range(nx)]
    for i in range(nx):
        for j in range(ny):
            u=(i/(nx-1)-.5)*3.1; v=(j/(ny-1)-.5)*1.7; ox=max(0,abs(u)-1.2); oy=max(0,abs(v)-.42); d=max(ox,oy); V[i][j]=b.verts.new((math.copysign(min(abs(u),1.2)+ox*.12,u),math.copysign(min(abs(v),.42)+oy*(.12+.10*math.sin(u*13)),v),.76-d*.95+.004*noise.noise(Vector((u*4,v*4,0)))))
    [b.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1])) for i in range(nx-1) for j in range(ny-1)]; o=obj('cl',b,[W]); [setattr(q,'use_smooth',True) for q in o.data.polygons]; L=[o]
    wd=tex('rough_wood',.8,1,(.5,.42,.34),1.4); L+=[stick((sx*1.0,sy*.36,0),(sx*1.0,-sy*.2,.74),.03,wd) for sx in(-1,1) for sy in(-1,1)]
    tn=mat('tinp',(.42,.41,.39),.35,.9); cr=mat('jug',(.20,.13,.07),.35); br=mat('bread',(.30,.16,.06),.85); r=random.Random(4)
    L+=[scatter('pl',[(r.uniform(-1.05,1.05),r.choice((-.28,.28))+r.gauss(0,.03),.765,(.11,.11,.007)) for _ in range(9)],tn,sub=3)]; L+=[blob('br',br,(.15,.09,.07),k,.10) for k in(1,2)]; L[-1].location=(.35,.03,.82); L[-2].location=(-.12,-.05,.81); j=lathe('jug',[(1.02,.045,.045,0,0),(.98,.040,.040,0,0),(.94,.055,.055,0,0),(.86,.085,.085,0,0),(.78,.070,.070,0,0)],cr); j.location=(-.55,.05,0); L+=[j]
    for q in L: q.parent=e
    e.location=(x,y,zz); e.rotation_euler=(0,0,yaw)
def dome(x,y,r_,m,seed,h=1.):
    "round house of bent willow thatched with tule, door low and dark"
    rr=random.Random(seed); b=bmesh.new()
    for ring in range(9):
        t0=ring/9*math.pi/2; k=int(620*math.cos(t0)+60)
        for i in range(k):
            a=i/k*6.283+rr.gauss(0,.02); L_=.34*r_*rr.uniform(.8,1.25); t1=t0-.02; R0=r_*(1+.02*ring*0+rr.gauss(0,.012))
            if ring<4 and abs((a+math.pi/2+math.pi)%6.283-math.pi)<.30: continue
            p=lambda t,o:Vector((math.cos(a)*math.cos(t)*(R0+o),math.sin(a)*math.cos(t)*(R0+o),math.sin(t)*(R0+o)*h)); lo=p(max(-.02,t0-.10),.05); hi=p(min(math.pi/2,t0+L_/r_),-.03); w=Vector((-math.sin(a),math.cos(a),0))*.0055*r_; g=[b.verts.new(q) for q in(lo-w,lo+w,hi+w*.6,hi-w*.6)]; b.faces.new(g)
    for t in(.35,.75,1.15): R1=r_*math.cos(t)*1.035; n=60; [box(b,(math.cos(q/n*6.283)*R1,math.sin(q/n*6.283)*R1,math.sin(t)*r_*1.03*h),(.03,.03,.03),1) for q in range(n) if not(t<.8 and abs((q/n*6.283+math.pi/2+math.pi)%6.283-math.pi)<.34)]
    o=obj('dome',b,[m,mat('withy',(.06,.04,.025),.9)],(x,y,0)); bmi=bmesh.new(); bmesh.ops.create_icosphere(bmi,subdivisions=4,radius=1); [setattr(v,'co',Vector((v.co.x*r_*.93,v.co.y*r_*.93,max(-.05,v.co.z)*r_*.93*h))) for v in bmi.verts]; obj('in',bmi,[mat('dkin',(.012,.009,.006),1.)],(x,y,0)); return o
def tuleboat(x,y,z,yaw,m,L=3.4):
    "bundled-tule canoe: three long rolls tied together, ends drawn up"
    e=link(bpy.data.objects.new('tb',None)); r=random.Random(3); wb=mat('tie',(.08,.05,.03),.9)
    for off,zz,R_ in((-.24,.10,.17),(.24,.10,.17),(0,.0,.21)):
        b=bmesh.new(); nu=132; ns=90; g=[]
        for i in range(ns): u=i/(ns-1)*2-1; s=(1-abs(u)**3.2)**.5; g.append([b.verts.new((u*L/2,off*(1-abs(u)**2.5)+math.cos(k/nu*6.283)*R_*s*(1+.045*abs(math.sin(k*3.1416/6))+.012*math.sin(k*.9+u*7)),zz+.42*abs(u)**3.4+math.sin(k/nu*6.283)*R_*s*(1+.045*abs(math.sin(k*3.1416/6))+.012*math.sin(k*.9+u*7)))) for k in range(nu)])
        [b.faces.new((g[i][k],g[i+1][k],g[i+1][(k+1)%nu],g[i][(k+1)%nu])) for i in range(ns-1) for k in range(nu)]; o=obj('roll',b,[m]); o.parent=e; [setattr(q,'use_smooth',True) for q in o.data.polygons]
    e.location=(x,y,z); e.rotation_euler=(0,0,yaw); return e
def robe(a,g,col=(.13,.10,.075),seed=2):
    "a rabbit-skin robe wrapped round someone sitting on their heels, long loose hair. Built round the settled pose; only the outline reads"
    bpy.context.view_layer.update(); w=lambda b:a.matrix_world@a.pose.bones[b].head; N,Hd,Pv,S2=w('Bip01 Neck'),w('Bip01 Head'),w('Bip01 Pelvis'),w('Bip01 Spine2'); L=lambda u:N.lerp(Pv,u); m=cloth(col,seed); t=m.node_tree; q=M(t); b_=nd(t,'Bump',{'Strength':.9,'Distance':.03,'Height':q.noise(nd(t,'TexCoord').outputs['Object'],26.,5,.7)}); t.links.new(b_.outputs[0],P(m).inputs['Normal'])
    p=lambda u,z,rx,ry,k=0.:(z,rx,ry,L(u).x+k*(Pv.x-N.x),L(u).y+k*(Pv.y-N.y)); o=lathe('robe',[p(0,N.z+.02,.10,.10),p(.05,N.z-.03,.19,.19),p(.2,N.z-.12,.27,.27),p(.5,(N.z+Pv.z)/2,.33,.33),p(.9,Pv.z,.40,.40,.05),p(1.,g+.02,.47,.47,.12)],m,13,.10,seed)
    h=lathe('hair',[(Hd.z+.215,.02,.02,Hd.x,Hd.y),(Hd.z+.195,.075,.075,Hd.x,Hd.y),(Hd.z+.12,.105,.105,Hd.x+.02*(Pv.x-Hd.x),Hd.y+.02*(Pv.y-Hd.y)),(Hd.z+.02,.105,.105,Hd.x+.10*(Pv.x-N.x)*1.,Hd.y+.10*(Pv.y-N.y)),(N.z-.02,.115,.115,N.x+.22*(Pv.x-N.x),N.y+.22*(Pv.y-N.y)),(N.z-.20,.10,.10,N.x+.42*(Pv.x-N.x),N.y+.42*(Pv.y-N.y))],mat('hairb',(.006,.005,.005),.38),41,.045,seed); return o,h
def build(shot,spp,WH):
    n=dict(d1=132,d2=84,r1=216)[shot]; common.init(spp,*WH,exposure=0,bloom=.4,bthr=1.2); vol_settings(1.,64); r=random.Random(4)
    if shot=='d1':
        z=ground1851(); oak(-7.2,14,z(-7.2,14),1.,.4); oak(8.5,19,z(8.5,19),1.15,2.1); oak(-15,24,z(-15,24),1.2,4.); oak(19,27,z(19,27),1.1,1.); table(z,.25,8.3)
        folk(n,z,grp(-1.55,6.75,[('f',188,'f_gestic_listen_left_01'),('m',318,'m_gestic_talk_right_01')],1)+grp(2.25,6.7,[('m',205,'m_gestic_talk_left_01'),('m',70,'m_gestic_listen_accept_01'),('f',338,'f_gestic_listen_right_01')],2,.68)
            +[('m',.62,9.25,6,0,'m_work_mid'),('f',-.42,9.35,-14,0,'f_idle_look_around_02')]+grp(-3.7,10.2,[('m',150,'m_gestic_talk_neutral_01'),('f',20,'f_gestic_listen_neutral_01'),('m',265,'m_gestic_laugh_low')],3,.7)
            +grp(4.7,12.4,[('f',210,'f_gestic_talk_neutral_02'),('m',35,'m_gestic_listen_neutral_01')],4)+grp(.9,14.6,[('m',100,'m_gestic_talk_excited_01'),('m',260,'m_drink_idle'),('f',0,'f_gestic_laugh_low')],5,.75)
            +[('m',-6.4,13.2,60,0,'m_walk_stroll_01'),('f',-6.9,12.8,62,0,'f_walk_stroll_01'),('m',7.6,15.5,-70,0,'m_idle_look_around_02')])
        T=template('wooden_barrels_01',1.5,0,ph=True); put_(T,(4.9,9.6,z(4.9,9.6)),.4); bk=template('wicker_basket_01',.5,0,ph=True); put_(bk,(-2.2,6.9,z(-2.2,6.9)),.3); put_(bk,(1.9,7.1,z(1.9,7.1)),2.); put_(template('carriage',5.2,0),(10.5,14.5,z(10.5,14.5)),2.4)
        volume((0,60,8),(260,260,40),.0004,(1,.94,.84),.6); c=cam(35,4.); camrun(c,n,lambda t,u:(-1.5+.16*t,.4+.12*t,1.50),lambda t,u:(.25,14,1.75),lambda t,u:8.0,(.010,.004),.9)
    if shot=='d2': # hands up
        z=ground1851(); oak(-8.,17,z(-8.,17),1.2,.4); oak(10,22,z(10,22),1.15,2.1)
        folk(n,z,[('f',-.72,2.7,182,.55),('m',.62,2.55,176,.35),('m',-1.75,3.9,170,.75),('f',1.75,3.7,190,.6),('m',.05,4.5,180,.9),('f',-2.9,5.4,168,.8),('m',2.9,5.2,194,.5),('m',-.95,6.1,176,1.0),('f',1.15,6.4,184,.9),('m',.35,9.3,0,0),('m',-1.15,9.9,14,0),('f',1.55,9.8,-16,0)],7)
        volume((0,60,8),(260,260,40),.0005,(1,.94,.84),.6); c=cam(42,2.6); camrun(c,n,lambda t,u:(-.10+.05*t,.35+.05*t,1.44),lambda t,u:(.05,9,2.05),lambda t,u:2.6,(.012,.005),1.1)
    if shot=='r1': # first light. one fire
        common.S.view_settings.exposure=.45; skydusk((.030,.060,.135),(.13,.15,.20),(.95,.46,.20),.75,6.5,.4); sun=Vector((-.30,1.,.03)).normalized(); omats()
        fn=lambda X,Y:.10+.05*fbm(X,Y,3.,4,3,.5)+.012*fbm(X,Y,.5,3,5)-.55*np.clip((Y-8.2+.8*fbm(X,Y,7.,3,8))/2.4,0,1); gm=tex('brown_mud_03',.35,1,(.62,.55,.46),1.4); X,Y=np.meshgrid(np.linspace(-26,26,420),np.linspace(-3,16,260)); i=np.arange(259)[:,None]*420+np.arange(419)[None]; npmesh('sh',np.stack([X,Y,fn(X,Y)],-1).reshape(-1,3),np.stack([i,i+1,i+421,i+420],-1).reshape(-1,4),gm); z=lambda x,y:float(fn(np.array([[float(x)]]),np.array([[float(y)]]))[0,0])
        wt=mat('riv',(.012,.018,.022),.03); terrain('rw',1300,900,lambda X,Y:.030*fbm(X,Y,13.,4,2,.5)+.008*fbm(X,Y,2.2,3,5),wt,(0,655,0)); q=M(wt.node_tree); bp_=nd(wt.node_tree,'Bump',{'Strength':.16,'Distance':.03,'Height':q.noise(nd(wt.node_tree,'TexCoord').outputs['Object'],.9,4,.55)}); wt.node_tree.links.new(bp_.outputs[0],P(wt).inputs['Normal'])
        for f in(1,n): bpy.data.objects['rw'].location.x=.10*(f-1)/FPS; bpy.data.objects['rw'].keyframe_insert('location',frame=f)
        far_shore(620,0,4,(.035,.045,.045),1.6,1400,3.2); far_shore(1200,0,9,(.12,.15,.20),40,2200,30)
        # tule reeds: thick banks either side, open water in the middle
        rd=mat('tule',(.105,.10,.045),.75); t_=mat('tulecut',(.30,.235,.125),.85); b=bmesh.new()
        def reed(x,y,h,z0): a=r.uniform(0,6.28); w=.006+.004*r.random(); lx,ly=r.gauss(0,.10)*h,r.gauss(0,.08)*h; p=[]; [p.append((x+lx*(k/4)**2,y+ly*(k/4)**2,z0+h*k/4)) for k in range(5)]; g=[[b.verts.new((q_[0]+s*w*(1-k/5)*math.cos(a),q_[1]+s*w*(1-k/5)*math.sin(a),q_[2])) for s in(-1,1)] for k,q_ in enumerate(p)]; [b.faces.new((g[k][0],g[k][1],g[k+1][1],g[k+1][0])) for k in range(4)]
        for _ in range(9000): s=r.choice((-1,1)); y=r.uniform(8.6,25); e_=(3.0+.10*y) if s>0 else (4.4+.12*y); x=s*(e_+abs(r.gauss(0,1))*3.4); reed(x,y,r.uniform(1.2,2.7),-.35)
        for _ in range(900): s=r.choice((-1,1)); y=r.uniform(3.6,8.4); reed(s*(5.6+abs(r.gauss(0,1))*2.),y,r.uniform(.5,1.6),.05)
        obj('reeds',b,[rd]); dome(-3.55,6.3,1.55,t_,3); dome(-6.6,8.0,1.45,t_,5); dome(6.2,7.0,1.5,t_,8); tuleboat(-.75,7.75,.03,math.radians(28),t_)
        # the hearth, and someone keeping the flame out of the wind
        F=(.36,4.35); C=(-.6,-.2,.95); zf=z(*F); chunks('st',[(F[0]+.27*math.cos(a),F[1]+.27*math.sin(a),zf+.03,(.075,.06,.055)) for a in np.arange(0,6.2,.62)],tex('rock_07' if 0 else 'dark_rock',.8,1,(.6,.55,.5)),4,smooth=True); [stick((F[0]+.17*math.cos(a),F[1]+.17*math.sin(a),zf+.02),(F[0]-.05*math.cos(a),F[1]-.05*math.sin(a),zf+.13),.017,MO['char'],8) for a in np.arange(0,6.2,.8)]
        fl=flame('camp',(F[0],F[1],zf+.02),.50,22,n,C,st=3.6,hot=.62,sx=.8,slow=.76); fl2=flame('camp',(F[0]+.05,F[1]+.05,zf+.02),.36,60,n,C,st=3.,hot=.6,sx=.8,flip=True,slow=.6); l=light('POINT',(F[0],F[1],zf+.28),46,(1.,.47,.16),.06); flick(l,n,2.,.30)
        def hold(t,X,I,h):
            for s,k in(('L',-1),('R',1)): turn(X,I,ARM(s),rot((0,0,1),math.radians(16*k))@rot((1,0,0),-math.radians(34 if s=='R' else 26))); turn(X,I,(f'Bip01 {s} Hand',f'Bip01 {s} Finger'),rot((1,0,0),-math.radians(44+3*math.sin(t*.9+k))))
            return X,h
        a,ms=person('Male_Adult_12','m_crouch_idle',(F[0]+.50,F[1]-.42,z(F[0]+.50,F[1]-.4)),math.radians(-130),n,1.,speed=.35,tint=(.10,.075,.06),fn=hold); a.location.z-=lowest(a,ms)-z(F[0]+.5,F[1]-.4); robe(a,z(F[0]+.5,F[1]-.4)); print('NOTE hands',[[round(v,2) for v in a.matrix_world@a.pose.bones[b_].head] for b_ in('Bip01 L Hand','Bip01 R Hand','Bip01 Head')],'low',round(lowest(a,ms),3))
        embers(36,(.3,.3,1.4),(F[0],F[1],zf+.2),(.0008,.0018),30,2,n,(.03,.0,.22)); volume((0,300,3.2),(900,640,8.),.0065,(.86,.92,1.),.5); volume((0,12,.9),(60,26,1.5),.014,(.9,.94,1.),.5)
        c=cam(32,2.8); camrun(c,n,lambda t,u:(-.62+.022*t,-.35+.05*t,1.02),lambda t,u:(.28,12,.86),lambda t,u:4.75-.05*t,(.004,.0015),.6)
    return n
