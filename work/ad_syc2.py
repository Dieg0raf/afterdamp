# Sycamore Drive: every other shot on the street (invented characters)
from ad_syc import *
from ad_china import flick
from ad_old import skydusk
import common
BPM=110; BR=tuple(float(v) for v in os.environ.get('BR','0,0,0').split(','))
def cup(side='R',up=38,fore=128,yaw=24):
    "hand brought up to the mouth, elbow low; other hand shields the flame"
    def fn(t,X,I,h):
        for s,k in(('R',1),('L',-1)):
            turn(X,I,ARM(s),rot((0,0,1),math.radians(yaw*k))@rot((1,0,0),-math.radians(up))); turn(X,I,(f'Bip01 {s} Forearm',f'Bip01 {s} Hand',f'Bip01 {s} Finger'),rot((0,0,1),math.radians(yaw*1.5*k))@rot((1,0,0),-math.radians(fore-up)))
        turn(X,I,('Bip01 Head',),rot((1,0,0),math.radians(16))); return X,h
    return fn
def pump(lean=60,arm=38,z=.02,amp=.045,t0=0.):
    "chest compressions from the knees: straight arms, weight dropping from the hips, 110 a minute"
    def fn(t,X,I,h):
        c=max(0,math.sin((t-t0)*BPM/60*2*math.pi))**.8
        for s in('L','R'):
            turn(X,I,(f'Bip01 {s} Thigh',),rot((1,0,0),0)); 
        N,J,R0,_,_=clip('m_idle_neutral_01'); 
        for n_,i in I.items():
            if n_ in J: X[i]=R0[0][J[n_]]
        for s,k in(('L',1),('R',-1)):
            turn(X,I,(f'Bip01 {s} Thigh',),rot((0,1,0),math.radians(10*k))@rot((1,0,0),-math.radians(8))); turn(X,I,(f'Bip01 {s} Calf',f'Bip01 {s} Foot',f'Bip01 {s} Toe'),rot((1,0,0),math.radians(97))); turn(X,I,(f'Bip01 {s} Foot',f'Bip01 {s} Toe'),rot((1,0,0),math.radians(38)))
        turn(X,I,UP,rot((1,0,0),math.radians(lean+4*c)))
        for s,k in(('L',1),('R',-1)): turn(X,I,ARM(s),rot((0,1,0),math.radians(21*k))@rot((1,0,0),-math.radians(lean+arm-34-3*c))); turn(X,I,(f'Bip01 {s} Hand',f'Bip01 {s} Finger'),rot((0,0,1),math.radians(-16*k))@rot((1,0,0),-math.radians(58)))
        h=np.array([h[0]*0,h[1]*0,.47+z-amp*.6*c]); return X,h
    return fn
def settle(q,z=0.):
    "drop a kneeling actor by one fixed amount so the knees rest on the ground"
    a,ms=q; common.S.frame_set(1); bpy.context.view_layer.update(); d=lowest(a,ms)-z; a.location.z-=d; bpy.context.view_layer.update(); print('NOTE settle',round(d,3)); return d
def slump(deg):
    def fn(t,X,I,h): turn(X,I,UP,rot((1,0,0),math.radians(deg))); return X,h
    return fn
def lie(back=True,arms=20):
    "someone on their back"
    f=topple(-9,.5,-88 if back else 88,arms=arms,knees=10); return f
def casing(pts,n,fr0=1):
    b=mat('brass',(.55,.36,.12),.28,1.); o=[]
    for i,(x,y,a) in enumerate(pts):
        e=stick((0,-.0095,0),(0,.0095,0),.0049,b,20,'case'); e.rotation_mode='XYZ'; e.location=(x,y,.0275); e.rotation_euler=(math.pi/2,0,a); [setattr(p,'use_smooth',False) for p in e.data.polygons]; r=stick((0,-.0098,0),(0,-.0085,0),.0051,b,20,'rim'); r.parent=e; r.location=(0,0,-.0093); r.rotation_euler=(0,0,0); o.append(e)
        if i<3:
            for f in range(1,n+1): t=(f-1)/FPS; u=1-math.exp(-t*2.2-i*.4); e.location=(x+.10*(1-u)*(1 if i%2 else -1),y+.05*(1-u),.0275); e.rotation_euler=(math.pi/2,u*9+i,a+.5*(1-u)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
    return o
def parked(L): [car(c_,loc,math.radians(yw),pt) for c_,loc,yw,pt in L]
STD=[('car83',(4.35,8.0,0),90,(.10,.105,.11)),('car80b',(4.4,17.0,0),90,(.13,.135,.13)),('car86',(4.35,25.5,0),90,(.16,.10,.06)),('wagon80',(-4.4,12.5,0),-90,(.03,.05,.08)),('car86',(-4.35,20.4,0),-90,(.14,.012,.012)),('car10',(-4.4,36,0),-90,(.45,.45,.46)),('car88',(4.4,46,0),90,(.02,.02,.022))]
def lamps(e=7200): cobra(6.9,33,1,(1.,.60,.26),e); cobra(-6.9,62,-1,(1.,.60,.26),e); cobra(6.9,92,1,(1.,.60,.26),e)
def build(shot,spp,WH):
    n=dict(s1=132,s2=84,s4=48,s5=108,s6=132,k4=72,f0=60,y1=192,y2=96)[shot]
    common.init(spp,*WH,exposure=.75,bloom=.5,bthr=1.2); vol_settings(1.,64)
    if shot=='s1': # a car with its lights off, rolling at walking pace
        night(); street(); clutter(); litter(); lamps(); cobra(-6.9,1,-1,(.72,.86,1.),700); parked(STD)
        e,_=car('car80',(1.7,58,0.02),math.radians(-90),(.012,.012,.014))
        for f in(1,n): e.location=(-1.55,41.-(f-1)/FPS*3.3,.02); e.keyframe_insert('location',frame=f)
        lin(e); c=cam(70,2.4); camrun(c,n,lambda t,u:(-2.7+.05*t,1.0,.52),lambda t,u:(-.9+.02*t,30,1.05),lambda t,u:lerp(38,24,u),(.012,.004),1.6)
    if shot=='s2': # two adults outside, one shields a lighter
        night(.9); street(); clutter(); litter(); lamps(); cobra(-6.9,9,-1,(1.,.62,.28),3600); parked(STD[1:])
        a,ms=person('Male_Adult_20','m_idle_neutral_01',(3.05,5.9,.02),math.radians(-118),n,1.,tint=(.6,.6,.6),fn=cup()); person('Female_Adult_07','f_idle_look_around_01',(2.2,6.7,.02),math.radians(128),n,2.,tint=(.5,.48,.48)); person('Male_Adult_12','m_idle_neutral_03',(1.35,7.6,.02),math.radians(-160),n,3.,tint=(.4,.4,.4))
        tip=link(bpy.data.objects.new('tip',None)); g=rest('Male_Adult_20','Bip01 R Hand'); tip.location=g+Vector((0,-.02,-.10)); bpy.context.view_layer.update(); wear(a,'Male_Adult_20','Bip01 R Hand',tip,Matrix()); fo=scatter('lf',[(0,0,0,(.006,.006,.017)),(0,0,.016,(.003,.003,.012))],emitmat('lf',(1.,.58,.20),30),sub=2); l=light('POINT',(0,0,0),1.,(1.,.55,.22),.02)
        for f in range(1,n+1):
            common.S.frame_set(f); p=tip.matrix_world.translation; on=f>22; fo.location=p; l.location=p+Vector((0,0,.02)); l.data.energy=(1.1*(1+.4*noise.noise(Vector((f*.5,2,0)))) if on else 0.); fo.scale=(1,1,1.) if on else (.001,)*3; [o.keyframe_insert('location',frame=f) for o in(fo,l)]; fo.keyframe_insert('scale',frame=f); l.data.keyframe_insert('energy',frame=f)
        common.S.frame_set(1); c=cam(50,1.8); camrun(c,n,lambda t,u:(3.7-.04*t,3.0,1.58),lambda t,u:(2.35,7,1.45),lambda t,u:3.3,(.02,.006),1.4)
    if shot=='s4': # feet, from the ground
        night(); street(); clutter(); litter(160); lamps(9000); parked(STD[1:])
        people(n,[('Male_Adult_12','m_run_fast_01',(-.5,9.0,.02),-6,.1,dict(tint=(.5,.5,.5))),('Female_Adult_11','f_run_fast_01',(1.15,11.4,.02),5,.3,dict(tint=(.5,.5,.5))),('Male_Adult_04','m_run_fast_01',(.3,14.6,.02),2,.4,dict(tint=(.4,.4,.4))),('Male_Adult_09','m_run_neutral_01',(-2.0,15.0,.02),-3,.2,dict(tint=(.5,.5,.5)))])
        c=cam(24,2.8); camrun(c,n,lambda t,u:(1.0,2.2,.16),lambda t,u:(.55,12,.62),lambda t,u:4.6,(.030,.014),2.6)
    if shot=='s5': # what is left: brass on the road, someone down in the background
        night(); street(); clutter(); litter(); lamps(); cobra(-6.9,6,-1,(1.,.60,.26),3800); parked(STD[1:])
        a=people(n,[('Male_Adult_20','m_idle_neutral_01',(1.5,7.4,.02),64,0,dict(fn=chain(topple(-9,.5,87,spin=0,arms=70,thick=.10),slump(9)),tint=(.8,.8,.8)))]); ground_fix(*a[0],n,.02,step=n-1)
        casing([(1.92,1.02,.6),(1.80,1.10,2.2),(1.99,1.17,1.2),(1.87,1.24,2.9),(2.06,1.31,.3),(1.73,1.36,1.7),(1.95,1.45,2.4)],n); l=light('AREA',(1.2,2.3,.7),4.5,(1.,.62,.30),.25); aim(l,(1.9,1.1,0))
        c=cam(60,2.2); camrun(c,n,lambda t,u:(1.93,.56,.085),lambda t,u:(1.75,3.2,.12),lambda t,u:lerp(.60,2.6,ease((t-1.9)/1.4)),(.001,.001),.9)
    if shot=='s6': # the same street, nobody on it
        night(); street(haze=.008); clutter(); litter(); lamps(8000); cobra(-6.9,8,-1,(1.,.60,.26),5600); parked(STD)
        c=cam(32,5.6); camrun(c,n,lambda t,u:(-1.2,-3.2+.22*t,4.3),lambda t,u:(.3,26,1.2),lambda t,u:26,(.01,.003),.8)
    if shot=='k4': # hands on a chest, an unnamed street
        night(.8); street(); clutter(); lamps(); cobra(-6.9,5.4,-1,(1.,.60,.26),4200); parked(STD[1:]); r_=light('AREA',(-3.4,7.6,1.4),70,(.55,.70,1.),1.2); aim(r_,(.2,5,.4))
        a=people(n,[('Male_Adult_09','m_idle_neutral_01',(1.23,5.30,.02),90,0,dict(fn=lie(),tint=(.35,.35,.35))),('Female_Adult_09','m_idle_neutral_01',(.08,5.72,.02),0,0,dict(fn=pump(),tint=(.5,.5,.52)))]); import ad_hair; ad_hair.HOW[a[0][0].name]=dict(s='combed',L=.062,lift=.008,mess=.42,clump=.72,frizz=.03); [ground_fix(*q,n,.02,step=n-1) for q in a[:1]]; settle(a[1],.062)
        bpy.context.view_layer.update()
        for q,b in((a[0],'Bip01 Spine2'),(a[0],'Bip01 Head'),(a[1],'Bip01 L Hand'),(a[1],'Bip01 R Hand'),(a[1],'Bip01 Head'),(a[1],'Bip01 L Calf')): print('NOTE',b,[round(v,2) for v in (q[0].matrix_world@q[0].pose.bones[b].head)])
        c=cam(45,1.9); camrun(c,n,lambda t,u:(-1.15+.03*t,3.55,.62),lambda t,u:(.04,5.30,.42),lambda t,u:2.1,(.022,.010),2.)
    if shot=='f0': # the road opens
        from ad_fall import strata,roadpiece
        night(); street(road=False); clutter(); lamps(); cobra(-6.9,5,-1,(1.,.60,.26),5200); parked(STD); pr=asphalt(); sm_=strata(); r=random.Random(4)
        ys=np.linspace(-20,110,1700); jx=.10+.28*fbm(ys,ys*0,5.,6,3,.62)+.05*np.sign(np.sin(ys*3.1)); xs=[None]
        for s in(-1,1):
            X=[jx,jx+s*.03,jx+s*.9,np.full_like(ys,s*2.6),np.full_like(ys,s*5.5)]; Zt=[-.02,.02,.02,.02,.0]; DZ=(-9.,-6.6,-4.9,-3.7,-2.8,-2.1,-1.55,-1.1,-.75,-.46,-.24,-.13); V=[np.stack([jx+s*(.05+.085*-z_*(.6+.5*fbm(ys,ys*0+z_*3,1.6,5,21+s,.6))+.09*fbm(ys,ys*0+z_*5,.42,4,33+s,.6)*(z_<-.2)),ys+.05*fbm(ys,ys*0+z_*4,.8,3,40),z_+.10*fbm(ys,ys*0+z_*2,.9,4,50+s)*(z_<-.2)],-1) for z_ in DZ]+[np.stack([x,ys,np.full_like(ys,z)],-1) for x,z in zip(X,Zt)]
            k=len(V); m=len(ys); V=np.concatenate(V); i=np.arange(k-1)[:,None]*m+np.arange(m-1)[None]; F=np.stack([i,i+1,i+m+1,i+m],-1).reshape(-1,4); F=F if s<0 else F[:,::-1]; o=npmesh('half',V,F,pr,None,(0,0,0),False); o.data.materials.append(sm_); mi=np.zeros(len(F),np.int32); mi[:11*(m-1)]=1; o.data.polygons.foreach_set('material_index',mi); w=np.arange(len(V))//m
            o.shape_key_add(name='Basis'); sk=o.shape_key_add(name='open'); W=V.copy(); env=np.clip((40-V[:,1])/30,0,1)**1.3; W[:,0]+=s*env*.95*np.clip((5.5-np.abs(V[:,0]))/3.2,0,1); W[:,2]-=env*.55*np.exp(-np.abs(V[:,0]-np.tile(jx,k))/1.1); sk.data.foreach_set('co',W.astype(np.float32).ravel())
            for f in range(1,n+1): t=(f-1)/FPS; sk.value=ease(max(0,t-.35)/2.6)**1.6+(.04*max(0,noise.noise(Vector((f*.9,0,0)))) if t>.3 else 0); sk.keyframe_insert('value',frame=f)
        for i in range(9): l=light('POINT',(jx[int((i*3.2+20)/130*1700)],i*3.2,-6.4),1,(1.,.42,.15),.5); [setattr(l.data,'energy',38*ease(max(0,(f-1)/FPS-.4)/2.)) or l.data.keyframe_insert('energy',frame=f) for f in range(1,n+1,4)]
        cube('below',(.2,30,-9.5),(14,110,.02),mat('below',(.004,.003,.003),1.)); volume((0,12,.6),(5,34,2.4),.012,(1,.92,.84),.5); rp=roadpiece(); from ad_fall import slab
        for i in range(26): y=r.uniform(2.2,16); s=r.uniform(.10,.42); o=slab(r,s,.12,[rp,sm_],i+50); x=float(np.interp(y,ys,jx))+r.uniform(-.3,.3); t0=r.uniform(.45,1.8); [setattr(o,'location',(x,y,.0-4.9*max(0,(f-1)/FPS-t0)**2)) or setattr(o,'rotation_euler',(1.6*max(0,(f-1)/FPS-t0)*r.choice((-1,1)),.8*max(0,(f-1)/FPS-t0),0)) or o.keyframe_insert('location',frame=f) or o.keyframe_insert('rotation_euler',frame=f) for f in range(1,n+1,2)]
        c=cam(26,4.); camrun(c,n,lambda t,u:(.25,-.6+.25*t,1.25-.10*t),lambda t,u:(.15,9,lerp(.55,-.25,ease(u))),lambda t,u:5.,(.035+.0,.016),3.2)
    if shot in('y1','y2'): # Sycamore Sunrise
        common.S.view_settings.exposure=.15; sun=Vector((-.16,1.,.085)).normalized(); skydusk((.10,.16,.30),(.50,.36,.30),(1.25,.62,.26),.9,4.2,.45); sunlamp(sun,5.2,(1.,.62,.32),.02); street(haze=0); clutter(); litter(); cobra(6.9,33,1,(1.,.6,.3),0,False); cobra(-6.9,62,-1,(1.,.6,.3),0,False); parked(STD[:-1]); volume((0,45,7),(70,190,14),.011,(1,.93,.86),.72); sundisc(sun,900,9,28,(1.,.72,.42))
        if shot=='y1':
            person('Female_Adult_09','f_walk_neutral_01',(.9,8.4,.02),math.radians(180),n,.2,tint=(.8,.8,.82)); c=cam(42,3.4); camrun(c,n,lambda t,u:(1.75-.05*t,2.2+.62*t,1.28),lambda t,u:(-.35,30,lerp(1.9,2.6,u)),lambda t,u:6.8+.45*t,(.018,.005),1.1)
        else:
            # Lange's metalmark: cut from a public-domain US Fish & Wildlife photograph
            m,t,q,o=newmat('bfly'); im=q.img(f'{R}/assets/langes.png',ext='CLIP'); uv=nd(t,'TexCoord').outputs['UV']; t.links.new(uv,im.inputs[0]); d=nd(t,'BsdfDiffuse',[im.outputs[0]]); tr=nd(t,'BsdfTranslucent',[im.outputs[0]]); mx=nd(t,'MixShader',[.40,d.outputs[0],tr.outputs[0]]); tp=nd(t,'BsdfTransparent'); ax=nd(t,'MixShader',[im.outputs[1],tp.outputs[0],mx.outputs[0]]); t.links.new(ax.outputs[0],o.inputs[0])
            b=bmesh.new(); w=.0235; vs=[b.verts.new((x*w/2,0,z*w)) for x,z in((-1,0),(1,0),(1,1),(-1,1))]; fc=b.faces.new(vs); ul=b.loops.layers.uv.new('UVMap'); [setattr(l[ul],'uv',c_) for l,c_ in zip(fc.loops,((0,0),(1,0),(1,1),(0,1)))]; B=obj('bfly',b,[m],(5.55,3.0,.1590))
            for f in range(1,n+1): tt_=(f-1)/FPS; B.rotation_euler=(math.radians(-4+1.4*noise.noise(Vector((tt_*2.2,0,0)))),math.radians(1.5*noise.noise(Vector((tt_*1.7,4,0)))),math.radians(10+3*noise.noise(Vector((tt_*1.3,9,0))))); B.scale=(1-.10*max(0,math.sin((tt_-2.2)*7))*(1 if 2.2<tt_<3.1 else 0),1,1); B.keyframe_insert('rotation_euler',frame=f); B.keyframe_insert('scale',frame=f)
            person('Female_Adult_09','f_walk_neutral_01',(1.6,6.4,.02),math.radians(180),n,.2,tint=(.8,.8,.82)); f_=light('AREA',(5.35,2.72,.36),.55,(1.,.86,.70),.16); aim(f_,(5.55,3.,.17)); rl=light('SPOT',(5.1,4.2,.75),14,(1.,.66,.34),.05); rl.data.spot_size=.5; aim(rl,(5.55,3.,.17))
            c=cam(90,5.); camrun(c,n,lambda t,u:(5.50+.0016*t,2.72,.186),lambda t,u:(5.543,3.0,.173),lambda t,u:.284,(.0005,.001),.9)
    return n
