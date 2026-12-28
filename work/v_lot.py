# 2020, the lot after the game. one chipped wheel stop near the lens, sharp. far behind it, out of focus: one lamp, a low school, and slow red and blue light from somewhere we can't see
from v_kit import *
import ad_school as AS, ad_syc as SY, v_syc as VS
def zl(x): return .02*(1-abs(x)/5.5)
def stopbar(seed=4):
    "a cast concrete wheel stop: air holes, broken edges, tyre rubber, one end smashed down to the steel pin"
    rg=np.random.default_rng(seed); nu,nv=1000,190; L=1.72; u=np.linspace(-L/2,L/2,nu); t=np.linspace(0,1,nv,endpoint=False); pr=np.array([(-.076,0),(-.074,.030),(-.060,.098),(-.050,.108),(.050,.108),(.060,.098),(.074,.030),(.076,0)]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]; d/=d[-1]; y=np.interp(t,d,pr[:,0]); z=np.interp(t,d,pr[:,1]); y=np.convolve(np.r_[y[:3][::-1],y,y[-3:][::-1]],np.ones(7)/7,'valid'); z=np.convolve(np.r_[z[:3][::-1],z,z[-3:][::-1]],np.ones(7)/7,'valid')
    U=np.repeat(u[:,None],nv,1); Y=np.repeat(y[None],nu,0); Z=np.repeat(z[None],nu,0); S_=np.cumsum(np.r_[0,np.hypot(np.diff(y),np.diff(z))])[None].repeat(nu,0); c=np.array([0,.045]); ny,nz_=Y-c[0],Z-c[1]; ln=np.hypot(ny,nz_)+1e-6; ny/=ln; nz_/=ln
    h=.0012*fbm(U,S_,.30,4,seed,.5)+.00055*fbm(U,S_,.05,5,seed+2,.62)+.00035*fbm(U,S_,.009,3,seed+3,.6)
    for _ in range(700): a,b,q=rg.uniform(-L/2,L/2),rg.uniform(0,S_.max()),.0012+rg.random()**3*.0042; h-=.9*q*np.exp(-(((U-a)**2+(S_-b)**2)/q**2)**1.5) # air holes
    Y=Y+ny*h; Z=np.maximum(Z+nz_*h,0); X=U+0*Y; brk=np.zeros_like(X); n1=fbm(U,S_,.030,5,seed+9,.62); n2=fbm(U,S_,.007,3,seed+12,.6)
    # broken edges: concrete lets go in shells, so each break is a scoop with a sharp rim and stones showing inside
    J=[(rg.uniform(-L/2,L/2),rg.choice((-1,1)),.0025+rg.random()**2.2*.017) for _ in range(34)]+[(-L/2+.02,-1,.034),(-L/2+.05,-1,.024),(-L/2+.01,1,.030),(-L/2+.10,-1,.013),(-.30,-1,.021)]
    for x0,sd,dp in J:
        R0=dp*rg.uniform(2.2,5.5)+.010; dr=np.array([rg.normal(0,.45),sd*rg.uniform(.5,1.),rg.uniform(.5,1.)]); dr/=np.linalg.norm(dr); C=np.array([x0,sd*.056,.103])+dr*(R0-dp); dX,dY,dZ=X-C[0],Y-C[1],Z-C[2]; d_=np.sqrt(dX**2+dY**2+dZ**2)+1e-9; R1=R0*(1+.10*n1)+.0006*n2; k=d_<R1; X=np.where(k,C[0]+dX/d_*R1,X); Y=np.where(k,C[1]+dY/d_*R1,Y); Z=np.where(k,np.maximum(C[2]+dZ/d_*R1,.001),Z); brk=np.where(k,1.,brk)
    V=np.stack([X,Y,Z],-1); caps=[]; nr=33
    for s,row in((-1,V[0]),(1,V[-1])): # end faces: rings shrinking to the middle, rough
        for q in np.linspace(1,0.02,34)[1:]: R=row.copy(); R[:,1]=row[:,1]*q; R[:,2]=.05+(row[:,2]-.05)*q; R[:,0]=row[:,0]+s*(.004*(1-q**6))+.0022*fbm(R[:,1]*9,R[:,2]*9,.12,4,seed+20+s,.6)-s*.012*np.clip((R[:,2]-.07)/.03,0,1)*(s<0); caps.append((s,R))
    A_=[c_[1] for c_ in caps if c_[0]<0][::-1]; B_=[c_[1] for c_ in caps if c_[0]>0]; V=np.concatenate([np.array(A_),V,np.array(B_)]); m=V.shape[0]; i=np.arange(m-1)[:,None]*nv+np.arange(nv)[None]; j=np.arange(m-1)[:,None]*nv+(np.arange(nv)[None]+1)%nv; F=np.stack([i,j,j+nv,i+nv],-1).reshape(-1,4)
    BR=np.concatenate([np.ones((nr,nv)),brk,np.ones((nr,nv))]).ravel(); cm=tex('concrete_wall_008',1.6,1,(.50,.48,.44),1.2); t_=cm.node_tree; q=M(t_); p=P(cm); oc=nd(t_,'TexCoord').outputs['Object']; b0=p.inputs['Base Color'].links[0].from_socket; sp=nd(t_,'SeparateXYZ',[oc]); lo=q.ss(q.add(sp.outputs[2],q.mul(q.sub(q.noise(oc,16.,6,.65),.5),.05)),.050,.004); run=q.ss(q.noise(nd(t_,'Mapping',[oc,None,None,(26.,26.,3.)]).outputs[0],1.,6,.62),.50,.70); rub=q.mul(q.ss(q.noise(nd(t_,'Mapping',[oc,None,(0,.2,.1),(3.,40.,60.)]).outputs[0],1.,6,.66),.50,.62),q.ss(q.noise(oc,2.3,3,.5),.50,.62)); c1=q.mix(q.add(q.mul(lo,.62),q.mul(run,.26)),b0,(.055,.044,.032)); c1=q.mix(q.mul(rub,.80),c1,(.020,.019,.018)); at_=nd(t_,'Attribute'); at_.attribute_name='brk'; bk=at_.outputs['Fac']; w_=nd(t_,'VectorMath',[oc,nd(t_,'VectorMath',[nd(t_,'TexNoise',{'Vector':oc,'Scale':90.,'Detail':3.}).outputs[1],(.006,.006,.006)],operation='MULTIPLY').outputs[0]]).outputs[0]; vo=nd(t_,'TexVoronoi',{'Vector':w_,'Scale':85.}); vc=nd(t_,'SeparateColor',[vo.outputs['Color']]); stn=q.mul(q.ss(vo.outputs[0],.52,.40),q.ss(vc.outputs[0],.38,.44)); inn=q.mix(stn,q.mix(q.noise(oc,300.,4,.7),(.145,.138,.122),(.215,.205,.182)),q.mix(vc.outputs[1],(.075,.073,.070),(.20,.187,.165))); c1=q.mix(q.mul(bk,.9),c1,inn); t_.links.new(c1,p.inputs['Base Color']); [t_.links.remove(k_) for k_ in list(p.inputs['Roughness'].links)]; t_.links.new(q.mix(bk,(.88,)*3,(1.,)*3),p.inputs['Roughness']); t_.links.new(q.mul(q.sub(1.,bk),.30),p.inputs['Specular IOR Level']); n0=p.inputs['Normal'].links[0].from_socket; bp=nd(t_,'Bump',{'Strength':.6,'Distance':.0012,'Height':q.add(q.noise(oc,260.,6,.7),q.mul(bk,q.mul(stn,.5)))}); t_.links.new(n0,bp.inputs['Normal']); t_.links.new(bp.outputs[0],p.inputs['Normal'])
    e=link(bpy.data.objects.new('bar',None)); o=npmesh('stopbar',V.reshape(-1,3),F,cm); o.parent=e; at_m=o.data.attributes.new('brk','FLOAT','POINT'); at_m.data.foreach_set('value',BR.astype(np.float32)); ru=grime(mat('rebar',(.15,.062,.028),.85,.4),.3,60.)
    for x_,h_ in(): # steel pins through the block
        b=bmesh.new(); R_=[]
        for k,zz in enumerate(np.linspace(.03,h_,30)): R_.append([b.verts.new((x_+math.cos(a)*(.0082+.0006*(1 if (k//2)%2 else 0)+.0004*math.sin(a*3+k)),math.sin(a)*(.0082+.0006*(1 if (k//2)%2 else 0)),zz+.0010*math.sin(a+1))) for a in np.linspace(0,6.283,17)[:-1]])
        for A,B in zip(R_,R_[1:]): [b.faces.new((A[k],A[(k+1)%16],B[(k+1)%16],B[k])) for k in range(16)]
        b.faces.new(R_[-1]); o=obj('pin',b,[ru]); o.parent=e
    return e
def lot(n,spp,WH):
    common.S.view_settings.exposure=.65; AS.night(.60,(.085,.060,.040),(.006,.011,.026)); AS.mats(); r=random.Random(2); rn=random.Random(8)
    a=bmesh.new(); vs=[[a.verts.new((x,y,zl(x))) for x in(-70,0,70)] for y in(-6,140)]; [a.faces.new((vs[0][k],vs[0][k+1],vs[1][k+1],vs[1][k])) for k in(0,1)]; obj('road',a,[AS.asphalt()])
    pm=mat('stall',(.60,.60,.56),.75); t_=pm.node_tree; q=M(t_); cc=nd(t_,'TexCoord').outputs['Object']; t_.links.new(q.ss(q.noise(cc,4.,8,.7),.38,.55),P(pm).inputs['Alpha']); t_.links.new(q.mix(q.noise(cc,3.,5,.6),(.62,.62,.58),(.42,.41,.37)),P(pm).inputs['Base Color']); b=bmesh.new(); L0=-1.02
    for y0,y1 in((-4.,1.95),(1.95,7.4),(22.,33.),(42.,53.),(62.,73.)):
        for i in range(-14,15): x=L0+i*2.75; b.faces.new([b.verts.new((x+s*.05,y_,zl(x)+.0012)) for s,y_ in((-1,y0),(1,y0),(1,y1),(-1,y1))])
    obj('line',b,[pm]); VS.nearroad(.75,4.2,-1.25,1.45,5,.0050,22000,9,lambda x,y,q:False,118.,.9)
    B=stopbar(); X0,Y0,yw=.60,2.06,math.radians(24); B.location=(X0,Y0,zl(.3)-.001); B.rotation_euler=(0,math.radians(-.25),yw)
    # grit and leaves blown against it
    ex=[]; 
    for _ in range(2600): s_=rn.uniform(-.88,.88); d_=.078+abs(rn.gauss(0,.022)); sd=rn.choice((-1,-1,1)); x=X0+math.cos(yw)*s_+math.sin(yw)*d_*sd*1.; y=Y0+math.sin(yw)*s_-math.cos(yw)*d_*sd*1.; q_=.0007+rn.random()**4*.0060; ex.append((x,y,zl(x)+q_*.18,(q_,q_*rn.uniform(.6,1),q_*rn.uniform(.4,.7))))
    chunks('gritb',ex,VS.gritmat(),16,smooth=True,worn=.35)
    ag=[(rn.uniform(-1.15,1.35),rn.uniform(.80,2.9),.0011+rn.random()**2*.0036) for _ in range(26000)]; chunks('aggr',[(x,y,zl(x)-q_*.28,(q_,q_*rn.uniform(.65,1),q_*rn.uniform(.45,.7))) for x,y,q_ in ag],VS.gritmat(),12,smooth=True,worn=.55) # the stones that show in old asphalt
    st=AS.MT['conc'] if hasattr(AS,'MT') else mat('cst',(.3,.29,.27),.8); [setattr(cube('stop',(L0+i*2.75+1.375+r.gauss(0,.03),y+r.gauss(0,.04),zl(L0+i*2.75)+.05),(1.75,.15,.105),st,bev=.02),'rotation_euler',(0,0,r.gauss(0,.03))) for y in(26.7,28.3,46.7,48.3) for i in range(-10,11) if r.random()<.85]
    # the one lamp, far off
    LX,LY=-1.3,54.; g=grime(mat('galv',(.20,.20,.21),.45,.8),.15,9); SY.pedestal(LX,LY) if hasattr(SY,'pedestal') else AS.pedestal(LX,LY); [setattr(o_,'visible_shadow',False) for o_ in(stick((LX,LY,.6),(LX,LY,8.7),.08,g,12),stick((LX,LY,8.5),(LX,LY-1.0,8.8),.05,g))]; cube('hd',(LX+.02,LY-1.25,8.78),(.36,.75,.16),g,bev=.03); em=emitmat('lk',(.80,.90,1.),95); cube('ln',(LX+.02,LY-1.25,8.69),(.34,.55,.02),em); l=light('SPOT',(LX+.02,LY-1.25,8.62),9500,(.80,.90,1.),.18); l.data.spot_size=math.radians(140); l.data.spot_blend=.6; fv=[x for x in em.node_tree.nodes if x.type=='EMISSION'][0].inputs[1]
    kb=light('AREA',(-2.7,4.2,1.9),float(os.environ.get('KB','46')),(.78,.88,1.),.5); aim(kb,(.1,1.7,.05)); fi=light('AREA',(-1.5,-.35,.95),float(os.environ.get('FI','11')),(.80,.88,1.),.55); aim(fi,(.35,1.8,.05)); kb.visible_glossy=True # the same lamp, as it reaches the near ground
    fk=lambda f:1-.75*(1. if (f in(52,53,57,58,59,64)) else 0.)*.8-.06*max(0,noise.noise(Vector((f*.55,0,0))))
    for f in range(1,n+1): k=fk(f); l.data.energy=9500*k; kb.data.energy=float(os.environ.get('KB','115'))*k; fv.default_value=95*k; l.data.keyframe_insert('energy',frame=f); kb.data.keyframe_insert('energy',frame=f); fv.keyframe_insert('default_value',frame=f)
    # red and blue, turning slowly, from out of frame on the right
    for col,ph,x,y in(((1.,.03,.02),0.,6.2,-.9),((.04,.12,1.),.5,6.9,-.2)):
        s_=light('AREA',(x,y,1.5),0,col,.9); aim(s_,(.4,1.9,.05)); far=light('POINT',(x+9.4,y+37,1.7),0,col,.3)
        for f in range(1,n+1):
            tt=f/FPS; on=ease((tt-1.0)/1.6); u_=((tt*.95+ph)%1.); p_=math.exp(-((u_-.5)/.13)**2)*on; s_.data.energy=float(os.environ.get('RB','3'))*p_; far.data.energy=420*p_; s_.data.keyframe_insert('energy',frame=f); far.data.keyframe_insert('energy',frame=f)
    # the school, low and dark, well out of focus
    wl=tex('white_stucco',.4,1,(.50,.47,.42)); dg=mat('dg',(.012,.014,.018),.08); wn,bb=bmesh.new(),bmesh.new()
    for x,y,w,h in((-31,92,40,5.2),(6,97,36,6.4),(43,94,42,5.)): box(bb,(x,y,h/2),(w,14,h)); [box(wn,(x-w/2+1.6+i*2.4,y-7.02,2.1),(1.7,.06,1.5)) for i in range(int(w/2.4))]
    obj('b',bb,[wl]); obj('w',wn,[dg]); cube('dl',(19,86.7,3.),(.35,.1,.16),emitmat('dl',(1.,.62,.30),40)); light('POINT',(19,85.8,2.8),210,(1.,.62,.30),.1); cube('dl2',(-24,84.7,3.),(.35,.1,.16),emitmat('dl2',(.80,.95,.86),18))
    tr=template('island_tree_01',7.2,2,ph=True,keep=AS.TREE); darken_all([m for x in tr[0] for m in x[3]],(.8,.75,.6)); [put_(tr,(x,y,0),x,s) for x,y,s in((-20,76,1.),(23,77,1.2),(-40,75,1.1),(44,75,.9))]
    volume((0,60,7),(150,170,14),.0085,(1,.98,.96),.55)
    c=cam(40,1.4); camrun(c,n,lambda t,u:(.04+.014*t,.32+.022*t,.215),lambda t,u:(.02,10.,.50),lambda t,u:1.52-.020*t,(.0030,.0016),.6)
