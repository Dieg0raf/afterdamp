# Schools. Everyone is an adult avatar; no real marks, mascots, names or signs. Nobody is hurt in any of these.
from ad_syc2 import *
import common
CR=['Male_Adult_04','Female_Adult_09','Male_Adult_12','Female_Adult_01','Male_Adult_17','Female_Adult_14','Male_Adult_09','Female_Adult_08','Male_Adult_18','Female_Adult_12','Male_Adult_16','Female_Adult_15']
def crowdkit(n,k=12,seed=2,cheer=.75):
    "a dozen animated people, each in its own collection, to be repeated far away as instances"
    r=random.Random(seed); C=[]; root=common.S.collection
    for i in range(k):
        av=CR[i%len(CR)]; f=av.startswith('F'); cl=(('f_' if f else 'm_')+r.choice(('cheer_01','cheer_03','claphands_01'))) if r.random()<cheer else ('f_idle_neutral_01' if f else 'm_idle_nervous_01'); tm=r.choice(((.7,.7,.75),(.35,.3,.3),(.5,.45,.3),(.25,.3,.45),(.8,.78,.7))); a,ms=person(av,cl,(0,0,0),0,n,r.uniform(0,6),tint=tm); c=bpy.data.collections.new('cr'); 
        for o in[a]+ms: root.objects.unlink(o); c.objects.link(o)
        C.append(c)
    return C
def seat(C,pts,seed=1,sc=(.94,1.05)):
    r=random.Random(seed)
    for x,y,z,yaw in pts: e=link(bpy.data.objects.new('seat',None)); e.instance_type='COLLECTION'; e.instance_collection=r.choice(C); e.location=(x+r.gauss(0,.07),y+r.gauss(0,.05),z); e.rotation_euler=(0,0,yaw+r.gauss(0,.18)); s=r.uniform(*sc); e.scale=(s,s,s)
def up(p,amt=150,side='LR',sp=14,f=1.3):
    "arms thrown up, moving with the crowd"
    def fn(t,X,I,h):
        for s,k in(('L',-1),('R',1)):
            if s in side: a=amt+12*math.sin((t*f+p)*6.283); turn(X,I,ARM(s),rot((0,1,0),math.radians(sp*k))@rot((1,0,0),-math.radians(a)))
        h=h.copy(); h[2]+=.05*max(0,math.sin((t*f+p)*6.283)); return X,h
    return fn
def near(n,L,seed=3):
    for q in L: av,cl,loc,yaw,ph,tn=q[:6]; person(av,cl,loc,math.radians(yaw),n,ph,tint=tn,fn=q[6] if len(q)>6 else None)
def bleach(x0,x1,y0,z0,rows,dy,dz,m,mm):
    "aluminium benches: rows climb along dy"
    b=bmesh.new(); 
    for i in range(rows): y=y0+i*dy; z=z0+i*dz; box(b,((x0+x1)/2,y,z-.03),(x1-x0,abs(dy)*.62,.05)); box(b,((x0+x1)/2,y+dy*.42,z+.40),(x1-x0,.24,.045)); box(b,((x0+x1)/2,y-dy*.3,z-dz/2),(x1-x0,.03,dz*.9),1)
    obj('ble',b,[m,mm])
def plain(shot,n):
    pass
def pedestal(x,y,rad=.30,h=.82):
    "the round concrete footing a car park lamp stands on: cast in a tube, chipped and scraped by bumpers, bolts at the plate, dirt and weeds at the foot"
    m=tex('concrete_wall_008',1.1,1,(.60,.58,.53),1.6); t=m.node_tree; q=M(t); p=P(m); g=nd(t,'NewGeometry').outputs['Position']; z=nd(t,'SeparateXYZ',[g]).outputs[2]; b=p.inputs['Base Color'].links[0].from_socket; n=q.noise(g,5.,7,.7); yel=q.mul(q.mul(q.ss(z,.30,.33),q.ss(z,.60,.57)),q.ss(q.noise(g,9.,8,.75),.46,.56)); c=q.mix(q.mul(yel,.55),b,(.34,.25,.05)); c=q.mix(q.mul(q.ss(z,.22,.0),q.add(.35,q.mul(n,.6))),c,(.05,.045,.038)); sc=q.mul(q.ss(q.m('ABSOLUTE',q.sub(z,.47)),.035,.01),q.ss(q.noise(nd(t,'Mapping',[g,None,None,(3.,3.,40.)]).outputs[0],2.,5,.6),.50,.60)); t.links.new(q.mix(q.mul(sc,.8),c,(.02,.018,.017)),p.inputs['Base Color'])
    na,nz=96,48; A,Z=np.meshgrid(np.linspace(0,2*np.pi,na+1)[:-1],np.linspace(-.05,h,nz)); R_=rad*(1+.012*np.sin(A*2+1.))+.004*fbm(A*2,Z*2,.5,4,3,.55); e=np.clip((Z-h+.03)/.03,0,1); R_=R_-.022*e**2; ch=np.minimum(0,fbm(np.cos(A)*3,np.sin(A)*3+Z*4,.9,4,8,.55)+.30)*np.clip((Z-.55)/.27,0,1)*.10; R_=R_+ch; i=np.arange(nz-1)[:,None]*na+np.arange(na)[None]; j=np.arange(nz-1)[:,None]*na+(np.arange(na)[None]+1)%na; o=npmesh('base',np.stack([x+np.cos(A)*R_,y+np.sin(A)*R_,Z],-1).reshape(-1,3),np.stack([i,j,j+na,i+na],-1).reshape(-1,4),m,None,(0,0,0),True)
    cb=bmesh.new(); vs=[cb.verts.new((x+math.cos(a)*(rad-.024),y+math.sin(a)*(rad-.024),h-.002)) for a in np.linspace(0,6.2832,49)[:-1]]; cb.faces.new(vs); obj('cap',cb,[m]); ir=grime(mat('plate',(.16,.15,.14),.6,.6),.2,14); cube('pl',(x,y,h+.012),(.27,.27,.024),ir,bev=.003); [stick((x+a*.10,y+b_*.10,h),(x+a*.10,y+b_*.10,h+.065),.011,ir,8) for a in(-1,1) for b_ in(-1,1)]
    r=random.Random(4); chunks('ftd',[(x+math.cos(a)*d,y+math.sin(a)*d,.0+q_*.15,(q_,q_*.8,q_*.55)) for a,d,q_ in[(r.uniform(0,6.28),rad+.01+abs(r.gauss(0,.10)),.003+r.random()**4*.018) for _ in range(420)]],tex('dark_rock',2.,1,(.6,.55,.5)),4,smooth=True); wb=bmesh.new()
    for _ in range(150):
        a=r.gauss(-1.9,.8); d=rad+r.uniform(0,.05); X,Y=x+math.cos(a)*d,y+math.sin(a)*d; hh=r.uniform(.05,.22); l=(r.gauss(0,.05),r.gauss(0,.05)); f=[wb.verts.new((X+l[0]*u*u+s_*.0025*(1-u),Y+l[1]*u*u,hh*u)) for u in(0,.5,1) for s_ in(-1,1)]; wb.faces.new((f[0],f[1],f[3],f[2])); wb.faces.new((f[2],f[3],f[5],f[4]))
    obj('weed',wb,[mat('weed',(.10,.095,.045),.9)])
def school_front(x,y,w,h,r):
    "what a plain school wall carries: downpipes, conduit, vents, a unit on the roof, benches, a bin, one covered walk"
    pm=MT.setdefault('pipe',grime(mat('pipe',(.20,.20,.19),.5,.4),.2,6)); dk=MT.setdefault('vent',mat('vent',(.03,.03,.032),.7)); f=y-7.02
    for i in range(int(w/7.2)): X=x-w/2+3.+i*7.2; stick((X,f-.16,0),(X,f-.16,h),.055,pm,8); cube('hopper',(X,f-.16,h-.12),(.20,.16,.24),pm)
    for i in range(int(w/4.8)): cube('vent',(x-w/2+2.8+i*4.8,f-.03,h-1.0+r.uniform(-.1,.1)),(.7,.06,.32),dk)
    for i in range(3): X=x-w*.32+i*w*.30+r.uniform(-1.5,1.5); ww=r.uniform(1.4,2.6); hh=r.uniform(.7,1.3); cube('ac',(X,y-2.2,h+.3+hh/2),(ww,1.5,hh),pm,bev=.03); stick((X+ww*.7,y-2.4,h+.2),(X+ww*.7,y-2.4,h+1.1),.09,pm,8)
    stick((x-w/2+.6,f-.12,h-1.55),(x+w/2-.6,f-.12,h-1.62),.018,pm,6)
    for i in range(2): X=x-w*.2+i*w*.42; cube('bench',(X,f-1.5,.46),(1.8,.4,.06),pm); [cube('leg',(X+s_*.7,f-1.5,.22),(.06,.36,.44),pm) for s_ in(-1,1)]
    stick((x+w*.31,f-1.3,0),(x+w*.31,f-1.3,.95),.29,dk,16); [stick((x-w*.46+i*2.6,f-2.6,0),(x-w*.46+i*2.6,f-2.6,2.75),.06,pm,8) for i in range(5)]; cube('canopy',(x-w*.46+5.2,f-1.4,2.82),(11.2,2.9,.14),pm)
def build(shot,spp,WH):
    n=dict(k1=132,k2=84,k3=156,k5=144)[shot]; common.init(spp,*WH,exposure=.35,bloom=.6,bthr=1.2); vol_settings(1.,64); r=random.Random(5)
    if shot=='k1': # a packed football night, seen from the back rows
        common.S.view_settings.exposure=.1; night(.55,(.07,.055,.05),(.004,.009,.026)); al=mat('alu',(.42,.43,.44),.38,.9); dk=mat('dkb',(.06,.06,.065),.7); bleach(-26,26,1.6,-.45,14,.86,-.42,al,dk); bleach(-26,26,0.,.0,1,.86,-.42,al,dk)
        fz=-6.9; gr=tex('sparse_grass',.5,1,(.34,.95,.26),.6); terrain('field',1,1,lambda X,Y:X*0,gr) if 0 else cube('field',(0,55,fz-.05),(150,90,.1),gr); tk=tex('worn_asphalt',.3,1,(.55,.22,.15)); cube('track',(0,19,fz+.01),(150,7,.06),tk); ln=mat('chalk',(.80,.80,.76),.9); b=bmesh.new()
        for i in range(-10,11): box(b,(i*4.572,50,fz+.02),(.11,48,.03))
        for y in(26,74): box(b,(0,y,fz+.02),(98,.3,.03))
        for i in range(-50,51): [box(b,(i*.9144,y,fz+.02),(.07,.6,.03)) for y in(42,58)]
        obj('lines',b,[ln])
        # far stand, full
        bleach(-34,34,80,fz+.5,12,.9,.45,al,dk); C=crowdkit(n,12); seat(C,[(x,80+i*.9,fz+.5+i*.45,0) for i in range(12) for x in np.arange(-33,33,.62) if r.random()<.86],4)
        # the rows in front of the camera, backs to us
        seat(C,[(x+(i%2)*.3,1.6+i*.86,-.45-i*.42,math.pi) for i in range(2,14) for x in np.arange(-13-i,13+i,.60) if r.random()<.88],7)
        T_=(.9,.85,.85); near(n,[('Male_Adult_04','m_idle_nervous_01',(-1.15,1.25,-.12),176,1.2,T_,up(.1)),('Female_Adult_09','f_claphands_01',(-.42,1.32,-.12),184,.6,(.9,.8,.7)),('Male_Adult_12','m_idle_neutral_01',(.92,1.22,-.12),178,2.,(.8,.8,.9),up(.55,140,'R')),('Female_Adult_01','f_cheer_01',(1.72,1.4,-.12),172,3.1,(.8,.7,.7)),('Male_Adult_18','m_idle_neutral_01',(-1.95,1.45,-.12),186,.3,T_,up(.7,155)),('Male_Adult_17','m_idle_nervous_01',(2.45,1.6,-.42),190,4.,T_),('Female_Adult_14','f_idle_neutral_01',(-.75,2.3,-.42),180,2.2,T_,up(.3,160)),('Male_Adult_09','m_idle_neutral_01',(.25,2.35,-.42),182,.2,T_,up(.8,150)),('Female_Adult_08','f_claphands_01',(1.35,2.3,-.42),176,1.4,T_),('Male_Adult_16','m_idle_neutral_01',(2.1,2.5,-.42),180,5.,T_,up(.2,150,'L')),('Female_Adult_15','f_cheer_01',(-1.6,2.4,-.42),180,4.4,T_)])
        fb=light('AREA',(.5,-4.5,5.),160,(1.,.94,.86),3.); aim(fb,(0,2,.8))
        # two teams, small and out of focus
        hm=mat('h1',(.65,.62,.55),.25); hk=mat('h2',(.03,.035,.06),.25)
        for i in range(16):
            tm=i%2; av=('Sports_Male_02','Sports_Male_04')[tm] if 0 else ('Male_Adult_16','Male_Adult_09')[tm]; a,ms=person(av,('m_run_neutral_01','m_run_fast_01','m_run_slow_01')[i%3],(r.uniform(-12,9)+(2 if tm else 0),r.uniform(38,60),fz+.02),math.radians(r.choice((80,95,110,70,-80))),n,r.random(),tint=(1.3,1.3,1.25) if tm else (.18,.2,.35)); z,x,y,dy,dx=headtop(av); h=scatter('helm',[(0,0,0,(.135,.150,.140))],hm if tm else hk,sub=3); h.location=(x,y,z-.10); bpy.context.view_layer.update(); wear(a,av,'Bip01 Head',h,Matrix())
        # light towers: banks of lamps facing the field
        st=mat('pole',(.16,.16,.17),.5,.6); lm=emitmat('bank',(1.,.95,.86),170)
        for x,y in((-46,86),(-15,92),(15,92),(46,86)):
            stick((x,y,fz),(x,y,fz+31),.35,st,12); cube('rack',(x,y-.1,fz+30.5),(6.4,.3,3.2),st)
            for j in range(3): scatter('lamps',[(x-2.6+i*1.04,y-.45,fz+29.4+j*1.1,(.34,.10,.34)) for i in range(6)],lm,sub=2)
            l=light('SPOT',(x,y-1.2,fz+30.4),120000,(1.,.95,.87),1.4); l.data.spot_size=math.radians(100); l.data.spot_blend=.5; aim(l,(x*.35,40,fz))
        for x in(-34,34): l=light('SPOT',(x,-9,fz+31),80000,(1.,.95,.87),1.4); l.data.spot_size=math.radians(90); aim(l,(x*.3,52,fz))
        # goalposts
        yl=mat('goal',(.85,.70,.10),.5); [(stick((x,50,fz),(x,50,fz+3),.08,yl),stick((x,47.2,fz+3),(x,52.8,fz+3),.06,yl),stick((x,47.2,fz+3),(x,47.2,fz+10),.05,yl),stick((x,52.8,fz+3),(x,52.8,fz+10),.05,yl)) for x in(-52,52)]
        volume((0,48,9),(190,130,42),.00028,(.97,.98,1.),.55); c=cam(30,2.); camrun(c,n,lambda t,u:(.05+.05*t,-.75+.06*t,1.36),lambda t,u:(.1,40,3.2+.12*t),lambda t,u:3.4,(.022,.010),1.6)
    if shot=='k2': # a gym at full roar, from inside the student section
        common.S.view_settings.exposure=-.35; world((.5,.55,.62),.03); fl=tex('laminate_floor_02',.45,.5,(1.05,.80,.52),.4); cube('fl',(0,16,-.05),(44,40,.1),fl); w1=mat('gw',(.26,.25,.23),.8); w2=mat('gw2',(.10,.14,.20),.7); cube('wb',(0,33.5,5),(44,.3,10.2),w1); cube('wb2',(0,33.3,1.2),(44,.3,2.4),w2); [cube('ws',(s*21.5,16,5),(.3,40,10.2),w1) for s in(-1,1)]; cube('rf',(0,16,10.4),(44,40,.2),mat('rf',(.12,.12,.13),.9))
        tr=mat('truss',(.30,.31,.33),.5,.5)
        for x in range(-20,21,5): cube('tb',(x,16,9.9),(.22,40,.35),tr); [stick((x,y,9.9),(x,y+1.25,9.1),.04,tr) for y in np.arange(-3,34,2.5)]; [stick((x,y+1.25,9.1),(x,y+2.5,9.9),.04,tr) for y in np.arange(-3,34,2.5)]; stick((x,-4,9.1),(x,34,9.1),.06,tr)
        em=emitmat('hb',(1.,.96,.88),26); 
        for x in(-15,-9,-3,3,9,15):
            for y in(3,10,17,24,31): cube('hb',(x,y,8.9),(1.15,.55,.07),em); (light('AREA',(x,y,8.8),210,(1.,.95,.86),1.1) if (y//7)%2==0 or abs(x)<4 else None)
        ln=mat('ln',(.85,.85,.82),.35); b=bmesh.new(); [box(b,(x,y,.003),(sx,sy,.006)) for x,y,sx,sy in((0,8.5,28.6,.06),(0,23.7,28.6,.06),(-14.3,16.1,.06,15.2),(14.3,16.1,.06,15.2),(0,16.1,.06,15.2))]; obj('ln',b,[ln]); q=bpy.data.curves.new('ci','CURVE'); q.dimensions='3D'; q.bevel_depth=.03; s_=q.splines.new('POLY'); s_.points.add(63); [setattr(s_.points[i],'co',(1.83*math.cos(i/64*6.283),16.1+1.83*math.sin(i/64*6.283),-.02,1)) for i in range(64)]; s_.use_cyclic_u=True; q.materials.append(ln); link(bpy.data.objects.new('ci',q))
        gl=mat('bbd',(.8,.85,.88),.1); rm=mat('rim',(.75,.12,.02),.4)
        for s in(-1,1):
            cube('bb',(s*13.1,16.1,3.5),(.05,1.8,1.07),gl); [cube('bbs',(s*13.06,16.1,3.35+d),(.05,.6,.04),rm) for d in(-.22,.22)]; stick((s*14.8,16.1,0),(s*14.8,16.1,3.4),.12,tr); stick((s*14.8,16.1,3.4),(s*13.1,16.1,3.5),.08,tr); q=bpy.data.curves.new('rg','CURVE'); q.dimensions='3D'; q.bevel_depth=.012; s_=q.splines.new('POLY'); s_.points.add(31); [setattr(s_.points[i],'co',(s*12.72+.23*math.cos(i/32*6.283),16.1+.23*math.sin(i/32*6.283),3.05,1)) for i in range(32)]; s_.use_cyclic_u=True; q.materials.append(rm); link(bpy.data.objects.new('rg',q)); [wire((s*12.72+.23*math.cos(a),16.1+.23*math.sin(a),3.05),(s*12.72+.14*math.cos(a+.3),16.1+.14*math.sin(a+.3),2.62),.0,ln,.004,3) for a in np.arange(0,6.28,.52)]
        al=tex('laminate_floor_02',.8,1,(.62,.40,.24)); dk=mat('dkb',(.05,.05,.055),.7); bleach(-16,16,26.4,.35,8,.78,.40,al,dk); C=crowdkit(n,12,5,.95); seat(C,[(x,26.4+i*.78,.35+i*.40,0) for i in range(8) for x in np.arange(-15.6,15.6,.56) if r.random()<.95],4)
        bleach(-12,12,4.6,.40,4,-.78,.40,al,dk); seat(C,[(x+(i%2)*.28,4.6-i*.78,.40+i*.40,math.pi) for i in range(0,3) for x in np.arange(-9,9,.57) if r.random()<.93],8)
        T_=(.55,.52,.5); near(n,[('Male_Adult_17','m_idle_neutral_01',(-1.05,1.42,1.62),178,.9,T_,up(.2,150)),('Female_Adult_12','f_cheer_01',(.72,1.40,1.62),184,1.7,(.7,.6,.5)),('Male_Adult_12','m_idle_neutral_01',(1.52,1.44,1.62),176,2.6,(.5,.5,.55),up(.6,150)),('Female_Adult_15','f_claphands_01',(-1.85,1.42,1.62),182,.4,(.6,.6,.7))])
        for i in range(10): tm=i%2; person(('Male_Adult_16','Male_Adult_09')[tm],('m_run_fast_01','m_run_neutral_01')[i%2],(r.uniform(-9,6),r.uniform(10.,22.),0),math.radians(r.uniform(75,105)),n,r.random(),tint=(1.3,1.3,1.25) if tm else (.5,.12,.10))
        volume((0,16,5),(42,38,10),.0016,(1,.98,.95),.4); c=cam(26,2.2); camrun(c,n,lambda t,u:(-.12+.05*t,-.55+.09*t,2.95),lambda t,u:(.3,18,4.3),lambda t,u:3.4,(.050,.018),3.2)
    if shot=='k3': # the lot, empty
        common.S.view_settings.exposure=.55; night(.75,(.10,.07,.045),(.006,.012,.028)); mats(); a=bmesh.new(); box(a,(0,40,-.05),(120,130,.1)); obj('lot',a,[asphalt()]); pm=mat('stall',(.62,.62,.58),.75); t_=pm.node_tree; q=M(t_); cc=nd(t_,'TexCoord').outputs['Object']; t_.links.new(q.ss(q.noise(cc,4.,8,.7),.40,.55),P(pm).inputs['Alpha']); b=bmesh.new()
        for y in(9,27,45): 
            for i in range(-18,19): box(b,(i*2.75,y,.004),(.10,10.8,.006))
            box(b,(0,y,.004),(99,.10,.006))
        obj('stalls',b,[pm]); st=MT['conc']; [setattr(cube('stop',(i*2.75+1.375+r.gauss(0,.03),27+s*.80+r.gauss(0,.03),.065),(1.8,.15,.13),st,bev=.03),'rotation_euler',(0,0,r.gauss(0,.02) if r.random()<.85 else r.uniform(-.25,.25))) for i in range(-16,16) for s in(-1,1) if r.random()<.88]
        # one lamp
        g=grime(mat('galv',(.20,.20,.21),.45,.8),.15,9); LX,LY=1.4,27.; pedestal(LX,LY); stick((LX,LY,.8),(LX,LY,8.6),.075,g,12); stick((LX,LY,8.42),(LX-.85,LY,8.70),.050,g); stick((LX,LY,8.60),(LX,LY,8.66),.095,g,12); ul_=light('POINT',(LX-.45,LY-.5,8.25),9,(.80,.90,1.),.1); cube('hd',(LX-1.15,LY,8.68),(.75,.36,.16),g,bev=.03); cube('ln',(LX-1.15,LY,8.595),(.55,.26,.02),emitmat('lk',(.80,.90,1.),75)); l=light('SPOT',(LX-1.15,LY,8.55),5200,(.80,.90,1.),.16); l.data.spot_size=math.radians(136); l.data.spot_blend=.6
        for f in range(1,n+1): l.data.energy=5200*(1-.10*max(0,noise.noise(Vector((f*.55,0,0))))); l.data.keyframe_insert('energy',frame=f)
        # low plain buildings a long way back
        wl=tex('white_stucco',.4,1,(.50,.47,.42)); dg=mat('dg',(.012,.014,.018),.08); wn=bmesh.new(); bb=bmesh.new(); ft=bmesh.new(); fr=bmesh.new()
        for x,y,w,h in((-31,82,40,5.2),(6,88,30,6.4),(41,84,42,5.)): box(bb,(x,y,h/2),(w,14,h)); box(ft,(x,y,h+.1),(w+.8,14.8,.45)); [box(wn,(x-w/2+1.6+i*2.4,y-7.02,2.1),(1.7,.06,1.5)) for i in range(int(w/2.4))]; [box(fr,(x-w/2+.4+i*2.4,y-7.1,h/2),(.22,.25,h)) for i in range(int(w/2.4)+1)]; school_front(x,y,w,h,r)
        obj('b',bb,[wl]); obj('t',ft,[MT['trim']]); obj('w',wn,[dg]); obj('f',fr,[wl]); [cube('dl',(x,y,3.),(.3,.1,.14),emitmat('dl%d'%x,c_,st_)) for x,y,c_,st_ in((-19,74.9,(.80,.95,.86),5),(33,76.9,(1.,.66,.34),22))]; [setattr(light('POINT',(x,y,2.8),w_,c_,.1),'name','d') for x,y,w_,c_ in((-19,74.,34,(.78,.95,.84)),(33,76.,170,(1.,.62,.30)))]
        fc=mat('fence',(.20,.21,.22),.5,.7); [stick((x,64,0),(x,64,2.),.03,fc,6) for x in np.arange(-48,49,3)]; [stick((-48,64,z),(48,64,z),.022,fc,6) for z in(.1,2.)]; [wire((x,64,.1),(x+2.,64,2.),0,fc,.003,1) for x in np.arange(-48,46,.28)]; [wire((x+2.,64,.1),(x,64,2.),0,fc,.003,1) for x in np.arange(-48,46,.28)]
        tr=template('island_tree_01',7.2,2,ph=True,keep=TREE); darken_all([m for x in tr[0] for m in x[3]],(.8,.75,.6)); [put_(tr,(x,y,0),x,s) for x,y,s in((-17,67,1.),(21,68,1.2),(-36,66,1.1),(41,66,.9))]
        litter(26,4,(3,30)); volume((0,40,8),(130,130,16),.010,(1,.98,.96),.55); mt=emitmat('moth',(.8,.9,1.),6)
        c=cam(28,4.); camrun(c,n,lambda t,u:(-1.6+.02*t,5.+.34*t,1.32),lambda t,u:(.55,27,3.0),lambda t,u:21-.3*t,(.006,.002),.7)
    if shot=='k5': # the same hands, the same count, on a training dummy
        common.S.view_settings.exposure=.0; world((.75,.85,1.),.35); vf=tex('concrete_floor_worn_001',.5,.45,(1.05,1.05,1.0),.2); cube('fl',(0,8,-.05),(14,20,.1),vf); w1=mat('cw',(.62,.62,.58),.8); w2=mat('cw2',(.16,.30,.33),.7); cube('wb',(0,13,1.5),(14,.2,3.2),w1); cube('dado',(0,12.88,.5),(14,.1,1.),w2); cube('wl',(-6.5,8,1.5),(.2,20,3.2),w1); [cube('ce',(0,8,3.05),(14,20,.1),mat('ce',(.75,.75,.72),.9))]
        win=emitmat('win',(.80,.90,1.),7.); fr_=mat('wf',(.30,.31,.32),.5); [cube('win',(6.4,y,1.75),(.05,2.2,1.6),win) for y in(3.,6.,9.,12.)]; [light('AREA',(6.2,y,1.75),120,(.86,.93,1.),1.8,(0,math.radians(90),0)) for y in(4.,8.)]
        em=emitmat('tl',(1.,.98,.94),9); [cube('tl',(x,y,2.98),(1.2,.6,.04),em) for x in(-3.6,0,3.6) for y in(3,6,9,12)]; [light('AREA',(x,6,2.9),70,(1.,.97,.92),1.5) for x in(-2.5,2.5)]
        board=mat('bd',(.86,.87,.86),.25); cube('bd',(-.6,12.86,1.75),(3.8,.06,1.25),board); cube('bdf',(-.6,12.9,1.75),(3.95,.05,1.4),fr_); ch=template('SchoolChair_01',None,0,ph=True); [put_(ch,(x,y,0),a) for x,y,a in((-3.2,11.6,.2),(-2.3,11.8,-.1),(3.2,11.5,.1),(4.1,11.4,.4),(2.3,11.9,0))]; sk=mat('skel',(.72,.68,.58),.5)
        mt=mat('mat',(.03,.11,.26),.65); P_=[(.62,5.30),(-3.21,8.0),(2.29,8.3),(-.31,9.6)]; mk=template('manik',.80,1,rnd and 0,None,(),0) if 0 else None
        T=template('manik',None,0); big=max(T[1]); ax=[i for i in range(3) if abs(T[1][i]-big)<1e-4][0]; print('NOTE manik',[round(v,2) for v in T[1]],ax); sm=mat('dsk',(.66,.42,.31),.55); bl=mat('dbl',(.05,.16,.40),.5); wh=mat('dwh',(.7,.7,.68),.5)
        def dummy(x,y,yaw):
            e,L=put_(T,(x,y,.06),0); k=.80/big; e.scale=(k,)*3; e.rotation_mode='XYZ'; return e,L
        DM=[]
        for i,(x,y) in enumerate(P_):
            cube('mat',(x-.05,y+.12,.02),(1.9,1.25,.05),mt,bev=.012); e,L=dummy(x-.18,y,0); DM.append((e,L))
            for o in L: o.data=o.data.copy() if i==0 else DM[0][1][L.index(o)].data
        m,t,q,o=newmat('dummy'); pr=nd(t,'BsdfPrincipled',{'Roughness':.5}); g=nd(t,'TexCoord').outputs['Generated']; s=nd(t,'SeparateXYZ',[g]); h=s.outputs[2]; neck=q.ss(h,.735,.745); t.links.new(q.mix(neck,q.mix(q.ss(h,.02,.03),(.03,.03,.035),(.05,.17,.42)),(.70,.46,.34)),pr.inputs['Base Color']); t.links.new(pr.outputs[0],o.inputs[0])
        for _,L in DM[:1]:
            for ob in L: ob.data.materials.clear(); ob.data.materials.append(m)
        # stands up as modelled (head at +Z): lay it on its back, head toward -X
        for e,_ in DM: e.rotation_euler=(math.radians(-90),0,math.radians(90)); e.location.z=float(os.environ.get('MZ','.16'))
        a=people(n,[('Female_Adult_09','m_idle_neutral_01',(.08,5.72,.045),0,0,dict(fn=pump(),tint=(1.,1.,1.))),('Male_Adult_17','m_idle_neutral_01',(-3.75,8.42,.045),0,0,dict(fn=pump(t0=.09))),('Female_Adult_08','m_idle_neutral_01',(1.75,8.72,.045),0,0,dict(fn=pump(t0=-.06))),('Male_Adult_12','m_idle_neutral_01',(-.85,10.02,.045),0,0,dict(fn=pump(t0=.04))),('Female_Adult_01','f_idle_neutral_01',(-1.5,11.2,0),10,2.,{}),('Male_Adult_04','m_idle_neutral_03',(1.7,10.9,0),-20,3.,{}),('Business_Female_02','f_idle_look_around_01',(3.5,10.6,0),-35,1.,{})])
        [settle(q,.042) for q in a[:4]]; bpy.context.view_layer.update(); [print('NOTE hand',[round(v,2) for v in q[0].matrix_world@q[0].pose.bones[b].head]) for q in a[:2] for b in('Bip01 L Hand','Bip01 R Hand','Bip01 L Calf')]
        c=cam(45,2.2); camrun(c,n,lambda t,u:(-1.15+.03*t,3.55,.62+.02*t),lambda t,u:(.04,5.30,.42+.02*t),lambda t,u:2.1,(.012,.006),1.4)
    return n
