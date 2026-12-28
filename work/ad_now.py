# the present and near past: the town from the air, phones, 2008, the river in 1980
from ad_kit import *
from ad_old import skydusk,blades
from ad_china import flick
import common
SH=np.array([(-9000,3300),(-4350,2450),(-3000,1900),(-2000,1580),(-1000,1490),(-500,1400),(200,1310),(700,985),(3000,900),(5100,900),(9000,900)],float)
def discs(name,P,rad,m,z=.3):
    P=np.asarray(P,float); n=len(P); q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float); r=np.asarray(rad,float)*np.ones(n); V=np.concatenate([(P[:,None,:]+q[None]*r[:,None,None]).reshape(-1,2),np.full((4*n,1),z)],1); F=np.arange(4*n).reshape(n,4); U=np.tile((q+1)/2,(n,1)); return npmesh(name,V,F,m,U,(0,0,0),False)
def boxes(name,C,S,A,m):
    "many rotated boxes at once: centre xy, size xyz, angle"
    n=len(C); k=np.array([(x,y,z) for z in(0,1) for x,y in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]); v=k[None]*S[:,None,:]; c,s=np.cos(A)[:,None],np.sin(A)[:,None]; X=v[...,0]*c-v[...,1]*s+C[:,0:1]; Y=v[...,0]*s+v[...,1]*c+C[:,1:2]; V=np.stack([X,Y,v[...,2]],-1).reshape(-1,3); f=np.array([(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); F=(f[None]+np.arange(n)[:,None,None]*8).reshape(-1,4); return npmesh(name,V,F,m,None,(0,0,0),False)
def glowmat(name,col,st):
    m,t,q,o=newmat(name); uv=nd(t,'TexCoord').outputs['UV']; d=nd(t,'VectorMath',[uv,(.5,.5,0)],operation='DISTANCE').outputs['Value']; k=q.pw(q.ss(d,.5,.02),2.2); e=nd(t,'Emission',[(*col,1),q.mul(k,st)]); a=nd(t,'AddShader',[e.outputs[0],nd(t,'BsdfTransparent').outputs[0]]); t.links.new(a.outputs[0],o.inputs[0]); return m
def town():
    "Antioch from OpenStreetMap: real streets, lamps along them, houses between"
    R=np.load(f'{R_}/cache/roads.npy',allow_pickle=True); g=np.random.default_rng(4); L=[[],[],[]]; H=[];S_=[];A=[]; W=[]; V=[];F=[];nv=0; cars=[]
    for h,p in R:
        p=np.asarray(p,float); d=np.diff(p,axis=0); l=np.hypot(d[:,0],d[:,1]); s=np.r_[0,np.cumsum(l)]; T=s[-1]
        if T<20: continue
        w=dict(motorway=15,primary=10,secondary=9,tertiary=7).get(h.split('_')[0],5.2)
        at=lambda q:np.stack([np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])],-1); dr=lambda q:(at(np.minimum(q+2,T))-at(np.maximum(q-2,0)))
        q=np.arange(0,T,12.); a=at(np.r_[q,T]); e=np.gradient(a,axis=0); e/=np.maximum(1e-6,np.hypot(e[:,0],e[:,1]))[:,None]; N=np.stack([-e[:,1],e[:,0]],-1); v=np.stack([a+N*w,a-N*w],1).reshape(-1,2); V.append(v); i=np.arange(len(a)-1)*2; F.append(np.stack([i,i+1,i+3,i+2],-1)+nv); nv+=len(v)
        res=h in('residential','unclassified'); st=62. if res else 44.; q=np.arange(g.uniform(0,st),T,st); a=at(q); e=dr(q); e/=np.maximum(1e-6,np.hypot(e[:,0],e[:,1]))[:,None]; N=np.stack([-e[:,1],e[:,0]],-1)*np.where(np.arange(len(q))%2,1,-1)[:,None]; a=a+N*w*.8; k=0 if (res and g.random()<.72) or (not res and g.random()<.35) else 1; L[k].append(a)
        if h.startswith(('motorway','primary','secondary')): q=np.arange(g.uniform(0,40),T,g.uniform(38,90)); a=at(q); e=dr(q); e/=np.maximum(1e-6,np.hypot(e[:,0],e[:,1]))[:,None]; N=np.stack([-e[:,1],e[:,0]],-1); cars.append(np.concatenate([a+N*w*.4,np.zeros((len(a),1))],1)); cars.append(np.concatenate([a-N*w*.4,np.ones((len(a),1))],1))
        if res:
            q=np.arange(9,T-6,19.); a=at(q); e=dr(q); e/=np.maximum(1e-6,np.hypot(e[:,0],e[:,1]))[:,None]; N=np.stack([-e[:,1],e[:,0]],-1)
            for sd in(-1,1): j=g.uniform(-2,2,len(q)); c=a+N*sd*(19+j)[:,None]; H.append(c); A.append(np.arctan2(e[:,1],e[:,0])); S_.append(np.stack([g.uniform(11,15,len(q)),g.uniform(9,13,len(q)),g.choice((4.5,5.,7.),len(q))],-1)); on=g.random(len(q))<.30; W.append((a+N*sd*(12.5+j)[:,None]+e*g.uniform(-4,4,(len(q),1)))[on])
    road=tex('asphalt_04',.02,1,(.35,.35,.36)); V=np.concatenate(V); npmesh('roads',np.c_[V,np.full(len(V),.15)],np.concatenate(F),road,None,(0,0,0),False); H=np.concatenate(H); A=np.concatenate(A); S_=np.concatenate(S_); r1=grime(mat('hs',(.10,.09,.085),.85),.1,.05); boxes('homes',H,S_,A,r1)
    c0,c1=(1.,.56,.22),(.80,.88,1.); 
    for k,c in((0,c0),(1,c1)): P_=np.concatenate(L[k]); discs('pool',P_,g.uniform(15,22,len(P_)),glowmat('pool',c,.42 if k==0 else .34)); scatter('lamp',[(x,y,8.5,(.75,.75,.5)) for x,y in P_],emitmat('lp',c,36),sub=1)
    W=np.concatenate(W); i=g.random(len(W))<.6; [scatter('win',[(x,y,2.6,(.8,.8,.7)) for x,y in W[ii]],emitmat('wn',c,5.),sub=1) for ii,c in((i,(1.,.62,.30)),(~i,(.95,.85,.7)))]
    C=np.concatenate(cars); return C
R_=common.R
def shore():
    y=np.interp(np.linspace(-9000,9000,400),SH[:,0],SH[:,1]); x=np.linspace(-9000,9000,400); yy=np.array([-12000,-6000,-3000,-1000,0]); r=np.random.default_rng(2); y=y+r.normal(0,9,400); rows=[np.stack([x,np.full_like(x,v),np.full_like(x,0.)],-1) for v in yy]+[np.stack([x,y,x*0],-1),np.stack([x,y+6,x*0-4],-1)]
    V=np.concatenate(rows); n=400; i=np.arange(len(rows)-1)[:,None]*n+np.arange(n-1)[None]; F=np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4); g=tex('dirt_aerial_03',.004,1,(.16,.15,.13)); npmesh('land',V,F,g,None,(0,0,0),False)
    # hills to the south, up to the coal fields
    hx=np.linspace(-26000,16000,420); hy=np.linspace(-21000,-3200,180); X,Y=np.meshgrid(hx,hy); Z=np.clip((-3200-Y)/5200,0,1)**1.2*(270+95*fbm(X,Y,3600,5,5)+22*fbm(X,Y,700,4,8)); pk=lambda x,y,h,w:h*np.exp(-(np.hypot(X-x,Y-y)/w)**1.25)
    Z=Z+np.maximum(np.maximum(pk(-10200,-13400,1010,3300),pk(-9000,-12250,900,2500)),0)*(1+.16*fbm(X,Y,1500,5,11)) # Mount Diablo and North Peak, at their real bearing and distance from town
    i=np.arange(179)[:,None]*420+np.arange(419)[None]; F=np.stack([i,i+1,i+421,i+420],-1).reshape(-1,4); npmesh('hills',np.stack([X,Y,Z],-1).reshape(-1,3),F,mat('hill',(.020,.021,.026),1.))
    w=mat('river',(.004,.006,.009),.06); t=w.node_tree; q=M(t); c=nd(t,'TexCoord').outputs['Object']; b=nd(t,'Bump',{'Strength':.55,'Distance':1.2,'Height':q.add(q.noise(c,.045,4,.6),q.mul(q.noise(c,.2,3,.6),.3))}); t.links.new(b.outputs[0],P(w).inputs['Normal']); b=bmesh.new(); vs=[b.verts.new(v) for v in((-20000,600,-.6),(20000,600,-.6),(20000,26000,-.6),(-20000,26000,-.6))]; b.faces.new(vs); obj('water',b,[w])
def phone_imgs():
    from PIL import Image,ImageDraw
    os.makedirs(f'{R}/cache/ph',exist_ok=True); o=[]
    for k in range(8):
        r=random.Random(k+3); W,H=540,1120; im=Image.new('RGB',(W,H),(4,5,7)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,96),fill=(18,20,24)); d.ellipse((W/2-26,22,W/2+26,74),fill=(70,74,82)); d.rounded_rectangle((W/2-60,80,W/2+60,90),4,fill=(60,63,70)); y=130
        while y<H-120:
            me=r.random()<.45; w=r.uniform(.42,.76)*W; n=r.choice((1,2,2,3,4)); h=34+n*38; x0=W-w-22 if me else 22; d.rounded_rectangle((x0,y,x0+w,y+h),26,fill=(44,86,140) if me else (52,55,62))
            for j in range(n): L=(w-44)*(1 if j<n-1 else r.uniform(.35,.95)); d.rectangle((x0+22,y+20+j*38,x0+22+L,y+20+j*38+25),fill=(2,2,3))
            y+=h+r.choice((10,14,30))
        d.rounded_rectangle((22,H-84,W-22,H-34),24,outline=(70,74,82),width=3); f=f'{R}/cache/ph/p{k}.png'; im.save(f); o.append(f)
    return o
def ph_make():
    "drawn outside Blender when PIL is missing there"
    return [f'{R}/cache/ph/p{k}.png' for k in range(8)]
def tract(x,y,face,seed,dead=True,wall=(.60,.54,.44)):
    "newer two-storey tract house with a garage, seen from the street"
    r=random.Random(seed); s=face; W=bmesh.new(); T_=bmesh.new(); G=bmesh.new(); D=bmesh.new(); R1=bmesh.new(); w=13.5; d=11.
    box(W,(x-s*d/2,y+2.4,3.),(d,8.6,6.)); box(W,(x+s*1.4-s*3.2,y-4.4,1.5),(6.4,6.6,3.)); box(W,(x-s*(d/2+1.2),y-4.2,3.),(d-2.4,6.2,6.))
    for i in range(4): box(D,(x+s*1.43,y-4.4,.36+i*.60),(.05,5.0,.575),0,.012)
    box(T_,(x+s*1.46,y-4.4,2.52),(.08,5.3,.14)); [box(T_,(x+s*1.46,y-4.4+q,1.25),(.08,.14,2.5)) for q in(-2.6,2.6)]
    for yy,z,ww,hh in((3.6,1.55,2.2,1.5),(4.4,4.5,1.7,1.3),(1.2,4.5,1.3,1.3),(-3.4,4.7,1.8,1.2)):
        xx=x if yy>-1 else x-s*2.4; box(G,(xx+s*.01,y+yy,z),(.04,ww,hh)); [box(T_,(xx+s*.04,y+yy+q,z),(.09,.10,hh+.2)) for q in(-ww/2,0,ww/2)]; [box(T_,(xx+s*.04,y+yy,z+q),(.09,ww+.2,.10)) for q in(-hh/2,hh/2)]
    box(D,(x+s*.03,y+.7,1.06),(.07,1.0,2.1)); 
    def hip(cx,cy,lx,ly,z,h):
        o=.5; a=[R1.verts.new((cx+i*(lx/2+o),cy+j*(ly/2+o),z)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; k=max(0,(max(lx,ly)-min(lx,ly))/2); rx,ry=(k,0) if lx>ly else (0,k); p=[R1.verts.new((cx-rx,cy-ry,z+h)),R1.verts.new((cx+rx,cy+ry,z+h))]
        if lx>ly: fs=[(a[0],a[1],p[1],p[0]),(a[1],a[2],p[1]),(a[2],a[3],p[0],p[1]),(a[3],a[0],p[0])]
        else: fs=[(a[0],a[1],p[0]),(a[1],a[2],p[1],p[0]),(a[2],a[3],p[1]),(a[3],a[0],p[0],p[1])]
        for f in fs: R1.faces.new(f)
        R1.faces.new(a[::-1])
    hip(x-s*d/2,y+2.4,d,8.6,6.,2.3); hip(x-s*1.8,y-4.4,6.4,6.6,3.,1.7); hip(x-s*(d/2+1.2),y-4.2,d-2.4,6.2,6.,2.)
    st=tex('white_stucco',.5,1,wall,1.1); obj('w',W,[st]); obj('t',T_,[mat('tr',(.62,.60,.55),.6)]); obj('g',G,[mat('gl',(.02,.024,.03),.08)]); obj('d',D,[grime(mat('gd',(.55,.51,.45),.55),.15,3)]); obj('r',R1,[tex('roof_3',.35,1,(.62,.50,.42),1.3)])
def weather(m):
    "rain streaks, dust and scuffs on painted board"
    t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; a=q.noise(nd(t,'Mapping',[c,None,None,(26.,26.,1.6)]).outputs[0],1.,6,.65); b=q.noise(c,9.,8,.7); k=q.mul(q.ss(a,.42,.72),.55); col=tuple(p.inputs['Base Color'].default_value)[:3]; t.links.new(q.mix(q.mul(q.ss(b,.56,.68),.75),q.mix(k,col,tuple(v*.42 for v in col)),(.10,.075,.05)),p.inputs['Base Color']); t.links.new(q.add(.42,q.mul(b,.35)),p.inputs['Roughness']); return m
def sign(x,y,yaw,lines,col=(.72,.06,.05),h=1.5):
    "plain real-estate style yard sign, no firm named"
    p=grime(mat('post',(.40,.39,.37),.6),.2,3.); e=link(bpy.data.objects.new('sg',None)); e.location=(x,y,.1); e.rotation_euler=(0,0,yaw); L=[cube('p',(-.46,0,h/2),(.09,.09,h),p),cube('a',(0,0,h-.08),(1.05,.08,.08),p),cube('b',(.04,0,h-.50),(.82,.02,.62),grime(mat('bd',(.46,.45,.43),.42),.22,2.2))]
    for i,(s_,sz,c) in enumerate(lines):
        c_=bpy.data.curves.new('tx','FONT'); c_.body=s_; c_.size=sz; c_.align_x='CENTER'; c_.align_y='CENTER'; c_.extrude=.0002; c_.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf',check_existing=True); c_.materials.append(mat('tc',c,.6)); o=link(bpy.data.objects.new('tx',c_)); o.location=(.04,-.013,h-.36-i*.25); o.rotation_euler=(math.pi/2,0,0); L.append(o)
    for o in L: o.parent=e
    return e
def build(shot,spp,WH):
    n=dict(a1=186,p1=144,h1=108,h2=174,b1=192)[shot]; common.init(spp,*WH,exposure=.4,bloom=.5,bthr=1.2); vol_settings(1.,64)
    if shot=='a1':
        common.S.view_settings.exposure=.55; skydusk((.006,.009,.020),(.016,.018,.030),(.060,.034,.022),.9,7.,.5); shore(); C=town(); r=np.random.default_rng(3)
        for d_,col,st in((0,(1.,.95,.85),26),(1,(1.,.05,.02),14)): q=C[C[:,2]==d_]; scatter('cars',[(x,y,1.2,(.8,.8,.6)) for x,y,_ in q],emitmat('cr',col,st),sub=1)
        scatter('far',[(r.uniform(-9000,9000),r.uniform(3400,9000)*1.,4,(2.2,2.2,1.5)) for _ in range(70)],emitmat('fr',(1.,.6,.3),12),sub=1); volume((0,-1500,130),(24000,15000,420),.000105,(.95,.97,1.),.6)
        c=cam(32,8.,False); c.data.clip_end=60000; camrun(c,n,lambda t,u:(-650-55*t,2950-75*t,600-24*t),lambda t,u:(-1500-20*t,-400,20),None,(.8,.0016),.5)
    if shot=='p1': # phones on a table, everything on them blacked out
        world((.10,.13,.20),.12); light('AREA',(.9,2.9,1.0),2.2,(.65,.78,1.),1.2,(math.radians(-62),0,0)); im=ph_make(); tb=tex('concrete_floor_worn_001',1.4,.55,(.10,.10,.11),.6); cube('table',(0,.8,-.02),(6,6,.04),tb); body=grime(mat('phb',(.010,.010,.012),.22,.6),.1,40); r=random.Random(3); P_=[]
        for j in range(6):
            for i in range(9):
                x=(i-4)*.125+r.gauss(0,.006)+(.06 if j%2 else 0); y=.06+j*.205+r.gauss(0,.008); a=r.gauss(0,.05); cube('ph',(x,y,.005),(.074,.152,.0085),body,(0,0,a),.004); m,t,q,o=newmat('scr'); uv=nd(t,'TexCoord').outputs['UV']; tx=q.img(im[r.randrange(8)],vec=uv); v=q.val('on',0.); pr=nd(t,'BsdfPrincipled',{'Base Color':(.004,.004,.005,1),'Roughness':.09}); e=nd(t,'Emission',[tx.outputs[0],q.mul(v,2.0)]); ad=nd(t,'AddShader',[pr.outputs[0],e.outputs[0]]); t.links.new(ad.outputs[0],o.inputs[0]); b=bmesh.new(); vs=[b.verts.new((sx*.0342,sy*.072,0)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; f=b.faces.new(vs); ul=b.loops.layers.uv.new('UVMap'); [setattr(l[ul],'uv',c_) for l,c_ in zip(f.loops,((0,0),(1,0),(1,1),(0,1)))]; obj('scr',b,[m],(x,y,.00945),(0,0,a)); P_.append((m,j,i))
        order=sorted(P_,key=lambda z:(abs(z[2]-4)*.55+z[1]*.9+r.random()*1.6)); nv=len(order)
        for k,(m,j,i) in enumerate(order):
            s=int(8+(k/nv)**.75*92); d=m.node_tree.nodes['on'].outputs[0]
            for f,v in((1,0.),(s,0.),(s+2,1.),(s+4,.8)): d.default_value=v; d.keyframe_insert('default_value',frame=f)
        volume((0,.8,.4),(4,4,1.),.12,(.8,.88,1.),.5); c=cam(35,2.); camrun(c,n,lambda t,u:(-.20+.055*t,-.24+.02*t,.20+.022*t),lambda t,u:(.0+.02*t,.34+.03*t,.0),lambda t,u:.50+.02*t,(.004,.004),.7)
    if shot=='h1':
        common.S.view_settings.exposure=.1; hdri('kloofendal_48d_partly_cloudy_puresky',.55,1.2); sunlamp((.62,-.30,.22),2.7,(1.,.74,.48),.03); a=bmesh.new(); box(a,(0,40,-.05),(9.4,160,.1)); obj('road',a,[tex('asphalt_04',.33,1,(.34,.34,.36),1.2)]); cc=tex('concrete_pavement',.6,1,(.9,.88,.84)); b=bmesh.new(); [box(b,(s*5.6,40,.05),(1.6,160,.2)) for s in(-1,1)]; [box(b,(s*8.5,y*17-4.4+(0 if s<0 else 6),.07),(8.,5.2,.12)) for s in(-1,1) for y in range(0,7)]; obj('walk',b,[cc]); lw=tex('withered_grass',.4,1,(.95,.86,.62),1.4)
        for s in(-1,1): X,Y=np.meshgrid(np.linspace(6.4,40,50),np.linspace(-20,120,200)); Z=.09+.05*fbm(X,Y,3.,3,int(s+3)); i=np.arange(199)[:,None]*50+np.arange(49)[None]; F=np.stack([i,i+1,i+51,i+50],-1).reshape(-1,4); F=F if s>0 else F[:,::-1]; npmesh('lawn',np.stack([X*s,Y,Z],-1).reshape(-1,3),F,lw)
        cols=((.60,.54,.44),(.52,.46,.40),(.62,.58,.50),(.50,.48,.42))
        for i in range(7): tract(-12.5,i*17,1,i,wall=cols[i%4]); tract(12.5,i*17+6,-1,i+20,wall=cols[(i+2)%4])
        r=random.Random(4); pts=[(s*(6.7+abs(r.gauss(0,2.6))),r.uniform(-3,60),.10) for _ in range(1500) for s in(r.choice((-1,1)),)]; pts=[p for p in pts if abs((p[1]-(0 if p[0]<0 else 6)+4.4+8.5)%17-8.5)>2.9]; [blades(110000,lambda X,Y:.09+X*0,*(q,q+7.5),-1.,46,(.05,.30),k_,.9,spread=1.,col=(.50,.41,.20),holes=[(-99,99,y*17-7.2+(0 if q<0 else 6),y*17-1.6+(0 if q<0 else 6)) for y in range(0,4)]) for k_,q in((3,-13.9),(4,6.4))]
        wd=(.10,.10,.10); rd=(.62,.05,.04); 
        for x,y,k in((-7.6,5.2,0),(7.6,13.4,1),(-7.7,22.6,1),(7.7,30.0,0),(-7.7,39.5,0),(7.8,47,1),(-7.8,56,1)): sign(x,y,(.10 if x<0 else -.10),[('FOR SALE',.155,rd),('BANK OWNED' if k else 'FORECLOSURE',.098,wd)])
        tr=template('tree_small_02',4.6,2,ph=True); [put_(tr,(s*8.6,y,.05),y,.9) for s,y in((-1,12),(1,20),(-1,29),(1,38),(-1,47),(1,56))]; bx=template('cardboard_box_01',.5,1,ph=True); [put_(bx,p,p[1],1.) for p in((-6.9,1.9,.1),(-7.3,2.4,.1),(-7.0,2.1,.45))]; ch=template('ArmChair_01',None,0,ph=True); put_(ch,(-6.6,3.1,.1),-1.2,1.)
        c=cam(35,5.6); camrun(c,n,lambda t,u:(-8.75+.05*t,1.35+.10*t,.46),lambda t,u:(-6.55+.05*t,12,1.62),lambda t,u:4.0-.1*t,(.012,.004),1.)
    if shot=='h2': # inside a dark home: torch beams move across the blinds
        world((.05,.075,.13),.55); wl=tex('plastered_wall',.5,1,(.50,.46,.40),.8); fl=tex('laminate_floor_02',.6,1,(.35,.28,.22)); cube('floor',(0,2,-.05),(7,8,.1),fl); cube('ceil',(0,2,2.55),(7,8,.1),wl); cube('L',(-3.0,2,1.25),(.1,8,2.6),wl); cube('Rr',(3.2,2,1.25),(.1,8,2.6),wl); wn=bmesh.new(); 
        for q in((-2.2,1.25,1.7,2.6),(2.55,1.25,1.4,2.6)): box(wn,(q[0],5.,q[1]),(q[2],.12,q[3]))
        box(wn,(.25,5.,.42),(3.25,.12,.94)); box(wn,(.25,5.,2.36),(3.25,.12,.40)); obj('back',wn,[wl]); tr=mat('trm',(.40,.38,.34),.5); [cube('f',(x,4.96,1.52),(.07,.16,1.32),tr) for x in(-1.34,1.84)]; [cube('f',(.25,4.96,z),(3.3,.16,.07),tr) for z in(.88,2.17)]
        bl=mat('blind',(.62,.59,.52),.6); t=bl.node_tree; p=P(bl); p.inputs['Transmission Weight'].default_value=0.; bb=bmesh.new(); 
        rb=random.Random(9); nx=40; CX=(-.9,.25,1.4) # each slat bowed, tilted and hung a little differently; three have been bent by a hand
        for i in range(44):
            tl=math.radians(38+rb.gauss(0,3.2)); sk=rb.gauss(0,.0022); z0=.93+i*.028+rb.gauss(0,.0012); L_=3.12+rb.gauss(0,.008); bd=(rb.uniform(-1.1,1.2),rb.choice((-1,1))*rb.uniform(.010,.020)) if i in(9,17,31) else None; rows=[]
            for k in range(nx+1):
                x=-L_/2+L_*k/nx; dc=min(abs(x+.25-c_) for c_ in CX); z=z0+sk*x-.0035*min(1.,dc/.55)**2; t2=tl
                if bd: w_=math.exp(-((x-bd[0])/.10)**2); z+=bd[1]*w_; t2+=.7*w_
                rows.append([bb.verts.new((.25+x,4.86+s_*.013*math.cos(t2),z+s_*.013*math.sin(t2)+(.0016 if s_==0 else 0))) for s_ in(-1,0,1)])
            [bb.faces.new((rows[k][j],rows[k+1][j],rows[k+1][j+1],rows[k][j+1])) for k in range(nx) for j in(0,1)]
        cd=mat('cord',(.30,.29,.26),.9); [stick((x+q_,4.86+y_,.90),(x+q_+.002,4.86+y_,2.2),.0011,cd,6) for x in CX for q_,y_ in((-.012,-.015),(.012,-.015),(0,.015))]; stick((-1.18,4.83,1.25),(-1.17,4.83,2.18),.0016,cd,6); stick((1.72,4.83,1.02),(1.71,4.83,2.18),.004,mat('wnd',(.35,.35,.33),.3),8)
        obj('blinds',bb,[bl]); [stick((x,4.86,.9),(x,4.86,2.2),.0015,tr) for x in(-.9,.25,1.4)]
        so=template('modern_arm_chair_01',None,0,ph=True); put_(so,(-1.9,3.4,0),.5); tbm=template('side_table_01',None,0,ph=True); put_(tbm,(-1.0,3.9,0),0); lp=template('potted_plant_01',None,0,ph=True); put_(lp,(2.2,4.3,0),1.); fr=mat('frame',(.05,.04,.03),.4); [cube('pic',(-2.94,y,1.55),(.03,.34,.44),fr) for y in(2.4,3.0,3.6)]; vb=tex('wood_floor_worn',.6,1,(.3,.25,.2)); cube('tv',(2.9,2.6,.95),(.05,1.2,.7),mat('tvs',(.01,.01,.012),.1))
        volume((0,2.2,1.25),(5.9,5.4,2.45),.030,(1,.97,.93),.75); 
        for k,(e,ph,x0) in enumerate(((1500,0.,-1.1),(1200,1.9,1.5))):
            l=light('SPOT',(x0,7.6,1.45),e*.62,(.86,.93,1.),.045); l.data.spot_size=math.radians(20); l.data.spot_blend=1.; l.rotation_mode='XYZ'; pr=None
            for f in range(1,n+1): tt_=(f-1)/FPS; sx=x0*.6+1.25*math.sin(tt_*1.05+ph)+.25*noise.noise(Vector((tt_*2,ph,0))); sz=1.35+.42*math.sin(tt_*.8+ph*2); l.location=(x0+.5*math.sin(tt_*.5+ph),7.6,1.45); aim(l,(sx,4.9,sz)); l.rotation_euler=l.rotation_euler if pr is None else l.rotation_euler.to_quaternion().to_euler('XYZ',pr); pr=l.rotation_euler.copy(); l.keyframe_insert('rotation_euler',frame=f); l.keyframe_insert('location',frame=f)
        fl_=light('AREA',(-2.6,-.6,2.2),16,(1.,.58,.28),.6); aim(fl_,(.2,4.4,.7)); fl2=light('AREA',(3.0,1.0,2.2),9,(.45,.62,1.),.6); aim(fl2,(-.6,4.4,.5)); light('AREA',(.25,8.,3.4),160,(1.,.60,.28),2.,(math.radians(118),0,0)); c=cam(28,2.8); camrun(c,n,lambda t,u:(.75-.03*t,.2+.10*t,1.18),lambda t,u:(.15,5,1.36),lambda t,u:4.4,(.008,.004),.8)
    if shot=='b1': # San Joaquin River and the Antioch Bridge: plain piers, one long hump
        common.S.view_settings.exposure=-.1; hdri('kloofendal_misty_morning_puresky',.55,2.4,(.80,.92,1.)); w=mat('riv',(.020,.026,.022),.05); terrain('rw',900,900,lambda X,Y:.10*fbm(X,Y,14.,4,2,.5)+.03*fbm(X,Y,2.6,3,5),w,(0,430,0)); w2=nd(w.node_tree,'Bump',{'Strength':.35,'Distance':.05,'Height':M(w.node_tree).noise(nd(w.node_tree,'TexCoord').outputs['Object'],1.7,5,.6)}); w.node_tree.links.new(w2.outputs[0],P(w).inputs['Normal'])
        for f in(1,n): bpy.data.objects['rw'].location.x=.22*(f-1)/FPS; bpy.data.objects['rw'].keyframe_insert('location',frame=f)
        cn=tex('concrete_wall_008',.12,1,(.62,.60,.56)); a=Vector((-46,40,0)); d=Vector((.60,1.,0)).normalized(); L=2400; zt=lambda s:9+32*math.exp(-((s-780)/520)**2); pb=bmesh.new(); s=-120
        nrm=Vector((-d.y,d.x,0)); q=np.arange(-160,L,8.); V=[]; prof=((-6.2,0),(6.2,0),(6.2,-.35),(3.1,-.6),(2.9,-2.7),(-2.9,-2.7),(-3.1,-.6),(-6.2,-.35)); 
        for ss in q: c0=a+d*float(ss); V+=[(*(c0+nrm*u).xy,zt(ss)+v) for u,v in prof]
        k=len(prof); i=np.arange(len(q)-1)[:,None]*k+np.arange(k)[None]; j=np.arange(len(q)-1)[:,None]*k+(np.arange(k)[None]+1)%k; npmesh('deck',np.array(V),np.stack([i,j,j+k,i+k],-1).reshape(-1,4),cn,None,(0,0,0),False)
        R_v=[]; 
        for ss in q: c0=a+d*float(ss); R_v+=[(*(c0+nrm*u).xy,zt(ss)+v) for u,v in((-6.2,0),(-6.2,.9),(-6.0,.9),(-6.0,0))]
        i=np.arange(len(q)-1)[:,None]*4+np.arange(3)[None]; npmesh('par',np.array(R_v),np.stack([i,i+1,i+5,i+4],-1).reshape(-1,4),cn,None,(0,0,0),False)
        an=math.atan2(nrm.y,nrm.x)
        for s_ in np.arange(-100,L,52.): c0=a+d*float(s_); z=zt(s_)-2.7; [cube('pier',(*(c0+nrm*o).xy,z/2-1),(2.1,1.7,z+2),cn,(0,0,an),.1) for o in(-2.6,2.6)]; cube('cap',(*c0.xy,z-.7),(8.6,2.2,1.5),cn,(0,0,an)); cube('ft',(*c0.xy,.3),(10,5,1.6),cn,(0,0,an),.2)
        far=mat('bank',(.05,.055,.05),1.); b=bmesh.new(); r=random.Random(3); [box(b,(x*14,850+r.uniform(-8,8),1.6),(15,30,r.uniform(3,9))) for x in range(-70,70)]; obj('bank',b,[far]); rd=[]
        for _ in range(420): x=r.choice((-1,1))*r.uniform(1.1,5.5) ; rd.append((x-(.2 if x>0 else 0),r.uniform(2.2,6.5)))
        rm=mat('reed',(.16,.13,.06),.8); 
        for x,y in rd: h=r.uniform(.7,2.1)*(1.1 if abs(x)>2 else .6); wire((x,y,-.2),(x+r.gauss(0,.22),y+r.gauss(0,.15),h),-.05,rm,r.uniform(.003,.007),5)
        volume((0,450,30),(1000,1000,90),.0016,(.90,.95,1.),.4); c=cam(30,5.6); camrun(c,n,lambda t,u:(0+.10*t,0,1.15+.05*t),lambda t,u:(2.+.1*t,90,8.6),lambda t,u:60,(.010,.002),.7)
    return n
