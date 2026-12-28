# Antioch, spring 1876: residents driven out, their homes burning behind them.
from ad_old import *
import common
def blaze(ops,face,n,r,C,p=.8,roof=None,e=900,big='fire',lick=1.):
    "flames pushing out of openings and through a roof, with light that flickers on the street"
    for i,(x,y,za,zb) in enumerate(ops):
        if r.random()>p: continue
        h=r.uniform(1.5,2.7)*lick*(r.uniform(.7,1.3) if lick>1 else 1); flame('camp',(x+face*r.uniform(.05,.45),y+r.uniform(-.1,.1),max(za-.15,.1)),h,r.randrange(20,120),n,C,sx=r.uniform(.6,.9),flip=r.random()<.5,smoke=.25)
        if i%2==0: l=light('POINT',(x+face*.8,y,(za+zb)/2+.4),e*r.uniform(.6,1.2),(1.,.42,.12),.35); flick(l,n,r.random()*99)
    if roof:
        (xa,xb),(ya,yb),z,num,hh=roof
        for j in range(num): k=big if j%2==0 else 'camp'; q=hh*r.uniform(.8,1.2)*(1.15 if k=='fire' else 1); flame(k,(r.uniform(xa,xb),ya+(j+.5)*(yb-ya)/num,z-.4+r.uniform(-.3,.2)),q,r.randrange(*((5,45) if k=='fire' else (22,110))),n,C,smoke=.35,sx=r.uniform(.8,1.05),flip=r.random()<.5,st=5.2)
        l=light('POINT',((xa+xb)/2,(ya+yb)/2,z+2.4),e*10,(1.,.40,.11),1.2); flick(l,n,r.random()*99)
def flick(l,n,s,a=.45):
    e=l.data.energy
    if n<2: return
    for f in range(1,n+1): l.data.energy=e*(1+a*noise.fractal(Vector((f*.23,s,0)),1.,2.,3)); l.data.keyframe_insert('energy',frame=f)
def smoke_v(loc,h,f0,n,dens=3.,sx=1.,col=(.10,.085,.075)):
    e,o=fire('boom',loc,h,f0,n,st=0.,smoke=dens*2.2,sx=sx); m=o.data.materials[0]; [setattr(x.inputs['Color'],'default_value',(*col,1)) for x in m.node_tree.nodes if x.type=='PRINCIPLED_VOLUME']; return o
TOWN=['Wood_Male_01','Business_Male_06','Male_Adult_02','Male_Adult_07','Gardener_Male_01','Male_Adult_03']
def mob(n,L,seed=4,C=(0,-1.2,1.55)):
    r=random.Random(seed); out=[]
    for av,cl,loc,yaw,ph,h,tor in L:
        fn=aim_arms(-1,'R',r.uniform(62,92),r.uniform(-20,8)) if tor else None; g=MO['gz'](loc[0],loc[1],.10)-.022; a,ms=person(av,cl,(loc[0],loc[1],max(loc[2],g)),math.radians(yaw),n,ph,tint=(.30,.27,.25),fn=fn,sc=r.uniform(.94,1.05)); hat(a,av,h,(.25,.22,.2))
        if tor: torch_flame(torch(a,av,'R'),n,tor,.6,len(out),C)
        out.append(a)
    return out
def leaving(n,L,seed=6):
    r=random.Random(seed)
    for i,(cl,loc,yaw,ph,h,b,sc) in enumerate(L):
        a,ms=person('Male_Adult_15',cl,loc,math.radians(yaw),n,ph,tint=r.choice(((.07,.09,.14),(.05,.055,.07),(.12,.10,.085),(.06,.08,.10))),sc=sc*.95); 
        if h: hat(a,'Male_Adult_15',h,(.30,.29,.27) if h=='cone' else (.3,.28,.26))
        else: hat(a,'Male_Adult_15','bowler',(.15,.14,.14))
        queue(a,'Male_Adult_15')
        if b: bundle(a,'Male_Adult_15',i+2)
def grounded(q,sink=.02):
    "lower a tipped-over prop until its lowest corner is in the mud"
    e,L=q; bpy.context.view_layer.update(); lo=min((o.matrix_world@v.co for o in L for v in o.data.vertices),key=lambda p:p.z); e.location.z+=MO['gz'](lo.x,lo.y,.05)-sink-lo.z; return q
def left_behind():
    "what people could not carry"
    r=random.Random(3); C_=lambda n,sz,ax: template(n,sz,ax,ph=True)
    for n,sz,ax,x,y,z,ro in (('wooden_crate_01',.62,0,-1.15,5.4,.0,(0,0,.5)),('wooden_crate_02',.7,0,2.35,8.2,.0,(0,0,1.1)),('wicker_basket_01',.55,0,.35,6.1,.22,(1.5708,0,.8)),('chinese_stool',.40,0,-.35,7.7,.2,(1.5708,0,.75)),('chinese_stool',.40,0,1.5,6.6,.0,(0,0,.4)),('wooden_barrels_01',1.6,0,-2.7,9.5,.0,(0,0,.3)),('wooden_bucket_01',.36,2,-.05,4.7,.13,(1.5,0,2.2)),('brass_pot_01',.3,0,.75,5.1,.02,(.3,.2,0))): grounded(put_(C_(n,sz,ax),(x,y,z),0,1,rot3=ro))
    c=mat('clothes',(.05,.06,.10),.95); c2=mat('clothes2',(.16,.04,.03),.95)
    for i,(x,y,m) in enumerate(((.05,5.6,c),(-.7,6.6,c2),(1.0,7.6,c),(-1.6,7.0,c2))): o=blob('cloth',m,(.34,.26,.055),i+3,.5,4); o.location=(x,y,.03)
    for i,(x,y) in enumerate(((.55,4.55),(.98,4.75))): put_(template('hatcon',.46,0),(x,y,.02+.1*i),0,1,rot3=(.12+2.2*i*0,.18,.5*i)) if i==0 else None
def set_china(n,burn=True,C=(0,-1.2,1.55),left=True):
    omats(); r=random.Random(12); skydusk((.007,.012,.028),(.030,.026,.040),(.20,.085,.045),.6); mudstreet()
    L=[]; R_=[]; yl=2.; k=0
    for w,h,wd,b,bal in((5.6,5.6,'b1',.40,True),(4.6,3.0,'b3',.75,False),(6.0,5.7,'b2',.55,True),(4.8,3.1,'b1',.7,False),(5.6,5.5,'b3',.5,False),(5.,3.,'b2',.4,False),(6.,5.6,'b1',.4,True)): ops,_=house(-4.9,yl+w/2,w,8.5,h,1,40+k,wd,b if burn else 0,True,True,bal,((1.,.30,.05),2.2) if burn else None); L.append((ops,yl,w,h,b)); yl+=w+r.uniform(.5,1.1); k+=1
    yr=-1.5
    for w,h,wd,bal in((5.2,3.1,'b2',False),(6.2,5.6,'b3',True),(4.8,3.,'b1',False),(5.6,5.6,'b2',True),(5.2,3.1,'b3',False),(6.,5.5,'b1',False),(5,3,'b2',False)): ops,_=house(4.9,yr+w/2,w,8.5,h,-1,60+k,wd,0. if yr<9 else .45*burn,True,True,bal,None if yr<9 or not burn else ((1.,.30,.05),2.)); R_.append((ops,yr,w,h)); yr+=w+r.uniform(.5,1.1); k+=1
    if burn:
        for i,(ops,y,w,h,b) in enumerate(L[:6]): blaze(ops,1,n,r,C,p=.8 if i<3 else .6,roof=((-8.5,-5.4),(y,y+w),h+.2,3 if i<4 else 2,4.2+.8*(i%2)),e=130 if i else 90)
        for ops,y,w,h in R_[2:6]: blaze(ops,-1,n,r,C,p=.6,roof=((5.4,8.5),(y,y+w),h+.2,3,4.2),e=120)
        for i,(x,y,hh,k) in enumerate(((-3.4,33,10.5,'camp'),(1.2,35,13.,'fire'),(4.6,33,10.,'camp'),(-.8,36,15.,'camp'),(-6.8,36,14.,'fire'),(7.6,37,15.,'camp'))): flame(k,(x,y,-.6),hh,(8 if k=='fire' else 25)+i*6,n,C,st=2.0,smoke=.55,flip=bool(i%2))
        l=light('POINT',(0,42,7),5200,(1.,.36,.09),3.); flick(l,n,5.)
    if left: left_behind()
def build(shot,spp,WH):
    n=dict(c1=120,c3=120,c4=66)[shot]
    common.init(spp,*WH,exposure=.0,bloom=.35,bthr=1.3); vol_settings(2.,64)
    if shot=='c3': # the night of the fire: a crowd watches an emptied street burn
        C=(.10,-1.6,1.42); set_china(n,True,C); volume((0,22,6),(60,70,14),.0055,(1,.88,.78),.45); embers(520,(13,24,9),(0,17,.3),(.0025,.0075),45,1,n,(1.1,.3,1.7)); embers(60,(5,4,3),(0,5,.5),(.001,.0022),45,4,n,(1.0,.2,1.2))
        mob(n,[('Wood_Male_01','m_gestic_talk_left_01',(-1.40,2.45,0),160,1.2,'slouch',60),('Gardener_Male_01','m_idle_waiting_01',(1.78,2.55,0),-150,2.2,'slouch',0),('Business_Male_06','m_gestic_listen_left_01',(-2.45,4.3,0),128,1.,'bowler',0),
            ('Male_Adult_02','m_walk_slow_01',(-.95,9.6,0),196,.4,'slouch',45),('Male_Adult_03','m_run_slow_01',(1.55,12.6,0),158,.3,'slouch',40),('Wood_Male_01','m_gestic_talk_excited_01',(-1.75,14.2,0),65,3.,'bowler',0),('Business_Male_06','m_gestic_listen_right_01',(-.75,14.9,0),-70,2.,'slouch',0),('Male_Adult_07','m_walk_neutral_01',(2.5,17.5,0),185,.7,'bowler',0)],C=C)
        c=cam(35,3.2); camrun(c,n,lambda t,u:(C[0]+.03*t,C[1]+.10*t,C[2]),lambda t,u:(-.15,12,1.95),lambda t,u:7.,(.02,.006),1.2)
    if shot=='c1': # a spring afternoon: people ordered out walk to the landing while the town watches
        common.S.view_settings.exposure=.15; hdri('kloofendal_48d_partly_cloudy_puresky',.7,-.5); sunlamp(Vector((-.70,.30,.55)).normalized(),4.2,(1.,.92,.78),.012); omats(); mudstreet(y1=42,tint=(.62,.52,.42),wetlevel=-.075); r=random.Random(3)
        yl=1.6
        for w,h,wd,bal in((5.6,5.6,'b1',True),(4.6,3.0,'b3',False),(6.0,5.7,'b2',True),(4.8,3.1,'b1',False),(5.6,3.2,'b3',False)): house(-5.1,yl+w/2,w,8.5,h,1,40+int(yl),wd,0.,True,True,bal,None); yl+=w+r.uniform(.5,1.1)
        yr=2.8
        for w,h,wd,bal in((6.2,5.6,'b3',True),(4.8,3.,'b1',False),(5.6,5.6,'b2',True),(5.2,3.1,'b3',False)): house(5.1,yr+w/2,w,8.5,h,-1,60+int(yr),wd,0.,True,True,bal,None); yr+=w+r.uniform(.5,1.1)
        # the landing: river, wharf, a schooner, the far shore
        wt=mat('riv',(.030,.045,.050),.07); terrain('rw',900,700,lambda X,Y:.05*fbm(X,Y,9.,4,2,.5)+.02*fbm(X,Y,1.9,3,5),wt,(0,492,-1.2)); wd=tex('weathered_planks',.6,1,(.62,.56,.48),1.4); b=bmesh.new()
        for i in range(70): box(b,(r.gauss(0,.03),37+i*.26,-.02+r.gauss(0,.012)),(4.2,.24,.06))
        obj('wharf',b,[wd]); [log((s*2.,y,-3),(s*2.,y,.75 if (k%2) else .1),.14,wd,k) for s in(-1,1) for k,y in enumerate(np.arange(37.5,55,2.6))]
        sc=template('schooner2',24.,0); put_(sc,(9.5,58.,-2.9),math.radians(8)); fb=mat('far',(.10,.11,.08),1.); bb=bmesh.new(); [box(bb,(x*16,520+r.uniform(-9,9),0),(17,40,r.uniform(3,9))) for x in range(-34,35)]; obj('far',bb,[fb]); wire
        hy=fbm(np.linspace(-900,900,300)[None],np.zeros((1,300)),260.,5,4,.5)[0]; bm_=bmesh.new(); xs=np.linspace(-1500,1500,300); v0=[bm_.verts.new((x,1500,-5)) for x in xs]; v1=[bm_.verts.new((x,1500,34+26*h_)) for x,h_ in zip(xs,hy)]; [bm_.faces.new((v0[i],v0[i+1],v1[i+1],v1[i])) for i in range(299)]; obj('hz',bm_,[mat('hz',(.20,.24,.28),1.)])
        leaving(n,[('m_walk_slow_01',(-.55,8.6,.02),182,.2,'cone',True,1.),('m_walk_slow_01',(.55,10.4,.02),178,.7,None,False,1.02),('m_walk_neutral_01',(-1.0,12.6,.02),180,.1,'slouch',True,.98),('m_walk_slow_01',(.35,14.6,.02),183,.5,'cone',False,1.),('m_walk_slow_01',(-.2,17.4,.02),180,.9,None,True,.96),('m_walk_neutral_01',(.9,20.,.02),181,.3,'cone',True,1.),('m_walk_slow_01',(-.8,23.,.02),179,.6,None,False,1.),('m_walk_slow_01',(.3,26.5,.02),180,.0,'cone',True,1.),('m_walk_slow_01',(-.4,31.,.02),180,.4,None,True,1.),('m_walk_slow_01',(.5,38.,.05),180,.2,'cone',False,1.)])
        C_=lambda n_,sz,ax: template(n_,sz,ax,ph=True)
        for n_,sz,ax,x,y,z,ro in (('wooden_crate_01',.62,0,-2.7,7.6,.02,.5),('wooden_crate_02',.7,0,-2.9,8.5,.02,1.1),('wicker_basket_01',.55,0,-2.5,8.1,.02,.8),('chinese_stool',.40,0,2.75,9.2,.02,.4),('wooden_barrels_01',1.6,0,3.0,13.,.02,.3)): put_(C_(n_,sz,ax),(x,y,z),ro)
        for av,cl,loc,yw,ph,h,fn in(('Wood_Male_01','m_idle_neutral_01',(-1.22,2.5,.02),172,2.,'slouch',None),('Business_Male_06','m_idle_neutral_03',(1.32,2.9,.02),190,1.,'bowler',None),('Gardener_Male_01','m_idle_angry_01',(2.25,4.6,.02),160,4.,'slouch',aim_arms(-1,'R',86,8)),('Male_Adult_02','m_idle_neutral_01',(-2.7,5.4,.02),215,3.,'slouch',None),('Male_Adult_03','m_idle_nervous_01',(2.9,7.4,.02),120,5.,'bowler',None),('Male_Adult_07','m_idle_neutral_03',(-3.1,10.5,.16),262,1.,'slouch',None),('Wood_Male_01','m_idle_neutral_01',(3.2,11.,.16),95,6.,'slouch',None),('Male_Adult_02','m_idle_neutral_03',(-3.1,16.,.16),265,2.,'bowler',None),('Gardener_Male_01','m_idle_neutral_01',(3.1,17.5,.16),92,3.,'slouch',None)): townsman(n,av,cl,loc,yw,ph,h,(.30,.27,.25),fn)
        volume((0,40,8),(120,150,16),.0032,(1,.93,.82),.6); c=cam(38,3.2); camrun(c,n,lambda t,u:(.02+.03*t,-.6+.14*t,1.60),lambda t,u:(.02,16,1.75),lambda t,u:lerp(3.4,9.,ease((t-1.)/1.6)),(.014,.005),1.1)
    if shot=='c4': # what was left in the road
        C=(-.10,-.05,.34); set_china(n,True,C,False); C_=lambda n_,sz,ax: template(n_,sz,ax,ph=True); common.S.view_settings.exposure=-.55
        put_(C_('chinese_stool',.40,0),(-.42,1.95,.16),0,1,rot3=(1.52,.12,2.5)); put_(C_('brass_pot_01',.24,0),(.24,1.18,.06),0,1,rot3=(1.25,.35,.5)); put_(C_('wicker_basket_01',.5,0),(.62,2.05,.20),0,1,rot3=(1.35,.1,.8)); put_(C_('wooden_crate_01',.6,0),(-.95,2.7,.0),.6)
        for i,(x,y,cl) in enumerate(((-.02,1.45,(.05,.07,.13)),(.42,1.72,(.16,.035,.025)),(-.62,1.95,(.14,.12,.09)))): o=blob('cloth',cloth(cl,i),(.30,.22,.035),i+3,.38,6); o.location=(x,y,.015); [setattr(v,'co',v.co+Vector((0,0,.016*noise.noise(Vector((v.co.x*16+i*9,v.co.y*7,0)))+.010*noise.noise(Vector((v.co.x*9,v.co.y*31,i)))))) for v in o.data.vertices]
        pp=mat('paper',(.55,.49,.38),.85); r=random.Random(6)
        for i in range(5): b=bmesh.new(); bmesh.ops.create_grid(b,x_segments=10,y_segments=12,size=1); s_=r.uniform(.05,.08); k=r.uniform(1.2,2.6); [setattr(v,'co',Vector((v.co.x*s_*.7,v.co.y*s_,.012*math.sin(v.co.x*k+i)+.010*math.sin(v.co.y*k*.7)))) for v in b.verts]; o=obj('pg',b,[pp],(r.uniform(-.5,.5),r.uniform(.75,2.1),.05),(r.gauss(0,.2),r.gauss(0,.2),r.uniform(0,6))); [setattr(q,'use_smooth',True) for q in o.data.polygons]
        fl=flame('camp',(-.10,1.42,.03),.26,60,n,C,st=4.6,hot=.7,sx=.9); l=light('POINT',(-.10,1.34,.17),3.2,(1.,.45,.14),.05); flick(l,n,3.,.4); k=light('AREA',(-1.4,3.4,2.4),110,(1.,.42,.13),1.2); aim(k,(0,1.4,0)); flick(k,n,8.,.35); k2=light('AREA',(1.6,.2,1.2),5,(1.,.5,.2),.8); aim(k2,(0,1.4,.1))
        embers(260,(3.2,5,2.2),(0,2.4,.1),(.0012,.0034),45,2,n,(.7,-.25,.75)); volume((0,22,6),(60,70,14),.0055,(1,.88,.78),.45)
        c=cam(48,2.2); camrun(c,n,lambda t,u:(C[0]+.03*t,C[1]+.03*t,C[2]-.02*t),lambda t,u:(.04,1.45,.13),lambda t,u:1.36,(.004,.004),1.1)
    return n
