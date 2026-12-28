# 19th-century kit: board houses, hats, torches, bundles, muddy streets
from ad_kit import *
import common
MO={}
def omats():
    MO.update(b1=tex('weathered_brown_planks',.55,1,(.55,.48,.42),1.3),b2=tex('wood_planks_grey',.6,1,(.50,.46,.40),1.3),b3=tex('brown_planks_09',.5,1,(.45,.36,.30),1.3),char=grime(mat('char',(.012,.010,.009),.85),.12,30,.6),roof=tex('roof_planks',.5,1,(.35,.31,.28),1.4),beam=tex('rough_wood',.8,1,(.45,.38,.32),1.4),mud=None)
    return MO
def boards(bm,face,p,u0,u1,z0,z1,holes,r,h=.17,miss=0.,jit=.006,mi=0):
    "clapboards on a wall. face 'x+','x-','y+','y-'; p = wall plane; holes=[(a,b,za,zb)] left open"
    s=1 if face[1]=='+' else -1; z=z0; k=0
    while z<z1-.02:
        hh=min(h,z1-z); seg=[(u0,u1)]
        for a,b,za,zb in holes:
            if z+hh*.5>za and z+hh*.5<zb: seg=[q for (c,d) in seg for q in((c,min(d,a)),(max(c,b),d)) if q[1]-q[0]>.03]
        for c,d in seg:
            q=c
            while q<d-.03:
                e=min(d,q+r.uniform(2.2,4.2)); e=d if d-e<.5 else e
                if r.random()>miss: o=p+s*(.016+r.uniform(-jit,jit)); cz=z+hh/2+r.uniform(-.004,.004); mm=mi; (box(bm,(o,(q+e)/2,cz),(.026,e-q-.004,hh+.012),mm) if face[0]=='x' else box(bm,((q+e)/2,o,cz),(e-q-.004,.026,hh+.012),mm))
                q=e
        z+=h; k+=1
def trim(bm,face,p,holes,r,mi=1):
    s=1 if face[1]=='+' else -1; f=lambda u,z,w,h: box(bm,(p+s*.045,u,z),(.05,w,h),mi) if face[0]=='x' else box(bm,(u,p+s*.045,z),(w,.05,h),mi)
    for a,b,za,zb in holes: f(a-.05,(za+zb)/2,.10,zb-za+.2); f(b+.05,(za+zb)/2,.10,zb-za+.2); f((a+b)/2,zb+.06,b-a+.3,.13); (f((a+b)/2,za-.05,b-a+.3,.09) if za>.4 else None); (f((a+b)/2,(za+zb)/2,.035,zb-za) if za>.4 else None); (f((a+b)/2,(za+zb)/2,b-a,.035) if za>.4 else None)
def fireroom(col,st,n):
    "a burning room seen through holes: rolling bright and dark, brighter low down, moving"
    m,t,q,o=newmat('room'); c=nd(t,'TexCoord').outputs['Object']; g=nd(t,'SeparateXYZ',[nd(t,'TexCoord').outputs['Generated']]).outputs[2]; N=nd(t,'TexNoise',{'Vector':c,'Scale':.9,'Detail':6.,'Roughness':.62,'Distortion':.8}); N.noise_dimensions='4D'
    for f in(1,n): N.inputs['W'].default_value=(f-1)/24*1.5; N.inputs['W'].keyframe_insert('default_value',frame=f)
    k=q.mul(q.ss(N.outputs[0],.36,.70),q.sub(1.15,q.mul(g,.75))); t.links.new(nd(t,'Emission',[q.mix(q.ss(k,.1,.9),(.55,.06,.004),(1.,.42,.10)),q.mul(st,q.add(.03,q.mul(k,1.5)))]).outputs[0],o.inputs[0]); return m
def house(x,y,w,d,h,face,seed,wood='b1',burn=0.,gable=True,porch=True,balcony=False,inner=None):
    """board house. front at plane x, facing +X (face=1) or -X (face=-1); w along Y, d back from the front. burn 0..1 strips boards and chars them.
    returns the openings in world space for fires"""
    r=random.Random(seed); s=face; W=bmesh.new(); fr='x+' if s>0 else 'x-'; st=h>4.2; n=max(2,int(w/1.6)); hol=[]; pw=w/n; di=r.randrange(n)
    for i in range(n):
        c=y-w/2+(i+.5)*pw
        if i==di: hol.append((c-.46,c+.46,.12,2.15))
        else: hol.append((c-.40,c+.40,.95,2.15))
        if st: hol.append((c-.38,c+.38,3.45,4.75) if not(balcony and i==di) else (c-.44,c+.44,2.95,4.95))
    ms=burn*.30; boards(W,fr,x,y-w/2,y+w/2,.12,h,hol,r,miss=ms); trim(W,fr,x,hol,r); xb=x-s*d; side=[(x-s*(d*.35)-.4,x-s*(d*.35)+.4,1.,2.1)]+([(x-s*(d*.6)-.4,x-s*(d*.6)+.4,3.5,4.7)] if st else [])
    a,b=min(x,xb),max(x,xb)
    for f,p in(('y-',y-w/2),('y+',y+w/2)): boards(W,f,p,a,b,.12,h,side,r,miss=ms); trim(W,f,p,side,r)
    boards(W,'x-' if s>0 else 'x+',xb,y-w/2,y+w/2,.12,h,[],r,miss=ms)
    # frame seen through holes and burnt walls
    for u in np.arange(y-w/2,y+w/2+.01,w/max(2,round(w/.8))): 
        for q in(x-s*.06,xb+s*.06): box(W,(q,u,h/2),(.09,.09,h),2)
    for q in np.arange(a+.1,b,.9): [box(W,(q,u,h/2),(.09,.09,h),2) for u in(y-w/2+.06,y+w/2-.06)]
    if st: 
        for u in np.arange(y-w/2+.2,y+w/2,.7): box(W,((a+b)/2,u,2.75),(d,.06,.2),2)
    rp=1.2 if not gable else w*.36; ov=.35
    # roof: ridge runs back from the street, plank by plank
    kk=int((d+2*ov)/.24)
    for i in range(kk):
        q=a-ov+(i+.5)*(d+2*ov)/kk
        if r.random()<burn*.75: continue
        for sg in(-1,1):
            L=math.hypot(w/2+ov,rp); an=math.atan2(rp,w/2+ov); m=len(W.verts); c=(q,y+sg*(w/2+ov)/2,h+rp/2+r.uniform(-.008,.012)); W.verts.ensure_lookup_table(); box(W,(0,0,0),(.235,L,.03),3); W.verts.ensure_lookup_table(); Rm=Matrix.Rotation(-sg*an,3,'X')
            for v in W.verts[m:]: v.co=Rm@v.co+Vector(c)
    if gable:
        z=h
        while z<h+rp-.06: ww=(1-(z-h)/rp)*w/2; [box(W,(p,y,z+.08),(.026,ww*2,.18),0) for p in(x+s*.016,xb-s*.016) if r.random()>ms]; z+=.17
    for i in range(int(d/1.1)+1): 
        q=a+.1+i*1.1
        for sg in(-1,1):
            m=len(W.verts); box(W,(0,0,0),(.07,math.hypot(w/2,rp),.12),2); W.verts.ensure_lookup_table(); Rm=Matrix.Rotation(-sg*math.atan2(rp,w/2),3,'X')
            for v in W.verts[m:]: v.co=Rm@v.co+Vector((q,y+sg*w/4,h+rp/2-.09))
    if porch:
        pd=1.7; zz=2.62
        for i in range(int(w/.2)): 
            if r.random()>ms*.7: box(W,(x+s*pd/2,y-w/2+.1+i*.2,zz-.0+r.uniform(-.01,.01)),(pd+.2,.19,.03),3)
        for i in range(n+1): box(W,(x+s*(pd-.08),y-w/2+.06+i*(w-.12)/n,zz/2),(.10,.10,zz),1)
        box(W,(x+s*(pd-.08),y,zz-.1),(.08,w,.14),1)
        for i in range(int(pd/.2)+1): box(W,(x+s*(.1+i*.2),y,.16+r.uniform(-.008,.008)),(.19,w,.04),4)
        if balcony and st:
            box(W,(x+s*(pd-.08),y,3.55),(.06,w,.06),1)
            for i in range(int(w/.16)): box(W,(x+s*(pd-.08),y-w/2+.08+i*.16,3.1),(.03,.03,.9),1)
            for i in range(n+1): box(W,(x+s*(pd-.08),y-w/2+.06+i*(w-.12)/n,3.9),(.09,.09,2.5),1)
            for i in range(int(w/.2)): (box(W,(x+s*pd/2,y-w/2+.1+i*.2,5.15),(pd+.3,.19,.03),3) if r.random()>ms else None)
    ch=MO['char']; wd=MO[wood]; o=obj('house',W,[ch if burn>.55 else wd,MO['beam'] if burn<.5 else ch,ch if burn>.2 else MO['beam'],MO['roof'] if burn<.5 else ch,MO['beam']])
    if inner: # dim glow behind the openings
        cube('in',((a+b)/2,y,h*.5),(d*.6,w*.7,h*.8),emitmat('inn',*inner[:2]) if len(inner)<3 else fireroom(*inner))
    return [(x,(p[0]+p[1])/2,p[2],p[3]) for p in hol],o
HAT=dict(slouch=('hatold',.40),leather=('hatleather',.42),bowler=('bowler',.33),cone=('hatcon',.50))
def hat(a,av,kind,dark=(.35,.32,.30),tilt=0):
    a["hat"]=1
    n,sz=HAT[kind]; T=template(n,sz,0); darken_all([m for x in T[0] for m in x[3]],dark); z,x,y,dy,dx=headtop(av); H=T[1].z; drop={'slouch':.115,'leather':.125,'bowler':.12,'cone':.235}[kind]; return wear(a,av,'Bip01 Head',T,Matrix.Translation((x,y+.005,z-drop))@Matrix.Rotation(math.radians(tilt),4,'X'))
def blob(name,m,sz,seed=1,rough=.18,sub=4):
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1); o_=Vector((seed*3.7,seed*1.3,0))
    for v in b.verts: d=v.co.normalized(); k=1+rough*noise.fractal(d*1.6+o_,1.,2.,4)+.06*math.sin(d.x*9+seed)*(1-abs(d.z)); v.co=Vector((d.x*sz[0],d.y*sz[1],d.z*sz[2]))*k
    o=obj(name,b,[m]); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
def bundle(a,av,seed=1,m=None):
    "cloth bundle carried on the back"
    m=m or MO.setdefault('cloth',tex('rough_wood',1.,1,(.32,.29,.24),.2)) ; c=mat('clothb',random.Random(seed).choice(((.13,.12,.10),(.05,.06,.09),(.16,.10,.06),(.20,.18,.15))),.95); o=blob('bundle',c,(.23,.17,.22),seed); p=rest(av,'Bip01 Spine2'); o.location=(p.x,p.y+.30,p.z+.06); bpy.context.view_layer.update(); o.matrix_basis=o.matrix_basis.copy(); return wear(a,av,'Bip01 Spine2',o,Matrix())
def queue(a,av):
    "braided hair worn down the back, as Qing subjects were required to"
    z,x,y,dy,dx=headtop(av); m=MO.setdefault('hair',mat('hair',(.008,.007,.007),.45)); pts=[(x+.004*math.sin(i*2.2),y+dy*.42+.02*math.sin(i*.18)+(.012*i if i<5 else .06),z-.12-i*.025,(.014-.0002*i,.012,.017)) for i in range(26)]; o=scatter('queue',pts,m,sub=2); return wear(a,av,'Bip01 Spine2',o,Matrix())
def torch(a,av,side='R',e=60,n=1,frame0=30,h=.55,up=None):
    "burning torch gripped in the hand"
    p=rest(av,f'Bip01 {side} Hand'); s=-1 if side=='R' else 1; q=rest(av,f'Bip01 {side} Finger1') if f'Bip01 {side} Finger1' in avatar(av)['names'] else p; g=(p+q)/2; m=MO.setdefault('stk',tex('rough_wood',1.5,1,(.4,.3,.22),1)); st=stick(g+Vector((0,.22,-.02)),g+Vector((0,-.42,.02)),.016,m,8); st2=blob('rag',MO['char'],(.045,.045,.07),3,.3,3); st2.location=g+Vector((0,-.45,.02)); bpy.context.view_layer.update()
    for o in(st,st2): wear(a,av,f'Bip01 {side} Hand',o,Matrix())
    tip=link(bpy.data.objects.new('tip',None)); tip.location=g+Vector((0,-.47,.02)); bpy.context.view_layer.update(); wear(a,av,f'Bip01 {side} Hand',tip,Matrix()); return tip
def torch_flame(tip,n,e=70,h=.62,seed=0,C=(0,0,1.6)):
    "flame card and flickering light that stay upright above a moving torch tip"
    S=common.S; ov=flame('camp',(0,0,0),h,25+(seed*37)%60,n,C,st=4.2,hot=.7,sx=.62,flip=bool(seed%2)); l=light('POINT',(0,0,0),e,(1.,.50,.18),.08)
    for f in range(1,n+1):
        S.frame_set(f); p=tip.matrix_world.translation; ov.location=p-Vector((0,0,h*.10)); d=Vector(C)-p; ov.rotation_euler.z=math.atan2(d.y,d.x)+math.pi/2; l.location=p+Vector((0,0,.18)); l.data.energy=e*(1+.35*noise.noise(Vector((f*.31,seed,0)))); ov.keyframe_insert('location',frame=f); l.keyframe_insert('location',frame=f); l.data.keyframe_insert('energy',frame=f)
    S.frame_set(1); return ov,l
def mudstreet(w=5.2,y0=-12,y1=75,seed=2,depth=.10,nx=170,ny=900,wetlevel=-.035,tint=(.52,.44,.38)):
    "rutted street with standing water in the ruts"
    x=np.linspace(-w-9,w+9,nx); y=np.linspace(y0,y1,ny); X,Y=np.meshgrid(x,y); wob=.35*np.sin(Y*.09)+.2*np.sin(Y*.23+1); r=0
    for c in(-1.55,-.35,.75,1.95): r=r-np.exp(-((X-c-wob*(1 if c<0 else .6))/.13)**2)*(.55+.45*np.sin(Y*.4+c*3))
    Z=depth*(.55*r+.42*fbm(X,Y,2.6,5,seed)+.12*fbm(X,Y,.35,3,seed+1)); Z=np.where(np.abs(X)>w,Z*np.exp(-(np.abs(X)-w)*1.5),Z); i=np.arange(ny-1)[:,None]*nx+np.arange(nx-1)[None]; F=np.stack([i,i+1,i+nx+1,i+nx],-1).reshape(-1,4); m=tex('brown_mud_03',.35,1,tint,1.5); t=m.node_tree; q=M(t); p=P(m); g=nd(t,'NewGeometry'); s=nd(t,'SeparateXYZ',[g.outputs['Position']]); wt=q.ss(s.outputs[2],wetlevel+.05,wetlevel+.0); rl=p.inputs['Roughness'].links[0].from_socket; t.links.new(q.sub(rl,q.mul(wt,.45)),p.inputs['Roughness']); npmesh('mud',np.stack([X,Y,Z],-1).reshape(-1,3),F,m)
    wm=mat('water',(.02,.016,.012),.04); b=bmesh.new(); bmesh.ops.create_grid(b,x_segments=1,y_segments=1,size=1); [setattr(v,'co',Vector((v.co.x*(w+2),(y0+y1)/2+v.co.y*(y1-y0)/2,wetlevel))) for v in b.verts]; o=obj('puddle',b,[wm]); t=wm.node_tree; q=M(t); c=nd(t,'TexCoord').outputs['Object']; bp_=nd(t,'Bump',{'Strength':.12,'Distance':.01,'Height':q.noise(c,14.,3,.5)}); t.links.new(bp_.outputs[0],P(wm).inputs['Normal'])
    def gz(a,b,r=0.):
        "height of the mud under a foot or a prop: the highest point within r metres, so nothing sinks and nothing hangs"
        ix=lambda v:int(np.clip(round((v-x[0])/(x[-1]-x[0])*(nx-1)),0,nx-1)); iy=lambda v:int(np.clip(round((v-y0)/(y1-y0)*(ny-1)),0,ny-1)); return float(Z[iy(b-r):iy(b+r)+1,ix(a-r):ix(a+r)+1].max())
    MO['gz']=gz; return MO['gz']
def skydusk(top,mid,low,st=1.,k1=5.,cl=.5,sc=2.2):
    "graded sky with broken cloud"
    t=S_().world.node_tree; bg=bgnode(); q=M(t); g=nd(t,'TexCoord').outputs['Generated']; s=nd(t,'SeparateXYZ',[g]); z=q.m('MAXIMUM',s.outputs[2],0.); mp=nd(t,'Mapping',[g]); mp.inputs['Scale'].default_value=(1,1,3.2); n=q.noise(mp.outputs[0],sc,7,.58); k=q.exp(q.mul(z,-k1)); c=q.mix(k,q.mix(q.ss(n,.38,.68),top,mid),q.mix(q.ss(n,.35,.65,0.,cl),low,mid)); t.links.new(c,bg.inputs[0]); bg.inputs[1].default_value=st

def lathe(name,prof,m,folds=0,amp=.0,seed=1,nu=96,grow=1.):
    "cloth of revolution: prof=[(z,rx,ry,cx,cy)] top to bottom, folds deepen toward the hem"
    k=len(prof); th=np.linspace(0,2*math.pi,nu,endpoint=False); V=[]
    P_=np.array(prof,float); u=np.linspace(0,k-1,k*7); Q=np.stack([np.interp(u,range(k),P_[:,j]) for j in range(5)],-1)
    for i,(z,rx,ry,cx,cy) in enumerate(Q):
        w=(i/len(Q))**grow; f=1+amp*w*(np.sin(folds*th+seed)*.6+np.sin((folds*1.7//1)*th+seed*2.3)*.4)+.02*w*np.sin(3*th+seed+i*.1); V.append(np.stack([cx+rx*np.cos(th)*f,cy+ry*np.sin(th)*f,np.full(nu,z)+.012*w*np.sin(5*th+seed)],-1))
    n=len(Q); a=np.arange(n-1)[:,None]*nu+np.arange(nu)[None]; b=np.arange(n-1)[:,None]*nu+(np.arange(nu)[None]+1)%nu; F=np.stack([a,b,b+nu,a+nu],-1).reshape(-1,4); return npmesh(name,np.concatenate(V),F,m)
def cloth(col,seed=1):
    m=mat('cl',col,.93); t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; p.inputs['Sheen Weight'].default_value=.25; n=q.noise(c,2.+seed*.2,3,.5); t.links.new(q.mix(q.ss(n,.25,.75),tuple(v*.86 for v in col),tuple(min(1,v*1.10) for v in col)),p.inputs['Base Color']); b=nd(t,'Bump',{'Strength':.35,'Distance':.01,'Height':q.noise(c,140.,2,.5)}); t.links.new(b.outputs[0],p.inputs['Normal']); return m
def dress(a,av,skirt=(.10,.08,.09),shawl=(.16,.13,.11),bonnet=(.5,.46,.38),seed=1,hoop=1.,loose=1.):
    "1850s to 1870s dress over an actor who stands still or walks slowly: long skirt, shawl, bonnet"
    p=rest(av,'Bip01 Pelvis'); s2=rest(av,'Bip01 Spine2'); hz=p.z+.10; import ad_cloth as CL; ms_=next(q['ms'] for q in CAST if q['a']==a); g_=CL.garment(a,ms_,av,'skirt',cloth(skirt,seed),a['n'],seed,hoop,loose); g2_=CL.garment(a,ms_,av,'shawl',cloth(shawl,seed+3),a['n'],seed,hoop,loose) if shawl else 1
    if not g_: o=lathe('skirt',[(hz+.05,.145,.115,p.x,p.y),(hz-.05,.20*hoop,.175*hoop,p.x,p.y+.01),(hz-.35,.30*hoop,.29*hoop,p.x,p.y+.03),(.45,.38*hoop,.38*hoop,p.x,p.y+.05),(.02,.44*hoop,.45*hoop,p.x,p.y+.06)],cloth(skirt,seed),17,.10,seed); wear(a,av,'Bip01 Pelvis',o,Matrix())
    if not g2_: nz=rest(av,'Bip01 Neck').z; k_=loose; w=lathe('shawl',[(nz+.045,.072,.080,p.x,s2.y+.005),(nz+.008,.130*k_,.115*k_,p.x,s2.y+.015),(nz-.035,.215*k_,.150*k_,p.x,s2.y+.02),(nz-.16,.262*k_,.190*k_,p.x,s2.y+.025),(nz-.34,.285,.215,p.x,s2.y+.03),(nz-.56,.300,.240,p.x,s2.y+.035)],cloth(shawl,seed+3),11,.07,seed+1); wear(a,av,'Bip01 Spine2',w,Matrix())
    if 0: # (replaced by real hair) a knotted bun in a dark net, over the avatar's modern hair tie
        z,x,y,dy,dx=headtop(av); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=18,radius=1); [setattr(v,'co',Vector((v.co.x*.044,v.co.y*.035,v.co.z*.040))*(1+.05*noise.noise(v.co*3.))) for v in b.verts]
        m=mat('net',(.020,.014,.010),.62); t=m.node_tree; q=M(t); bp_=nd(t,'Bump',{'Strength':.5,'Distance':.004,'Height':q.noise(nd(t,'TexCoord').outputs['Object'],90.,3,.6)}); t.links.new(bp_.outputs[0],P(m).inputs['Normal']); o=obj('bun',b,[m]); [setattr(q_,'use_smooth',True) for q_ in o.data.polygons]; o.location=(x,y+.106,z-.158); bpy.context.view_layer.update(); wear(a,av,'Bip01 Head',o,Matrix())
    if bonnet:
        a['cover']=1; z,x,y,dy,dx=headtop(av); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=36,v_segments=20,radius=1)
        for v in b.verts: d=v.co.copy(); fr=max(0,-d.y); v.co=Vector((d.x*(.090+.030*fr),d.y*(.135+.02*fr)+.018,d.z*(.120+.02*fr)-.055*max(0,d.y)*(d.z<0)))
        [b.faces.remove(f) for f in [f for f in b.faces if f.calc_center_median().y<-.085]]
        o=obj('bonnet',b,[cloth(bonnet,seed+5)]); [setattr(q,'use_smooth',True) for q in o.data.polygons]; o.location=(x,y,z-.105); bpy.context.view_layer.update(); wear(a,av,'Bip01 Head',o,Matrix())
def townsman(n,av,cl,loc,yaw,ph,h='slouch',tint=(.30,.27,.25),fn=None,e=(.25,.22,.2)): a,ms=person(av,cl,loc,math.radians(yaw),n,ph,tint=tint,fn=fn); (hat(a,av,h,e) if h else None); return a,ms
def lady(n,loc,yaw,ph,seed=1,av='Female_Adult_09',sk=(.10,.08,.09),sh=(.16,.13,.11),bo=(.5,.46,.38),cl='f_idle_neutral_01',fn=None,loose=1.): a,ms=person(av,cl,loc,math.radians(yaw),n,ph,tint=(.25,.2,.2),fn=fn); dress(a,av,sk,sh,bo,seed,1.,loose); return a,ms
def drygrass(k=1.,tuft=0):
    "cured summer grass: straw, with darker folds and cattle-worn earth"
    m=tex('withered_grass',.16,1,(.66*k,.52*k,.27*k),1.3); t=m.node_tree; q=M(t); p=P(m); g=nd(t,'NewGeometry'); pos=g.outputs['Position']; b=p.inputs['Base Color'].links[0].from_socket; n=q.noise(pos,.018,6,.62); n2=q.noise(pos,.16,5,.65); s=nd(t,'SeparateXYZ',[g.outputs['Normal']]); sl=q.ss(s.outputs[2],.80,.97); c=q.mix(q.ss(n,.42,.60),b,q.mix(1.,b,(.62,.60,.46),'MULTIPLY')); c=q.mix(q.mul(q.ss(n2,.52,.68),.55),c,q.mix(1.,c,(.60,.52,.42),'MULTIPLY')); c=q.mix(q.sub(1.,sl),c,q.mix(1.,c,(.66,.60,.52),'MULTIPLY')); c=(lambda a_,b_:q.mix(q.mul(q.ss(q.noise(pos,.55,6,.72),.46,.62),tuft),q.mix(q.mul(q.ss(q.noise(pos,3.2,4,.7),.44,.60),tuft*.8),a_,q.mix(1.,a_,(.50,.47,.38),'MULTIPLY')),q.mix(1.,a_,(.52,.52,.36),'MULTIPLY')))(c,None) if tuft else c; t.links.new(c,p.inputs['Base Color']); return m
def hills(m,seed=3,h=30,size=900,n=300,flat=26,trees=70,loc=(0,0,0),cone=(20,160),keep=None,roll=0):
    "rolling, gullied summer hills beyond a flat near ground, with scattered oaks"
    def fn(X,Y):
        if roll: d=np.clip((np.hypot(X,Y)-flat)/230,0,1); b=fbm(X,Y,210.,3,seed,.40); rv=np.abs(fbm(X,Y,95.,3,seed+7,.45)); return h*d**1.15*(.95+.24*b-.10*np.exp(-(rv/.22)**2))+.45*fbm(X,Y,11.,5,seed+2,.55)*np.clip(d*4+.12,0,1)+.06*fbm(X,Y,1.1,3,seed+4)
        d=np.clip((np.hypot(X,Y)-flat)/190,0,1); b=fbm(X,Y,170.,4,seed,.42); rg=1-np.abs(fbm(X,Y,62.,4,seed+7,.5))*1.6; return h*d**1.25*(.62+.62*b+.13*rg)+.35*fbm(X,Y,9.,4,seed+2,.5)*np.clip(d*4+.12,0,1)+.05*fbm(X,Y,1.1,3,seed+4)
    terrain('hills',size,n,fn,m,loc)
    if trees:
        tr=template('island_tree_01',7.5,2,ph=True,keep=lambda o:o.matrix_world.translation.x>-4); darken_all([q for x in tr[0] for q in x[3]],(.42,.46,.30)); r=np.random.default_rng(seed); k=0
        while k<trees:
            an=math.radians(r.uniform(*cone)); R_=r.uniform(flat+22,330); x,y=R_*math.cos(an),R_*math.sin(an)
            if keep and not keep(x,y): continue
            if float(fbm(np.array([[x]]),np.array([[y]]),90.,3,seed+20,.5)[0,0])<.02 and r.random()<.8: k+=.2; continue
            z=float(fn(np.array([[x]]),np.array([[y]]))[0,0]); put_(tr,(x+loc[0],y+loc[1],z+loc[2]-.3),r.uniform(0,6),(lambda s:(s*1.5,s*1.5,s))(r.uniform(.7,1.3))); k+=1
    return fn
def log(a,b,r,m,seed):
    "peeled log: slightly bent and knobbly"
    a,b=Vector(a),Vector(b); n=14; k=12; ax=(b-a).normalized(); u=ax.orthogonal().normalized(); v=ax.cross(u); bm=bmesh.new(); R0=[]
    for i in range(n+1):
        t=i/n; c=a.lerp(b,t)+u*.02*math.sin(t*3+seed)+v*.015*math.sin(t*5+seed*2); R0.append([bm.verts.new(c+(u*math.cos(q*6.283/k)+v*math.sin(q*6.283/k))*r*(1+.12*noise.noise(Vector((q*.6+seed,t*4,seed))))) for q in range(k)])
    for i in range(n):
        for q in range(k): bm.faces.new((R0[i][q],R0[i][(q+1)%k],R0[i+1][(q+1)%k],R0[i+1][q]))
    bm.faces.new(R0[0][::-1]); bm.faces.new(R0[-1]); o=obj('log',bm,[m]); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o

def blades(n,zf,x0,x1,y0,y1,h=(.12,.5),seed=1,near=1.,holes=(),col=(.52,.39,.18),spread=.30):
    "standing dry grass as real blades, thick near the lens and in patches"
    r=np.random.default_rng(seed); m=mat('straw',col,.75); t=m.node_tree; q=M(t); p=P(m); pos=nd(t,'NewGeometry').outputs['Position']; s_=nd(t,'NewGeometry').outputs['Random Per Island']; t.links.new(q.mix(s_,tuple(v*.55 for v in col),tuple(min(1,v*1.35) for v in col)),p.inputs['Base Color'])
    y=y0+(y1-y0)*r.random(n)**(1+near); x=x0+(x1-x0)*r.random(n); w=x0+(x1-x0)*.5; x=w+(x-w)*(spread+(1-spread)*(y-y0)/(y1-y0)); pt=fbm(x[None],y[None],2.4,4,seed+3,.6)[0]; k=pt>r.normal(-.25,.35,n)
    for a,b,c,d in holes: k&=~((x>a)&(x<b)&(y>c)&(y<d))
    x,y,pt=x[k],y[k],pt[k]; n=len(x); z=zf(x[None],y[None])[0]-.015; H=(h[0]+(h[1]-h[0])*r.random(n)**2.2)*np.clip(.75+.5*pt,.35,1.4); a=r.random(n)*6.283; l=r.normal(0,.28,n)*H+.10*H; l2=r.normal(0,.22,n)*H; wd=.0022+.0022*r.random(n)+.00025*y; dx,dy=np.cos(a)*wd,np.sin(a)*wd; V=[]
    for u,ww in((0,1.),(.5,.8),(1.,.12)): bx=x+l*u*u; by=y+l2*u*u; bz=z+H*u*(1-.12*u); V+=[np.stack([bx-dx*ww,by-dy*ww,bz],-1),np.stack([bx+dx*ww,by+dy*ww,bz],-1)]
    V=np.stack(V,1).reshape(-1,3); i=np.arange(n)[:,None]*6; F=np.concatenate([i+np.array([[0,1,3,2]]),i+np.array([[2,3,5,4]])]); return npmesh('blades',V,F,m,None,(0,0,0),False)
