# version 2: the invented night on Sycamore, then today. People only far away, in haze or against the light.
from ad_school import *
from v_kit import Lamp,phone,dust,PH,part,lin
from v_edl import NEED
import v_kit as VK, ad_old as AO
def set_street(st=.42,haze=.013,lampe=5200,on=(33,62,92),wet=1.,first=0.,lit0=2):
    "Sycamore at night, darker than the first cut: pools of sodium light, black between them, wet road"
    night(st,(.17,.085,.036),(.005,.009,.020)); street(haze=0); clutter(); litter(y=(lit0,45))
    for y,s in((33,1),(62,-1),(92,1)): (cobra(6.9*s,y,s,(1.,.58,.24),lampe*(1.25 if y>40 else 1.)) if y in on else cobra(6.9*s,y,s,(1.,.58,.24),0,False))
    if first: cobra(-6.9,first,-1,(1.,.60,.26),2600)
    volume((0,55,6),(70,190,12),haze,(1,.96,.90),.6)
    for m in bpy.data.materials: # every lit window dimmer, so the lamps carry the picture
        if m.name.startswith('lit'):
            for x in m.node_tree.nodes:
                if x.type=='EMISSION': x.inputs[1].links and None
def wob(t,q,c,cell): # stones are lumps, not flat-sided tiles
    n=nd(t,'TexNoise',{'Vector':c,'Scale':cell*1.3,'Detail':4.,'Roughness':.6}).outputs[1]; return nd(t,'VectorMath',[c,nd(t,'VectorMath',[n,(.75/cell,.75/cell,.75/cell)],operation='MULTIPLY').outputs[0]]).outputs[0]
def gritmat():
    "loose road grit: dusty grey and tan stone, every piece its own tone"
    m,t,q,o=newmat('gritm'); g=nd(t,'NewGeometry'); k=g.outputs['Random Per Island']; n=q.noise(g.outputs['Position'],900.,5,.7); c=q.mix(k,(.15,.14,.125),(.40,.36,.30)); c=q.mix(q.mul(q.ss(n,.45,.65),.6),c,(.10,.09,.08)); p=nd(t,'BsdfPrincipled',{'Base Color':c,'Roughness':.85}); b=nd(t,'Bump',{'Strength':.7,'Distance':.0006,'Height':n}); t.links.new(b.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o.inputs[0]); return m
def nearroad(y0=.4,y1=6.,x0=-3.,x1=3.,seed=3,big=.0052,cnt=5200,lv=26,skip=lambda x,y,q:False,cell=118.,amt=1.):
    "the strip of road by the lens, which is the part in focus: aggregate, hairline cracks, chipped paint, grit and a few leaves"
    r=random.Random(seed); m=bpy.data.objects['road'].data.materials[0]; t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; w=nd(t,'VectorMath',[c,nd(t,'VectorMath',[nd(t,'TexNoise',{'Vector':c,'Scale':2.2,'Detail':6.}).outputs[1],(.22,.22,.0)],operation='MULTIPLY').outputs[0]]).outputs[0]
    v=nd(t,'TexVoronoi',{'Vector':wob(t,q,c,cell),'Scale':cell}); cr=nd(t,'SeparateColor',[v.outputs['Color']]).outputs[0]; e=nd(t,'TexVoronoi',{'Vector':w,'Scale':.85},feature='DISTANCE_TO_EDGE').outputs[0]; ck=q.mul(q.ss(e,.011,.002),q.ss(q.noise(c,.9,4,.6),.45,.60)); st=q.add(1.-.5*amt,q.mul(cr,.95*amt)); k=q.mul(st,q.sub(1.,q.mul(ck,.85))); b=p.inputs['Base Color'].links[0].from_socket; t.links.new(q.mix(1.,b,nd(t,'CombineColor',[k,k,q.mul(k,.97)]).outputs[0],'MULTIPLY'),p.inputs['Base Color'])
    n0=p.inputs['Normal'].links[0].from_socket; h=q.sub(q.mul(q.sub(1.,q.ss(v.outputs[0],.0,.75)),q.add(.35,cr)),q.mul(ck,2.2)); bp=nd(t,'Bump',{'Strength':.85,'Distance':.0032*118./cell,'Height':h}); t.links.new(n0,bp.inputs['Normal']); t.links.new(bp.outputs[0],p.inputs['Normal'])
    lm=bpy.data.objects['line'].data.materials[0]; t=lm.node_tree; q=M(t); p=P(lm); c=nd(t,'TexCoord').outputs['Object']; a=p.inputs['Alpha'].links[0].from_socket; v=nd(t,'TexVoronoi',{'Vector':wob(t,q,c,cell),'Scale':cell}); cr=nd(t,'SeparateColor',[v.outputs['Color']]).outputs[0]; ch=q.ss(q.add(q.mul(q.noise(c,7.*(cell/118.)**.7,8,.75),1.-.25*amt),q.mul(cr,.25*amt)),.40,.56); t.links.new(q.mul(a,q.add(.12,q.mul(ch,.88))),p.inputs['Alpha']); b=p.inputs['Base Color'].links[0].from_socket; t.links.new(q.mix(q.add(.25,q.mul(q.ss(q.noise(c,3.1,7,.7),.35,.65),.55)),b,(.105,.085,.055)),p.inputs['Base Color']); bp=nd(t,'Bump',{'Strength':.7,'Distance':.0022*118./cell,'Height':q.sub(1.,v.outputs[0])}); t.links.new(bp.outputs[0],p.inputs['Normal'])
    z=lambda x:.02*(1-abs(x)/5.5); chunks('gritn',[(x,y,z(x)+q_*.18,(q_,q_*r.uniform(.6,1),q_*r.uniform(.4,.7))) for x,y,q_ in[(r.uniform(x0,x1),r.uniform(y0,y1),.0007+r.random()**5*big) for _ in range(cnt)] if not skip(x,y,q_)],gritmat(),6,smooth=True,worn=.35)
    lf=mat('leafn',(.085,.050,.022),.85); lb=bmesh.new()
    for _ in range(lv):
        x,y,a,L=r.uniform(x0,x1),r.uniform(y0+.7,y1),r.uniform(0,6.28),r.uniform(.025,.050); G=[]; cu=r.uniform(.15,.6); sd=r.random()*9
        for i in range(9):
            u=i/8; w_=L*.34*math.sin(math.pi*min(1.,u*1.04)**.8)+.0004; G.append([lb.verts.new((x+math.cos(a)*L*(u-.5)-math.sin(a)*w_*s_,y+math.sin(a)*L*(u-.5)+math.cos(a)*w_*s_,z(x)+.0025+L*cu*(.55*abs(s_)*w_/(L*.34)*.55+.35*(u-.45)**2)+.0015*math.sin(u*9+sd))) for s_ in(-1,-.5,0,.5,1)])
        [lb.faces.new((A[j],A[j+1],B[j+1],B[j])) for A,B in zip(G,G[1:]) for j in range(4)]
    lo=obj('leavesn',lb,[lf]); [setattr(f,'use_smooth',True) for f in lo.data.polygons]
def overhead(y0=-8.,y1=24.,st=1.):
    "what the windscreens and bonnets mirror: dull orange cloud seen through branches. only reflections see it"
    m,t,q,o=newmat('overhead'); c=nd(t,'TexCoord').outputs['Object']; n=q.noise(c,.55,9,.68); w=q.noise(c,1.4,9,.62); yy=nd(t,'SeparateXYZ',[c]).outputs[1]; ed=q.ss(q.add(yy,q.mul(q.sub(w,.5),5.)),1.2,2.6); k=q.mul(q.mul(q.ss(n,.34,.70,.18,.95),ed),.62); t.links.new(nd(t,'Emission',[(1.,.55,.26,1),q.mul(k,st)]).outputs[0],o.inputs[0]); b=bmesh.new(); vs=[b.verts.new(v) for v in((-10,y0,13.),(10,y0,13.),(10,y1,13.),(-10,y1,13.))]; b.faces.new(vs); o_=obj('overhead',b,[m]); o_.visible_camera=False; o_.visible_diffuse=False; o_.visible_volume_scatter=False; o_.visible_shadow=False; o_.visible_transmission=False; return o_
def brass(n,L,fr=0,seed=1):
    "spent 9 mm cases, turned on a lathe: rim, groove, thin mouth. they fall, bounce, spin and settle"
    prof=[(0.,.0),(.0030,.0),(.0047,.0002),(.00498,.0006),(.00498,.0012),(.0043,.0018),(.0043,.0024),(.00496,.0032),(.00490,.0120),(.00482,.0190),(.00482,.01915),(.00452,.01915),(.00452,.0060),(.0,.0058)]; b=bmesh.new(); nu=48; R_=[[b.verts.new((r*math.cos(i/nu*6.28319),r*math.sin(i/nu*6.28319),z-.0096)) for i in range(nu)] if r>0 else [b.verts.new((0,0,z-.0096))] for r,z in prof]
    for a,c in zip(R_,R_[1:]):
        for i in range(nu): j=(i+1)%nu; q=[a[i%len(a)],a[j%len(a)],c[j%len(c)],c[i%len(c)]]; q=list(dict.fromkeys(q)); (b.faces.new(q) if len(q)>2 else None)
    m=mat('brs',(.62,.40,.13),.22,1.); t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; z=nd(t,'SeparateXYZ',[c]).outputs[2]; nz=q.noise(c,420.,6,.7); so=q.mul(q.ss(z,.002,.0096),.75); t.links.new(q.mix(so,q.mix(q.ss(nz,.40,.66),(.66,.43,.15),(.36,.21,.07)),(.055,.040,.030)),p.inputs['Base Color']); t.links.new(q.add(.16,q.mul(q.add(nz,so),.28)),p.inputs['Roughness']); ins=q.ss(nd(t,'VectorMath',[nd(t,'TexCoord').outputs['Normal'],q.vm('MULTIPLY',c,(200.,200.,0.)) if hasattr(q,'vm') else nd(t,'VectorMath',[c,(200.,200.,0.)],operation='MULTIPLY').outputs[0]],operation='DOT_PRODUCT').outputs['Value'],-.02,-.2); b0=p.inputs['Base Color'].links[0].from_socket; t.links.new(q.mix(ins,b0,(.012,.009,.007)),p.inputs['Base Color']); r0=p.inputs['Roughness'].links[0].from_socket; t.links.new(q.add(r0,q.mul(ins,.45)),p.inputs['Roughness'])
    me=bpy.data.meshes.new('case'); b.normal_update(); b.to_mesh(me); b.free(); me.materials.append(m); [setattr(f,'use_smooth',True) for f in me.polygons]
    try: me.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    r=random.Random(seed); O=[]; g=9.81; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for k,(x,y,t0,ang) in enumerate(L):
        hit=[h for h in(common.S.ray_cast(dg,(x+a_,y+b_,.5),(0,0,-1)) for a_,b_ in((0,0),(.008*math.cos(ang),.008*math.sin(ang)),(-.008*math.cos(ang),-.008*math.sin(ang)),(.004*math.cos(ang),.004*math.sin(ang)),(-.004*math.cos(ang),-.004*math.sin(ang)))) if h[0] and h[1].z<.2]; GZ=sorted([h[1].z for h in hit] or [.02])[-min(2,max(1,len(hit)))]; print('NOTE road',round(GZ,4)) if k<2 else None
        o=link(bpy.data.objects.new('case',me)); o.rotation_mode='QUATERNION'; O.append(o); vx,vy=r.uniform(-.30,.10),r.uniform(-.12,.12); from mathutils import Quaternion
        # solve backwards from where it ends: three bounces, then a short roll
        hs=[.42,.075,.016,.0035]; ts=[math.sqrt(2*hs[0]/g)]+[2*math.sqrt(2*h/g) for h in hs[1:]]; T=sum(ts); ax=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.4))).normalized(); qf=Quaternion((0,0,1),ang)@Quaternion((0,1,0),math.pi/2)
        for f in range(1,n+1):
            t=(f-1)/24-t0; tt=max(0.,t); z=0; q_=tt; done=False
            if q_<ts[0]: z=hs[0]-.5*g*q_*q_
            else:
                q_-=ts[0]
                for i in(1,2,3):
                    if q_<ts[i]: v=math.sqrt(2*g*hs[i]); z=v*q_-.5*g*q_*q_; break
                    q_-=ts[i]
                else: done=True
            roll=math.exp(-max(0,tt-T)*4.5); u=min(1.,tt/T); left=(1-u)*T+.10*roll*(1 if tt>=T else 1); o.location=(x-vx*left,y-vy*left,GZ+.0050+max(0,z)+(.0035*(1-u)));  spin=(1-u)**1.0*T*34; o.rotation_quaternion=qf@Quaternion(ax,spin)@Quaternion((0,0,1),-roll*2.2); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        lin(o)
    return O
def macroroad(x0,x1,y0,y1,z0,seed=4):
    "a hand's width of old asphalt, stone by stone: worn flat tops, black binder between, grit and a film of water in the gaps"
    st=.0007; X,Y=np.meshgrid(np.arange(x0,x1,st),np.arange(y0,y1,st)); rg=np.random.default_rng(seed); H=np.full(X.shape,-9.); I=np.zeros(X.shape)
    for cs,k,lo in((.0074,1.,.0),(.0043,.72,-.0005),(.0024,.42,-.0008)):
        u=(X-x0)/cs+2+.25*fbm(X,Y,.012,2,seed+1,.5); v=(Y-y0)/cs+2+.25*fbm(X,Y,.012,2,seed+2,.5); G=(int((y1-y0)/cs)+7,int((x1-x0)/cs)+7); jx,jy,rr,hh,ex=[rg.random(G) for _ in range(5)]; iu,iv=np.floor(u).astype(int),np.floor(v).astype(int)
        for a in(-1,0,1):
            for b in(-1,0,1):
                p_=np.clip(iu+a,0,G[1]-1); q_=np.clip(iv+b,0,G[0]-1); R_=(.33+.24*rr[q_,p_]); dx=(u-(p_+.2+.6*jx[q_,p_])); dy=(v-(q_+.2+.6*jy[q_,p_]))*(.75+.5*ex[q_,p_]); an=np.arctan2(dy,dx); d=np.hypot(dx,dy)/(R_*(1+.13*np.sin(3*an+9*hh[q_,p_])+.08*np.sin(5*an+20*ex[q_,p_]))); h=lo+cs*.40*k*np.clip(1-d**2.2,0,1)**.62*(.65+.35*hh[q_,p_]); h=np.where((d<1)&(rr[q_,p_]>.22),h,-9.); m_=h>H; H=np.where(m_,h,H); I=np.where(m_,.08+.92*hh[q_,p_],I)
    base=-.0002+.0005*fbm(X,Y,.005,3,seed+5,.6); stone=H>base; Z=np.where(stone,H,base); Z=np.where(Z>.0017,.0017+(Z-.0017)*.35,Z)+.00012*fbm(X,Y,.02,3,seed+6); Z=Z+.00006*fbm(X,Y,.0016,3,seed+7,.6)+.0010*fbm(X,Y,.16,3,seed+8,.5); m,t,q,o=newmat('macro'); at=nd(t,'Attribute'); at.attribute_name='st'; id_=at.outputs['Fac']; ps=nd(t,'NewGeometry').outputs['Position']; n=q.noise(ps,900.,4,.65); n2=q.noise(ps,38.,5,.6); sm=q.ss(id_,.02,.10); col=q.mix(sm,(.010,.0095,.009),q.mix(q.ss(id_,.1,1.),(.050,.046,.042),(.155,.140,.120))); col=q.mix(1.,col,q.mix(n,(.60,.60,.60),(1.15,1.13,1.1)),'MULTIPLY'); wet=q.ss(n2,.47,.62); pr=nd(t,'BsdfPrincipled',{'Base Color':q.mix(q.mul(wet,.45),col,(.012,.011,.010)),'Roughness':q.sub(q.add(.62,q.mul(n,.2)),q.mul(wet,.46))}); bp=nd(t,'Bump',{'Strength':.35,'Distance':.0002,'Height':n}); t.links.new(bp.outputs[0],pr.inputs['Normal']); t.links.new(pr.outputs[0],o.inputs[0])
    w=X.shape[1]; i=np.arange(X.shape[0]-1)[:,None]*w+np.arange(w-1)[None]; ob=npmesh('macro',np.stack([X,Y,Z+z0],-1).reshape(-1,3),np.stack([i,i+1,i+w+1,i+w],-1).reshape(-1,4),m,None,(0,0,0),True); a=ob.data.attributes.new('st','FLOAT','POINT'); a.data.foreach_set('value',np.where(stone,I,0).astype(np.float32).ravel()); return ob
def shatter(ctr,wy,hz,n,f0,seed=2,cnt=1500,out=(-1,0,0)):
    "a car window going: safety glass breaks into small cubes that spray outward and fall"
    r=random.Random(seed); m,t,q,o_=newmat('sg'); gl=nd(t,'BsdfAnisotropic',{'Color':(.9,.97,.95,1),'Roughness':.05}); tr=nd(t,'BsdfTransparent',[(.75,.86,.83,1)]); lw=nd(t,'LayerWeight',{'Blend':.45}).outputs['Fresnel']; mx=nd(t,'MixShader',[lw,tr.outputs[0],gl.outputs[0]]); df=nd(t,'BsdfDiffuse',[(.62,.80,.74,1)]); m2=nd(t,'MixShader',[.42,mx.outputs[0],df.outputs[0]]); t.links.new(m2.outputs[0],o_.inputs[0]); O=[]; G=60
    for g in range(G):
        b=bmesh.new(); c0=Vector((ctr[0],ctr[1]+r.uniform(-.5,.5)*wy,ctr[2]+r.uniform(-.5,.5)*hz))
        for _ in range(cnt//G): p=Vector((r.gauss(0,.02),r.gauss(0,.07),r.gauss(0,.05))); s=r.uniform(.003,.0075); m0=len(b.verts); box(b,(0,0,0),(s,s*r.uniform(.7,1.3),s*r.uniform(.6,1.))); b.verts.ensure_lookup_table(); Rm=Euler((r.uniform(0,6),r.uniform(0,6),r.uniform(0,6))).to_matrix(); [setattr(v,'co',Rm@v.co+p) for v in b.verts[m0:]]
        o=obj('sh',b,[m]); O.append(o); sp=.35+1.5*r.random()**2; v=Vector((out[0]*sp+r.gauss(0,.10),r.gauss(0,.28)+.15,r.uniform(-.3,.75))); w=Vector((r.gauss(0,5),r.gauss(0,5),r.gauss(0,5))); gr=r.uniform(.6,1.8)
        for f in range(1,n+1):
            t_=max(0,(f-f0))/24; z=c0.z+v.z*t_-4.9*t_*t_; k=1.
            if z<.035: z=.035
            o.location=(c0.x+v.x*t_*(1-.12*t_),c0.y+v.y*t_,z); o.rotation_euler=(w.x*min(t_,.8),w.y*min(t_,.8),w.z*min(t_,.8)); s=1+gr*t_*2.2; o.scale=(s,s,s) if 0 else (1,1,1); o.hide_render=f<f0; [o.keyframe_insert(p_,frame=f) for p_ in('location','rotation_euler','hide_render')]
        lin(o)
    return O
def walker(n):
    "one person far down the road, walking toward us into the light: a long coat, a bag on the shoulder"
    a,ms=person('Female_Adult_09','f_walk_neutral_01',(-.62,47.,.02),0,n,.2,tint=(.10,.10,.11)); av='Female_Adult_09'; bpy.context.view_layer.update(); W=lambda b:a.matrix_world@a.pose.bones[b].head; cl=mat('coat',(.030,.032,.040),.95); common.S.frame_set(1); bpy.context.view_layer.update(); H=W('Bip01 Head'); h=W('Bip01 Pelvis')
    b=bmesh.new(); nu=40; P_=[(1.43,.085,.06),(1.40,.20,.11),(1.30,.235,.135),(1.10,.215,.14),(.95,.225,.15),(.75,.255,.165),(.56,.285,.18)]; k_=(H.z-.02)/1.52; R_=[[b.verts.new((w*math.cos(i/nu*6.2832)*(1+.05*math.sin(i*1.9+j)),d*math.sin(i/nu*6.2832)*(1+.06*math.cos(i*2.3+j)),z*k_)) for i in range(nu)] for j,(z,w,d) in enumerate(P_)]
    [b.faces.new((A[i],A[(i+1)%nu],B[(i+1)%nu],B[i])) for A,B in zip(R_,R_[1:]) for i in range(nu)]; c=obj('coat',b,[cl]); [setattr(f,'use_smooth',True) for f in c.data.polygons]; bg=cube('bag',(0,0,0),(.15,.34,.27),mat('bag',(.05,.018,.014),.8),bev=.04); hd=scatter('hair',[(0,0,0,(.098,.112,.125))],mat('hr',(.02,.017,.015),.9),sub=3)
    for f in range(1,n+1): common.S.frame_set(f); p=W('Bip01 Pelvis'); q=W('Bip01 Head'); sw=math.sin((f-1)/FPS*6.0); c.location=(p.x,p.y+.0,.02); c.rotation_euler=(.012*sw,.016*sw,.05*sw); bg.location=(p.x+.29,p.y+.05,p.z-.02+.012*abs(sw)); bg.rotation_euler=(.10*sw,.05,0); hd.location=(q.x,q.y+.012,q.z+.085); [o.keyframe_insert(k,frame=f) for o in(c,bg,hd) for k in('location','rotation_euler')]
    return a
def build(shot,spp,WH):
    n=NEED[shot]; common.init(spp,*WH,exposure=.75,bloom=.55,bthr=1.1); vol_settings(1.,64); r=random.Random(5)
    if shot=='s7': # the street, nobody on it
        set_street(first=-3.,lit0=9); nearroad(); overhead(); parked(STD); c=cam(45,1.4); camrun(c,n,lambda t,u:(-.75+.02*t,-1.2+.16*t,.27),lambda t,u:(.35,26,2.05),lambda t,u:3.1,(.006,.0024),.7) # sharp on the wet road; the street behind it is only light and shapes
    if shot=='s8': # a car with its lights off
        set_street(); parked([x for x in STD if x[1][1]>9]); e,_=car('car80',(-1.55,40,.02),math.radians(-90),(.010,.010,.012))
        for f in(1,n): e.location=(-1.55,38.-(f-1)/FPS*2.9,.02); e.keyframe_insert('location',frame=f)
        lin(e); c=cam(75,1.4); camrun(c,n,lambda t,u:(-2.9+.03*t,1.0,.46),lambda t,u:(-1.05+.02*t,30,1.0),lambda t,u:lerp(36,26,u),(.007,.0022),1.)
    if shot in('s9','s11'):
        set_street(haze=.016,first=-1.5 if shot=='s9' else 0.,lit0=9 if shot=='s9' else 2); overhead(); nearroad(1.2,6.5) if shot=='s9' else None; FL=[6,13,19,28] if shot=='s9' else [3,12]; cx,cy=(-1.35,25.) if shot=='s9' else (-1.35,21.)
        e,_=car('car80',(cx,cy,.02),math.radians(-90),(.010,.010,.012)); parked([x for x in STD if x[1][1]>14])
        for f in(1,n): e.location=(cx,cy-(f-1)/FPS*(2.6 if shot=='s9' else 5.),.02); e.keyframe_insert('location',frame=f)
        lin(e); F,Lg=muzzle((cx+1.05,cy-.3,1.17),math.radians(-38),[q for f in FL for q in(f,f+1)],.40,1500)
        for o in(F,Lg):
            for f in(1,n): o.location.y=cy-.3-(f-1)/FPS*(2.6 if shot=='s9' else 5.); o.keyframe_insert('location',frame=f)
            lin(o)
    if shot=='s9': # flashes down the road; the window of a parked car goes
        # nothing close: a car right by the lens gave itself away
        c=cam(45,1.4); camrun(c,n,lambda t,u:(.35,.35,.30),lambda t,u:(.10,24,1.75),lambda t,u:3.0,(.016,.007),2.4)
    if shot=='s10': # brass on wet asphalt
        set_street(haze=.010); parked([x for x in STD if x[1][1]>9]); macroroad(.74,1.36,.55,1.32,.0186); brass(n,[(1.045,.650,-.90,-1.25),(1.092,.700,-.55,2.3),(1.004,.690,-.30,-2.15),(1.128,.655,-.06,.35),(.972,.735,.08,.2),(1.058,.775,.22,-1.75),(1.150,.760,.40,2.5),(1.024,.850,.62,.9),(1.100,.640,.75,-1.05)])
        kb=light('SPOT',(1.9,3.0,1.0),90,(1.,.58,.25),.03); kb.data.spot_size=math.radians(24); aim(kb,(1.05,.70,0)); rf=light('AREA',(.2,1.1,.5),.5,(.5,.66,1.),.35); aim(rf,(1.05,.68,.02)); fl=light('POINT',(-.6,1.5,1.0),0,(1.,.60,.28),.05)
        for f in range(1,n+1): fl.data.energy=46. if f in(3,4,13,14,24,25) else 0.; fl.data.keyframe_insert('energy',frame=f)
        c=cam(65,5.6); camrun(c,n,lambda t,u:(1.040+.004*t,.335,.092),lambda t,u:(1.060,.700,.030),lambda t,u:.335+.02*u,(.0007,.0010),1.2)
    if shot=='s11': # far off, in the haze: one falls, the others run
        cast=people(n,[('Male_Adult_20','m_run_neutral_01',(5.35,29.4,.02),-52,.30,dict(fn=chain(skid(.95,.30),topple(.93,1.15,90,spin=14,knees=60,arms=26,cf=1.3,ez=1.12),lie_flat(1.62,.44),sprawl(1.50,.55,L=(4,-6),R=(-38,66),arm=(46,-70),roll=-15),lie_flat(1.55,.50,z=dict(UpperArm=-.22,Forearm=-.16,Hand=-.05,Thigh=-.17,Calf=-.12,LThigh=-.27,LCalf=-.16,LUpperArm=-.34,LForearm=-.24),spine=-.05)),tint=(.35,.35,.35))),
 ('Female_Adult_07','f_run_fast_01',(5.3,31.3,.02),-101,.35,dict(fn=duck(14),tint=(.3,.3,.3))),
 ('Male_Adult_12','m_run_fast_01',(.35,44.,.02),176,.2,dict(fn=duck(12),tint=(.3,.3,.3)))]); ground_fix(*cast[0],n,.02,sink=(.045,41,49))
        cobra(-6.9,1.5,-1,(1.,.60,.26),900); c=cam(72,1.4); camrun(c,n,lambda t,u:(-.35,.6,.82),lambda t,u:(.35,28,1.20),lambda t,u:lerp(18.4,7.4,u),(.013,.0036),1.7) # sharp on the car; what happens behind it is soft
    if shot=='s12': # a phone in the road. the call is still open
        set_street(haze=.012); parked([x for x in STD if x[1][1]>9]); e,v=phone(f'{R}/cache/s12/s_0001.png',n,1.5,crack=4,t_=.0062); e.location=(.03,1.02,.0214); e.rotation_euler=(math.radians(.4),math.radians(-2.6),math.radians(17)); on_=lambda x,y,m_=.0:abs((x-.03)*math.cos(-.297)-(y-1.02)*math.sin(-.297))<.0374+m_ and abs((x-.03)*math.sin(-.297)+(y-1.02)*math.cos(-.297))<.0763+m_; nearroad(.45,2.1,-.55,.65,5,.0062,4200,2,lambda x,y,q:on_(x,y,.001+q) if q>.0011 else False,330.,.45); gl_=light('AREA',(.03,1.02,.11),.030,(.72,.82,1.),.10); gl_.rotation_euler=(0,0,0); l=light('AREA',(.03,1.02,.05),.10,(.86,.90,1.),.06); l.rotation_euler=(math.pi,0,0); l.visible_camera=False; kb=light('SPOT',(1.6,4.4,2.4),110,(1.,.58,.25),.05); kb.data.spot_size=math.radians(24); aim(kb,(.03,1.0,0)); brass(n,[(-.16,1.16,-9,.6),(.19,.92,-9,2.2),(-.21,.86,-9,1.2)])
        rf=light('AREA',(-1.2,.2,.8),.6,(.5,.66,1.),.5); aim(rf,(.03,1.02,0)); c=cam(65,5.); camrun(c,n,lambda t,u:(-.055+.004*t,.52+.010*t,.255-.003*t),lambda t,u:(.042,1.075,.020),lambda t,u:.545-.010*t,(.0014,.0012),.6)
    if shot=='k7': # an empty classroom at first light, sun through the blinds
        common.S.view_settings.exposure=2.2; world((.20,.27,.40),.10); vf=tex('concrete_floor_worn_001',.5,.42,(.50,.50,.48),.2); cube('fl',(0,6,-.05),(9,20,.1),vf); w1=grime(mat('cw',(.24,.225,.20),.8),.1,1.4,.2); cube('wl',(-3.6,6,1.5),(.2,20,3.2),w1); cube('bk',(0,12.6,1.5),(9,.2,3.2),w1); cube('ce',(0,6,3.05),(9,20,.1),mat('ce',(.16,.16,.155),.9)); fr_=mat('wf',(.05,.05,.055),.5)
        # window wall on the right; the low sun comes through it from ahead of us
        X_=3.55; cube('sill',(X_,6,.42),(.2,20,.84),w1); cube('hd',(X_,6,2.78),(.2,20,.6),w1); [cube('mu',(X_,y,1.66),(.16,.10 if i%2 else .34,1.7),fr_) for i,y in enumerate(np.arange(-3.,12.6,.92))]
        bl=mat('bld',(.34,.33,.30),.6); b=bmesh.new(); r2=random.Random(8)
        for y0 in np.arange(-3.,12.,1.84):
            dz=r2.choice((0,.55,0,.95,.32)); tl=r2.uniform(-.10,.06)
            for i in range(int((1.68-dz)/.05)): m0=len(b.verts); box(b,(0,0,0),(.050,1.78,.0014)); b.verts.ensure_lookup_table(); Rm=Matrix.Rotation(tl+r2.gauss(0,.02),3,'Y')@Matrix.Rotation(r2.gauss(0,.0016),3,'X'); [setattr(v_,'co',Rm@v_.co+Vector((X_-.16,y0+.92,2.46-i*.05))) for v_ in b.verts[m0:]]
        obj('bl',b,[bl]); su=light('SUN',(0,0,0),7.5,(1.,.62,.32),.01); aim(su,Vector((-.86,-.50,-.36))); su.data.angle=math.radians(2.6); pw=light('AREA',(X_+.6,6,1.7),70,(.60,.74,1.),1.); pw.data.shape='RECTANGLE'; pw.data.size=1.7; pw.data.size_y=16; pw.rotation_euler=(0,math.radians(90),0)
        ch=PH('SchoolChair_01'); dk=PH('SchoolDesk_01'); print('NOTE desk',[round(v,2) for v in dk[1]],[round(v,2) for v in ch[1]]); darken_all([m for T_ in(dk,ch) for x in T_[0] for m in x[3]],(.62,.60,.58))
        for i,y in enumerate((1.9,3.35,4.8,6.25,7.7,9.15)): # two rows pushed back to leave the middle of the floor clear
            for x in(-1.55,-2.75,1.75,2.85):
                if x>0 and i==0: continue
                put_(dk,(x+r.gauss(0,.04),y+r.gauss(0,.05),0),r.gauss(0,.04)); put_(ch,(x+r.gauss(0,.05),y-.46+r.gauss(0,.06),0),math.pi+r.gauss(0,.12))
        # what a used room has: a board with ghosts of old writing, notices, paper and books left on desks
        bd=mat('board',(.030,.045,.038),.55); t=bd.node_tree; q=M(t); c_=nd(t,'TexCoord').outputs['Object']; t.links.new(q.mix(q.mul(q.ss(q.noise(nd(t,'Mapping',[c_,None,(0,0,.5),(1.,1.,2.6)]).outputs[0],1.6,7,.7),.36,.66),.85),(.022,.034,.029),(.24,.25,.235)),P(bd).inputs['Base Color']); cube('board',(-.3,12.47,1.62),(3.6,.03,1.2),bd); al_=mat('trimal',(.40,.40,.40),.4,.8); [cube('tr',(-.3,12.45,z_),(3.7,.05,.04),al_) for z_ in(1.01,2.23)]; [cube('tr',(-.3+s_*1.82,12.45,1.62),(.04,.05,1.2),al_) for s_ in(-1,1)]
        pp=[mat('pap%d'%i,v_,.85) for i,v_ in enumerate(((.62,.60,.55),(.55,.50,.38),(.40,.48,.55)))]; bk=[mat('bok%d'%i,v_,.6) for i,v_ in enumerate(((.20,.045,.035),(.04,.09,.15),(.10,.12,.06)))]
        for i in range(14): # papers pinned in rough rows, some gone
            if r.random()<.80: hh_=r.choice((.279,.279,.216,.40)); cube('note',(-3.485,7.7+(i%7)*.58+r.gauss(0,.05),(1.86 if i<7 else 1.36)-hh_/2+.14+r.gauss(0,.025),),(.004,.216 if hh_!=.216 else .279,hh_),pp[r.randrange(3)],(r.gauss(0,.035),0,0))
        for i in range(17):
            x_=r.choice((-1.55,-2.75,1.75,2.85))+r.gauss(0,.10); y_=r.choice((1.9,3.35,4.8,6.25,7.7))+r.gauss(0,.08); z_=dk[1].z+.002
            if x_>0 and y_<2.6: continue
            if r.random()<.62: b=bmesh.new(); a_=r.uniform(-.7,.7); G_=[[b.verts.new((x_+math.cos(a_)*u_-math.sin(a_)*v_,y_+math.sin(a_)*u_+math.cos(a_)*v_,z_+.010*max(0,(u_+.10))*r.random()*6*abs(v_)+.001)) for u_ in np.linspace(-.108,.108,5)] for v_ in np.linspace(-.14,.14,5)]; [b.faces.new((G_[j][i2],G_[j][i2+1],G_[j+1][i2+1],G_[j+1][i2])) for j in range(4) for i2 in range(4)]; obj('sheet',b,[pp[r.choice((0,0,1))]])
            else: cube('book',(x_,y_,z_+.014),(.17,.24,.028),bk[i%3],(0,0,r.uniform(-.6,.6)),.004)
        mt=grime(mat('mat',(.016,.045,.11),.50),.16,5,.3)
        volume((0,5.5,1.5),(7,14,3.),.0052,(1,.95,.88),.70); dust(3000,(3.4,3.8,1.9),(.3,2.7,1.2),3,n,(.0004,.0013),drift=(.020,-.004,.008)); c=cam(35,2.6); camrun(c,n,lambda t,u:(-.42+.022*t,.20+.040*t,1.12),lambda t,u:(.12,5.0,.78),lambda t,u:4.1-.04*t,(.0035,.0018),.6)
    if shot=='k8': # an empty field at night: one goal, and the lights coming on behind it
        common.S.view_settings.exposure=.1; night(.10,(.040,.036,.038),(.004,.008,.020))
        def line_(m): # chalk painted across the grass, worn thin
            t=m.node_tree; q=M(t); g=nd(t,'NewGeometry').outputs['Position']; y_=nd(t,'SeparateXYZ',[g]).outputs[1]; u=q.m('ABSOLUTE',q.sub(q.m('MODULO',q.add(y_,40.+4.572/2-2.8),4.572),4.572/2)); k=q.mul(q.ss(u,.075,.045),q.ss(q.noise(g,5.,7,.7),.36,.52)); bc=P(m).inputs['Base Color']; s0=bc.links[0].from_socket; t.links.new(q.mix(q.mul(k,.85),s0,(.50,.50,.47)),bc)
        gr=tex('sparse_grass',.6,1,(.16,.21,.09),1.4); line_(gr); cube('field',(0,55,-.05),(150,130,.1),gr); bl=AO.blades(260000,lambda X,Y:.0*X,-22.,22.,1.0,40,(.030,.075),6,1.3,col=(.085,.130,.040),spread=.16); line_(bl.data.materials[0])
        pt=grime(mat('goal',(.50,.45,.27),.42),.14,3.); pd=grime(mat('pad',(.022,.030,.055),.55),.12,4.); Y0=15.; [stick((-3.56,Y0,3.05),(3.56,Y0,3.05),.076,pt,16)]; [stick((s_*3.56,Y0,3.0),(s_*3.56,Y0,9.3),.050,pt,14) for s_ in(-1,1)]; nk=[(0,Y0+1.9,0),(0,Y0+1.9,1.75)]+[(0,Y0+1.9-1.9*math.sin(a),1.75+1.30*(1-math.cos(a))) for a in np.linspace(.12,1.5708,14)]; [stick(p_,q_,.082,pt,18) for p_,q_ in zip(nk,nk[1:])]; cube('pad',(0,Y0+1.9,.95),(.46,.46,1.86),pd,bev=.07); [cube('strap',(0,Y0+1.9,z_),(.475,.475,.035),mat('st',(.05,.05,.05),.8),bev=.0) for z_ in(.35,.95,1.55)]
        st=mat('pole',(.10,.10,.105),.5,.6); al=mat('alu',(.12,.125,.13),.38,.9); rg=random.Random(4)
        for s in(-1,1): # empty stands either side
            b=bmesh.new()
            for i in range(11): x=s*(33+i*.86); z=.5+i*.45; box(b,(x,52,z),(.50,70,.05)); box(b,(x+s*.36,52,z+.42),(.26,70,.045))
            obj('ble',b,[al])
        for x,y,f0,sd in((-12.5,58.,11,1),(24.,74.,27,2)):
            stick((x,y,0),(x,y,22.6),.30,st,14); [stick((x+s_*.42,y+.3,0),(x+s_*.20,y+.3,22.),.10,st,8) for s_ in(-1,1)]; [stick((x-.38,y+.3,z_),(x+.38,y+.3,z_+1.2),.045,st,6) for z_ in np.arange(1.,21.,2.4)]; cube('plat',(x,y+.4,18.7),(6.6,.9,.12),st); [stick((x+q_,y+.8,18.7),(x+q_,y+.8,19.8),.03,st,6) for q_ in np.arange(-3.2,3.3,1.06)]; stick((x-3.2,y+.8,19.8),(x+3.2,y+.8,19.8),.03,st,6); wl_=light('SPOT',(x,y-3.,20.5),900,(1.,.93,.82),.6); wl_.data.spot_size=math.radians(70); aim(wl_,(x,y,9.)); wl_.visible_volume_scatter=False; L_=[]; ang=math.atan2(-y,-x*.8)+math.pi/2
            for j in range(3): cube('arm',(x,y+.25,19.6+j*1.15),(6.2,.14,.14),st)
            for j in range(3):
                for i in range(6):
                    if (i,j,sd) in((4,1,1),(0,2,2),(3,0,2)): lv=0.
                    else: lv=rg.uniform(.22,1.55)
                    c_=Vector((x-2.65+i*1.06+rg.gauss(0,.05),y-.12,19.6+j*1.15+rg.gauss(0,.035))); em=emitmat('bk',(1.,rg.uniform(.90,.97),rg.uniform(.74,.90)),0); e_=next(v for v in em.node_tree.nodes if v.type=='EMISSION').inputs[1]; b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=22,radius1=.30,radius2=.10,depth=.36); h_=obj('ref',b,[st]); h_.location=c_; h_.rotation_euler=(math.radians(78),0,rg.gauss(0,.05)); b=bmesh.new(); bmesh.ops.create_circle(b,cap_ends=True,segments=22,radius=.27); d_=obj('dsc',b,[em]); d_.location=c_+Vector((0,-.17,-.03)); d_.rotation_euler=(math.radians(78),0,0); L_.append((e_,lv,rg.randint(0,9)))
            l=light('SPOT',(x,y-.9,20.8),0,(1.,.93,.82),.9); l.data.spot_size=math.radians(88); l.data.spot_blend=.7; aim(l,(x*.10,14,2))
            for f in range(1,n+1):
                k=lambda d:0. if f<f0+d else (.18+.82*ease((f-f0-d)/38))
                for e_,lv,d in L_: e_.default_value=11*lv*k(d); e_.keyframe_insert('default_value',frame=f)
                l.data.energy=17000*k(3); l.data.keyframe_insert('energy',frame=f)
        tr=template('island_tree_01',9.,2,ph=True,keep=TREE); darken_all([m for x in tr[0] for m in x[3]],(.3,.3,.25)); [put_(tr,(r.uniform(-70,70),104+r.uniform(0,9),0),r.uniform(0,6),r.uniform(.7,1.3)) for _ in range(22)]
        volume((0,52,16),(150,130,34),.0044,(.96,.98,1.),.66); c=cam(28,2.8); camrun(c,n,lambda t,u:(1.15-.06*t,-.6+.16*t,.62),lambda t,u:(.35,15,3.75),lambda t,u:lerp(7,15.5,ease(u*1.6)),(.006,.0018),.7)
    if shot=='y1': # Sycamore at sunrise: one person a long way off, walking
        common.S.view_settings.exposure=-.42; sun=Vector((-.034,1.,.046)).normalized(); AO.skydusk((.085,.13,.25),(.40,.29,.25),(1.15,.52,.20),.50,4.2,.45); sunlamp(sun,7.,(1.,.56,.26),.010); street(haze=0); clutter(); litter(); cobra(6.9,33,1,(1.,.6,.3),0,False); cobra(-6.9,62,-1,(1.,.6,.3),0,False); parked(STD[:-1]); volume((0,55,6),(70,190,12),.0062,(1,.92,.84),.62); sd=sundisc(sun,900,10.5,10.5,(1.,.72,.42)); sd.visible_shadow=False; sd.visible_volume_scatter=False; m_=sd.data.materials[0]; t=m_.node_tree; q=M(t); e_=next(v for v in t.nodes if v.type=='EMISSION'); fc=nd(t,'LayerWeight',{'Blend':.5}).outputs['Facing']; mx=nd(t,'MixShader',[q.mul(q.mul(q.ss(fc,.80,.0),q.ss(fc,.62,.0)),.62),nd(t,'BsdfTransparent').outputs[0],e_.outputs[0]]); t.links.new(mx.outputs[0],next(v for v in t.nodes if v.type=='OUTPUT_MATERIAL').inputs[0])
        walker(n); c=cam(50,3.2); camrun(c,n,lambda t,u:(1.05-.03*t,-.6+.22*t,.98),lambda t,u:(-.75,30,2.35+.05*t),lambda t,u:30,(.010,.0030),.8)
    return n
