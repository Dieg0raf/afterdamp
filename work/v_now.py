# version 2: 1980, 2008, 2020, 2023 and the last places. No person close.
from v_kit import *
from v_edl import NEED
import ad_now as AN, ad_school as AS, ad_syc as SY, ad_river as AR
FONT='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def maple():
    "a sprung court floor: strips 57 mm wide and a metre or so long, each its own tone, varnish worn dull where people run, scuffed"
    m,t,q,o=newmat('maple'); g=nd(t,'NewGeometry').outputs['Position']; s=nd(t,'SeparateXYZ',[g]); W=.0572; u=q.div(s.outputs[0],W); iu=q.m('FLOOR',u); fu=q.sub(u,iu); wn=nd(t,'TexWhiteNoise',noise_dimensions='1D'); t.links.new(iu,wn.inputs['W']); r1=wn.outputs[0]; v=q.add(q.div(s.outputs[1],1.15),q.mul(r1,7.)); iv=q.m('FLOOR',v); fv=q.sub(v,iv); w2=nd(t,'TexWhiteNoise',noise_dimensions='2D'); t.links.new(nd(t,'CombineXYZ',[iu,iv,0.]).outputs[0],w2.inputs['Vector']); r2=w2.outputs[0]
    gr=q.noise(nd(t,'Mapping',[nd(t,'VectorMath',[g,nd(t,'CombineXYZ',[0.,q.mul(r2,40.),0.]).outputs[0]]).outputs[0],None,None,(60.,2.2,1.)]).outputs[0],1.6,7,.66); col=q.mix(r2,(.30,.165,.070),(.47,.285,.135)); col=q.mix(q.mul(q.ss(gr,.42,.70),.55),col,(.20,.10,.042)); sm=q.m('MAXIMUM',q.ss(q.m('ABSOLUTE',q.sub(fu,.5)),.478,.497),q.ss(q.m('ABSOLUTE',q.sub(fv,.5)),.4985,.4998)); col=q.mix(q.mul(sm,.8),col,(.045,.022,.010)); n=q.noise(g,.55,6,.62); sc=nd(t,'TexNoise',{'Vector':nd(t,'Mapping',[g,None,(0,0,.7),(2.2,26.,1.)]).outputs[0],'Scale':1.3,'Detail':6.}).outputs[0]; sk=q.ss(sc,.64,.72); col=q.mix(q.mul(sk,.30),col,(.10,.070,.045))
    ro=q.add(q.add(.085,q.mul(q.ss(n,.38,.66),.20)),q.add(q.mul(sk,.22),q.mul(q.noise(g,34.,4,.6),.05))); p=nd(t,'BsdfPrincipled',{'Base Color':col,'Roughness':ro}); bp=nd(t,'Bump',{'Strength':.22,'Distance':.0006,'Height':q.sub(q.mul(r2,.35),q.mul(sm,.6))}); t.links.new(bp.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o.inputs[0]); return m
def ball(R_=.121):
    "a leather basketball, own model: eight panels, seams sunk into the surface, round raised pebbles, worn smooth and dirty where it has been held. no maker's marks"
    m=mat('bball',(.30,.105,.035),.62); t=m.node_tree; q=M(t); p=P(m); c=nd(t,'TexCoord').outputs['Object']; nc=nd(t,'VectorMath',[c],operation='NORMALIZE').outputs[0]; s=nd(t,'SeparateXYZ',[nc]); x,y,z=s.outputs[0],s.outputs[1],s.outputs[2]; ab=lambda v:q.m('ABSOLUTE',v)
    cv=q.sub(ab(y),q.add(.56,q.mul(q.mul(x,x),-.10))); d=q.m('MINIMUM',q.m('MINIMUM',ab(x),ab(z)),ab(cv)); seam=q.ss(d,.020,.029)
    from mathutils import Quaternion; k=np.arange(27000)+.5; ph=np.arccos(1-2*k/27000); th=math.pi*(1+5**.5)*k; jit=np.random.default_rng(3).normal(0,.0011,(27000,3)); PP=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],-1)+jit # one point for every pebble, spread evenly over the ball
    X,Y,Z=PP.T; dd=np.minimum(np.minimum(np.abs(X),np.abs(Z)),np.abs(np.abs(Y)-(.56-.10*X*X))); PP=PP[dd>.034]
    wr=q.noise(c,14.,7,.65); worn=q.ss(q.noise(c,9.,4,.6),.42,.66); fine=q.noise(c,420.,4,.6)
    b=nd(t,'Bump',{'Strength':.35,'Distance':.0006,'Height':fine}); t.links.new(b.outputs[0],p.inputs['Normal'])
    col=q.mix(seam,(.010,.009,.008),q.mix(q.ss(wr,.36,.66),(.33,.115,.040),(.165,.058,.024))); col=q.mix(q.mul(worn,q.mul(seam,.40)),col,(.085,.045,.026)); t.links.new(col,p.inputs['Base Color']); t.links.new(q.add(.40,q.mul(wr,.30)),p.inputs['Roughness'])
    U,Vv=720,360; a=np.linspace(0,2*np.pi,U+1)[:-1]; e=np.linspace(0,np.pi,Vv); A,E_=np.meshgrid(a,e); N_=np.stack([np.cos(A)*np.sin(E_),np.sin(A)*np.sin(E_),np.cos(E_)],-1); x_,y_,z_=N_[...,0],N_[...,1],N_[...,2]; ds=np.minimum(np.minimum(np.abs(x_),np.abs(z_)),np.abs(np.abs(y_)-(.56-.10*x_*x_))); g_=np.clip((ds-.012)/.022,0,1); g_=g_*g_*(3-2*g_); rad=R_*(1-.0125*(1-g_)+.0016*np.exp(-((ds-.045)/.016)**2)) # the seam is a real groove with soft shoulders
    i=np.arange(Vv-1)[:,None]*U+np.arange(U)[None]; j=np.arange(Vv-1)[:,None]*U+(np.arange(U)[None]+1)%U; o=npmesh('ball',(N_*rad[...,None]).reshape(-1,3),np.stack([i,i+U,j+U,j],-1).reshape(-1,4),m,None,(0,0,0),True)
    # the pebbles themselves, flattened domes, merged into one mesh and parented to the ball
    h0=np.array([[math.cos(k_*1.0472),math.sin(k_*1.0472)] for k_ in range(6)]); rp=.00150; ax=np.cross(PP,np.array([.31,.77,.56])); ax/=np.linalg.norm(ax,axis=1)[:,None]; ay=np.cross(PP,ax); sz=np.random.default_rng(5).uniform(.80,1.14,len(PP))[:,None]*rp
    ring=lambda f,z0:PP[:,None]*(R_*1.0012+z0)+(ax[:,None]*h0[None,:,:1]+ay[:,None]*h0[None,:,1:])*sz[:,None]*f
    VV=np.concatenate([ring(1.,-.00012),ring(.74,.00052),PP[:,None]*(R_*1.0012+.00072)],1); n_=len(PP); base=np.arange(n_)[:,None]*13; k6=np.arange(6); q4=np.stack([k6,(k6+1)%6,(k6+1)%6+6,k6+6],-1); f4=(base[:,:,None]+q4[None]).reshape(-1,4); f3=(base[:,:,None]+np.stack([k6+6,(k6+1)%6+6,np.full(6,12),np.full(6,12)],-1)[None]).reshape(-1,4)
    me=bpy.data.meshes.new('peb'); me.from_pydata(VV.reshape(-1,3).tolist(),[],f4.tolist()+[tuple(f[:3]) for f in f3.tolist()]); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); pb=link(bpy.data.objects.new('peb',me)); pb.parent=o; return o
def label(txt,loc,rot,size,w,h,paper=(.40,.33,.22),font='/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf'):
    "an old index card written on with a marker, gone soft and bowed, held by one strip of yellowed tape"
    e=link(bpy.data.objects.new('lb',None)); e.location=loc; e.rotation_euler=rot; r=random.Random(5)
    bow=lambda u,v:-.0008-.0125*max(0,(u+v-1.22)/.78)**1.7-.0075*max(0,((1-u)+(1-v)-1.25)/.75)**2-.0030*max(0,(u+(1-v)-1.45)/.55)**2-.0016*(.5+.5*math.sin(u*7.+v*2.))*(.3+v*.5)-.0008*noise.noise(Vector((u*6,v*4,2)))-.0030*math.exp(-abs(u-.315-.02*v)/.018)-.0024*max(0,.315-u)
    pm=mat('lbp',paper,.92); t=pm.node_tree; q=M(t); c=nd(t,'TexCoord').outputs['Object']; uv=nd(t,'SeparateXYZ',[c]); ed=q.m('MAXIMUM',q.ss(q.m('ABSOLUTE',uv.outputs[0]),w*.36,w*.52),q.ss(q.m('ABSOLUTE',uv.outputs[2]),h*.30,h*.54)); n1=q.noise(c,30.,8,.7); n2=q.noise(c,9.,6,.65); st=q.ss(q.add(q.mul(n2,.7),q.mul(ed,.38)),.42,.78); col=q.mix(q.ss(n1,.40,.70),paper,tuple(v*.74 for v in paper)); fib=q.noise(nd(t,'Mapping',[c,None,(0,.6,0),(260.,1.,1500.)]).outputs[0],1.,4,.7); fib2=q.noise(nd(t,'Mapping',[c,None,(0,-.9,0),(300.,1.,1700.)]).outputs[0],1.,4,.7); col=q.mix(q.mul(q.ss(q.m('MAXIMUM',fib,fib2),.56,.70),.42),col,tuple(v*.62 for v in paper)); cre=q.ss(q.m('ABSOLUTE',q.add(q.sub(uv.outputs[0],w*(.315-.5)),q.add(q.mul(uv.outputs[2],-.02*w/h),q.mul(q.sub(q.noise(c,300.,3,.6),.5),.0010)))),.0013,.0002); col=q.mix(q.mul(cre,.55),col,tuple(min(1,v*1.45) for v in paper)); col=q.mix(q.mul(st,.42),col,(paper[0]*.52,paper[1]*.42,paper[2]*.30)); ring=q.mul(q.ss(q.m('ABSOLUTE',q.sub(q.add(nd(t,'VectorMath',[c,(w*.34,0,-h*.26)],operation='DISTANCE').outputs['Value'],q.mul(q.sub(n2,.5),.010)),.023)),.0024,.0003),q.ss(q.noise(c,38.,4,.6),.46,.62)); col=q.mix(q.mul(ring,q.mul(n1,.55)),col,(paper[0]*.40,paper[1]*.28,paper[2]*.16)); t.links.new(col,P(pm).inputs['Base Color']); bp=nd(t,'Bump',{'Strength':.6,'Distance':.0006,'Height':q.add(q.noise(c,420.,6,.75),q.mul(fib,.6))}); t.links.new(bp.outputs[0],P(pm).inputs['Normal'])
    lb=bmesh.new(); nx,ny=64,34; NZ=lambda a_,b_:.0011*noise.noise(Vector((a_*.13,b_,0))); G=[[lb.verts.new((-w/2+w*i/nx+(NZ(j,1+i) if i in(0,nx) else 0),bow(i/nx,j/ny),-h/2+h*j/ny+(NZ(i,90+j) if j in(0,ny) else 0))) for i in range(nx+1)] for j in range(ny+1)]; [lb.faces.new((G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i])) for j in range(ny) for i in range(nx)]; a=obj('lbp',lb,[pm]); [setattr(f_,'use_smooth',True) for f_ in a.data.polygons]; a.parent=e
    tp,t,q,o_=newmat('tape'); c=nd(t,'TexCoord').outputs['Object']; wr=q.noise(nd(t,'Mapping',[c,None,None,(1.,1.,4.)]).outputs[0],120.,5,.6); gl=nd(t,'BsdfPrincipled',{'Base Color':q.mix(q.ss(wr,.35,.7),(.36,.24,.085),(.24,.145,.045)),'Roughness':q.add(.16,q.mul(wr,.25))}); bp=nd(t,'Bump',{'Strength':.5,'Distance':.0008,'Height':wr}); t.links.new(bp.outputs[0],gl.inputs['Normal']); mx=nd(t,'MixShader',[q.add(.30,q.mul(q.ss(wr,.4,.7),.30)),nd(t,'BsdfTransparent',[(.86,.74,.50,1)]).outputs[0],gl.outputs[0]]); t.links.new(mx.outputs[0],o_.inputs[0])
    tb=bmesh.new(); TL,TW=.074,.019; an=.74; ca,sa=math.cos(an),math.sin(an); nn=26; mm=9; T_=[]
    for i in range(nn+1):
        row=[]
        for j in range(mm+1):
            x_=(i/nn-.5)*TL+((.0010*noise.noise(Vector((j*.9,i,4)))+.0014*math.sin(j*.55+i)) if i in(0,nn) else 0); z_=(j/mm-.5)*TW; X_=-w*.445+x_*ca-z_*sa; Z_=h*.40+x_*sa+z_*ca; on=abs(X_)<w/2 and abs(Z_)<h/2; row.append(tb.verts.new((X_,(bow(X_/w+.5,min(1,Z_/h+.5))-.0004 if on else -.0026)-.0005*abs(noise.noise(Vector((x_*160,z_*60,3)))),Z_)))
        T_.append(row)
    [tb.faces.new((A[j],B[j],B[j+1],A[j+1])) for A,B in zip(T_,T_[1:]) for j in range(mm)]; to=obj('tape',tb,[tp]); to.parent=e; [setattr(f_,'use_smooth',True) for f_ in to.data.polygons]
    cu=bpy.data.curves.new('tx','FONT'); cu.body=txt; cu.size=size*1.12; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.font=bpy.data.fonts.load(font,check_existing=True); cu.resolution_u=8; o=link(bpy.data.objects.new('tx',cu)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    b=bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b,faces=b.faces[:]); bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=3,use_grid_fill=True)
    for v in b.verts: x_,z_=v.co.x,v.co.y; x_,z_=x_*math.cos(.035)-z_*math.sin(.035),x_*math.sin(.035)+z_*math.cos(.035)-.001+.0021*math.sin(x_*62+1.); x_+=z_*.10*math.sin(x_*85)+.0008*noise.noise(Vector((x_*150,z_*150,2))); z_+=.0008*noise.noise(Vector((x_*150,z_*150,9))); v.co=Vector((x_+.0002*noise.noise(Vector((x_*900,z_*900,0))),bow(x_/w+.5,z_/h+.5)-.00025,z_+.0002*noise.noise(Vector((x_*900,z_*900,5)))))
    im=mat('ink',(.020,.022,.040),.55); t2=im.node_tree; q2=M(t2); c2=nd(t2,'TexCoord').outputs['Object']; dn=q2.noise(nd(t2,'Mapping',[c2,None,(0,.5,0),(1.,1.,.25)]).outputs[0],150.,5,.65); t2.links.new(q2.add(.52,q2.mul(q2.ss(dn,.36,.60),.46)),P(im).inputs['Alpha']); ob=obj('tx',b,[im]); ob.parent=e; return e
def salesign(x,y,yaw,k,n,seed=0):
    "a sheet-metal sale sign hung by two short chains from the arm of a white post"
    r=random.Random(seed); e=link(bpy.data.objects.new('sg',None)); e.location=(x,y,.06); e.rotation_euler=(r.gauss(0,.015),r.gauss(0,.02),yaw); po=mat('wpost',(.52,.50,.46),.6); t=po.node_tree; q=M(t); c=nd(t,'TexCoord').outputs['Object']; pn=q.mul(q.ss(q.noise(nd(t,'Mapping',[c,None,None,(30.,30.,9.)]).outputs[0],1.,9,.74),.52,.60),q.ss(q.noise(c,2.2,3,.5),.36,.52)); t.links.new(q.mix(pn,q.mix(q.noise(c,3.,5,.6),(.60,.57,.51),(.26,.23,.185)),(.13,.10,.075)),P(po).inputs['Base Color']); b=nd(t,'Bump',{'Strength':.6,'Distance':.002,'Height':q.sub(1.,pn)}); t.links.new(b.outputs[0],P(po).inputs['Normal'])
    L=[cube('p',(-.50,0,.86),(.089,.089,1.80),po,bev=.004),cube('a',(-.02,0,1.62),(1.12,.040,.089),po,bev=.004),cube('cp',(-.50,0,1.775),(.11,.11,.025),po,bev=.006)]; S_=link(bpy.data.objects.new('sw',None)); S_.location=(.02,0,1.575); ch=mat('chn',(.30,.30,.30),.35,.9)
    for sx in(-.30,.30):
        for i in range(4): cu=bpy.data.curves.new('lk','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0018; sp=cu.splines.new('POLY'); sp.points.add(15); [setattr(sp.points[j],'co',(.007*math.cos(j/16*6.283),0,.013*math.sin(j/16*6.283),1)) for j in range(16)]; sp.use_cyclic_u=True; cu.materials.append(ch); o=link(bpy.data.objects.new('lk',cu)); o.location=(sx,0,-.006-i*.0215); o.rotation_euler=(0,0,math.pi/2*(i%2)); o.parent=S_
    m,t,q,o_=newmat('sgf'); uv=nd(t,'TexCoord').outputs['UV']; tx=t.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(f'{R}/cache/sign{k}.png',check_existing=True); t.links.new(uv,tx.inputs[0]); c=nd(t,'TexCoord').outputs['Object']; pr=nd(t,'BsdfPrincipled',{'Base Color':tx.outputs[0],'Roughness':q.add(.30,q.mul(q.noise(c,6.,6,.65),.35))}); bp=nd(t,'Bump',{'Strength':.25,'Distance':.01,'Height':q.noise(c,2.6,3,.5)}); t.links.new(bp.outputs[0],pr.inputs['Normal']); t.links.new(pr.outputs[0],o_.inputs[0])
    b=bmesh.new(); w,h=.82,.62; ul=b.loops.layers.uv.new('UVMap'); nx,ny=24,18; G=[[b.verts.new((-w/2+w*i/nx,.0075*noise.noise(Vector((i*.17+seed,j*.17,0)))+.0022*noise.noise(Vector((i*.6+seed,j*.6,3)))+(.012*(i/nx)**6*(j/ny)**5),-.09-h+h*j/ny)) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):
            f=b.faces.new((G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]))
            for l,(a_,c_) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[ul].uv=(a_/nx,c_/ny)
    bd=obj('sgb',b,[m]); [setattr(p_,'use_smooth',True) for p_ in bd.data.polygons]; bd.parent=S_; fr=mat('sgfr',(.33,.33,.33),.4,.85); [setattr(cube('fr',(cx_,.004,cz_),(sx_,.012,sz_),fr),'parent',S_) for cx_,cz_,sx_,sz_ in((0,-.09,w+.012,.010),(0,-.09-h,w+.012,.010),(-w/2,-.09-h/2,.010,h),(w/2,-.09-h/2,.010,h))]
    L.append(S_); [setattr(o,'parent',e) for o in L]
    for f in range(1,n+1,3): t_=(f-1)/FPS; S_.rotation_euler=(.045*math.sin(t_*2.3+seed)+.03*noise.noise(Vector((t_*.7,seed,0))),0,.02*noise.noise(Vector((t_*.5,seed,4)))); S_.keyframe_insert('rotation_euler',frame=f)
    return e
def lathe(prof,m,loc,seg=72,axis='Y'):
    "turned part: prof is (radius, height) from the wall outwards. axis points at the lens"
    b=bmesh.new(); L=[]
    for r_,h_ in prof: L.append([b.verts.new((math.cos(k/seg*6.28319)*r_,-h_,math.sin(k/seg*6.28319)*r_)) for k in range(seg)])
    for A,B in zip(L,L[1:]): [b.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k])) for k in range(seg)]
    b.faces.new(L[-1]); o=obj('lathe',b,[m],loc); [setattr(f,'use_smooth',True) for f in o.data.polygons]; return o
def brassmat():
    "old lacquered brass: bright where hands rub it, brown in the corners, fine turned scratches"
    m,t,q,o=newmat('oldbrass'); c=nd(t,'TexCoord').outputs['Object']; n1=q.noise(c,38.,8,.7); n2=q.noise(c,9.,5,.6); sc=nd(t,'TexNoise',{'Vector':nd(t,'Mapping',[c,None,(0,.3,.5),(40.,900.,60.)]).outputs[0],'Scale':1.,'Detail':5.}).outputs[0]; ta=q.ss(q.add(q.mul(n1,.6),q.mul(n2,.4)),.40,.62); col=q.mix(ta,(.50,.33,.13),(.10,.058,.026)); sp_=q.ss(q.noise(c,210.,3,.6),.66,.72); col=q.mix(q.mul(sp_,.7),col,(.03,.02,.012)); ro=q.add(.20,q.add(q.mul(ta,.34),q.mul(sc,.16))); p=nd(t,'BsdfPrincipled',{'Base Color':col,'Metallic':1.,'Roughness':ro}); bp=nd(t,'Bump',{'Strength':.25,'Distance':.0004,'Height':q.add(q.mul(n1,.7),q.mul(sc,.35))}); t.links.new(bp.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o.inputs[0]); return m
def frontdoor(n):
    "2008. inside a dark home, looking at the front door: a worn lock, a chain, and torchlight moving behind pebbled glass"
    r=random.Random(9); S_=common.S; S_.view_settings.exposure=.45; world((.05,.075,.13),.05); S_.cycles.transmission_bounces=6; Y=1.0
    pt=grime(tex('painted_plaster_wall',1.5,1,(.40,.38,.33),.35) if os.path.isdir(f'{R}/assets/tex/painted_plaster_wall') else mat('dpaint',(.26,.25,.215),.42),.16,16.)
    t=pt.node_tree; q=M(t); ps=nd(t,'NewGeometry').outputs['Position']; xyz=nd(t,'SeparateXYZ',[ps]); p_=P(pt); bc=p_.inputs['Base Color'].links[0].from_socket if p_.inputs['Base Color'].links else tuple(p_.inputs['Base Color'].default_value)[:3]
    br_=q.noise(nd(t,'Mapping',[ps,None,None,(330.,330.,7.)]).outputs[0],1.,5,.62); fg=lambda x0,z0,rr:q.ss(q.add(nd(t,'VectorMath',[ps,(x0,1.0,z0)],operation='DISTANCE').outputs['Value'],q.mul(q.sub(q.noise(ps,34.,6,.65),.5),.07)),rr,rr*.25); hand=q.m('MAXIMUM',fg(-.095,1.118,.085),fg(-.095,.985,.12)) # years of hands round the lock and knob
    ex=q.m('MINIMUM',q.m('ABSOLUTE',q.add(xyz.outputs[0],.170)),q.m('ABSOLUTE',q.add(xyz.outputs[0],.022))); n9=q.noise(ps,95.,8,.72); n10=q.noise(ps,11.,4,.6); chip=q.ss(q.add(q.add(q.mul(n9,.55),q.mul(n10,.45)),q.mul(q.ss(ex,.022,.0),.135)),.605,.622); run=q.mul(q.ss(q.noise(nd(t,'Mapping',[ps,None,None,(60.,60.,3.)]).outputs[0],1.,5,.6),.50,.72),.30)
    c1=q.mix(q.add(run,q.mul(hand,.62)),bc,(.075,.058,.040)); c1=q.mix(chip,c1,q.mix(q.noise(ps,60.,4,.6),(.10,.060,.034),(.045,.028,.018))); t.links.new(c1,p_.inputs['Base Color'])
    nl=p_.inputs['Normal'].links[0].from_socket if p_.inputs['Normal'].links else None; bb=nd(t,'Bump',{'Strength':.55,'Distance':.0011,'Height':q.sub(q.mul(br_,.8),q.mul(chip,1.6))}); (t.links.new(nl,bb.inputs['Normal']) if nl else None); t.links.new(bb.outputs[0],p_.inputs['Normal']); br=brassmat(); st=mat('screw',(.30,.27,.20),.34,1.)
    # door: lock stile, rails, glass stop; jamb on the left with a dark gap
    cube('stile',(-.095,Y+.022,1.1),(.150,.044,2.1),pt,bev=.002); cube('rail',(.34,Y+.022,.60),(.74,.044,.72),pt,bev=.002); GZ=.965; cube('stile2',(.80,Y+.022,1.1),(.16,.044,2.1),pt)
    b=bmesh.new(); pf=[(0,.0),(.004,-.005),(.010,-.0065),(.016,-.004),(.018,.004)] # moulding round the glass
    for (x0,z0),(x1,z1),nx,nz in(((-.020,GZ-.02),(-.020,2.),1,0),((-.02,GZ-.005),(.74,GZ-.005),0,1)):
        L=[[b.verts.new((x+nx*d,Y+h_,z+nz*d)) for d,h_ in pf] for x,z in((x0,z0),(x1,z1))]; [b.faces.new((L[0][k],L[1][k],L[1][k+1],L[0][k+1])) for k in range(4)]
    obj('mould',b,[pt]); cube('jamb',(-.262,Y+.004,1.1),(.172,.10,2.3),pt,bev=.003); cube('gap',(-.173,Y+.05,1.1),(.012,.02,2.3),mat('blk',(.003,.003,.003),1.)); cube('wall',(-.80,Y+.02,1.1),(.92,.08,2.6),tex('plastered_wall',.8,1,(.42,.39,.34),.8)); cube('stop',(-.340,Y-.050,1.1),(.055,.018,2.3),pt,bev=.004)
    # pebbled glass
    m,t,q,o_=newmat('pebglass'); c=nd(t,'TexCoord').outputs['Object']; w=nd(t,'VectorMath',[c,nd(t,'VectorMath',[nd(t,'TexNoise',{'Vector':c,'Scale':60.,'Detail':2.}).outputs[1],(.010,.0,.010)],operation='MULTIPLY').outputs[0]]).outputs[0]; v=nd(t,'TexVoronoi',{'Vector':w,'Scale':112.,'Smoothness':1.},feature='SMOOTH_F1').outputs[0]; h_=q.add(q.mul(q.ss(v,.75,.05),1.),q.mul(q.noise(c,24.,3,.5),.9)); bp=nd(t,'Bump',{'Strength':1.,'Distance':.0021,'Height':h_}); du=q.mul(q.ss(q.noise(c,13.,7,.7),.44,.70),.10); g_=nd(t,'BsdfGlass',{'Color':(.93,.97,.96,1),'IOR':1.42,'Roughness':.085}); t.links.new(bp.outputs[0],g_.inputs['Normal']); df=nd(t,'BsdfDiffuse',{'Color':(.40,.38,.34,1)}); mx=nd(t,'MixShader',[q.add(.012,du),g_.outputs[0],df.outputs[0]]); t.links.new(mx.outputs[0],o_.inputs[0])
    gl=cube('pane',(.36,Y+.018,1.5),(.78,.0,1.10),m) if False else None; b=bmesh.new(); vs=[b.verts.new(p_) for p_ in((-.02,Y+.016,GZ-.02),(.74,Y+.016,GZ-.02),(.74,Y+.016,2.05),(-.02,Y+.016,2.05))]; b.faces.new(vs); gl=obj('pane',b,[m]); gl.visible_shadow=False
    # lock: thumb turn above, knob below
    LX,LZ=-.095,1.118; lathe(((.0335,0),(.0335,.004),(.0325,.0062),(.0300,.0075),(.0285,.0074),(.0275,.0090),(.0150,.0118),(.0135,.0118),(.0130,.0160),(.0118,.0170)),br,(LX,Y,LZ)); b=bmesh.new(); L=[]
    for h_,sx,sz in((.0150,.0070,.0046),(.0175,.0150,.0040),(.0215,.0178,.0034),(.0290,.0184,.0031),(.0335,.0178,.0027),(.0350,.0160,.0016)): L.append([b.verts.new((sx*math.copysign(abs(math.cos(a_))**.62,math.cos(a_)),-h_,sz*math.copysign(abs(math.sin(a_))**.8,math.sin(a_)))) for a_ in np.linspace(0,6.28319,41)[:-1]])
    for A,B in zip(L,L[1:]): [b.faces.new((A[k],A[(k+1)%40],B[(k+1)%40],B[k])) for k in range(40)]
    b.faces.new(L[-1]); tt=obj('turn',b,[br],(LX,Y,LZ)); tt.rotation_euler=(0,math.radians(84),0); [setattr(f,'use_smooth',True) for f in tt.data.polygons]
    lathe(((.0330,0),(.0330,.004),(.0318,.0065),(.0290,.0080),(.0150,.0100),(.0120,.0140),(.0115,.0260),(.0140,.0300),(.0215,.0345),(.0262,.0420),(.0275,.0500),(.0262,.0580),(.0215,.0640),(.0140,.0672),(.0085,.0680)),br,(LX,Y,LZ-.150))
    # chain: plate on the jamb, slide on the door, links hanging between
    def plate(x,z,w_,h_): cube('plate',(x,Y-.0545 if x<-.18 else Y-.0012,z),(w_,.0026,h_),br,bev=.0008); [lathe(((.0036,0),(.0034,.0010),(.0022,.0016)),st,(x+s_*(w_/2-.007),(Y-.0545 if x<-.18 else Y-.0012)-.0013,z)) for s_ in(-1,1)]
    PZ=1.205; plate(-.255,PZ,.046,.020); plate(-.078,PZ+.010,.094,.017); cube('rail_',(-.078,Y-.0060,PZ+.010),(.066,.0062,.0085),br,bev=.0015); cube('slot',(-.078,Y-.0094,PZ+.010),(.058,.0010,.0026),mat('blk2',(.004,.004,.004),.9)); lathe(((.0052,0),(.0052,.0040),(.0040,.0052)),br,(-.052,Y-.0092,PZ+.010))
    A0=Vector((-.243,Y-.0585,PZ-.002)); B0=Vector((-.052,Y-.0150,PZ+.006)); N_=21; sag=.052; pts=[]
    for k in range(400): u=k/399; pts.append(A0.lerp(B0,u)+Vector((0,-.004*math.sin(math.pi*u),-sag*4*u*(1-u)-.010*math.sin(math.pi*u)*(1-u))))
    ln=[0.]; [ln.append(ln[-1]+(pts[k+1]-pts[k]).length) for k in range(399)]; pit=ln[-1]/N_; ch=[]
    for i in range(N_):
        d0=(i+.5)*pit; k=min(range(400),key=lambda k_:abs(ln[k_]-d0)); d=(pts[min(k+3,399)]-pts[max(k-3,0)]).normalized(); cu=bpy.data.curves.new('lk','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00115; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); sp.points.add(31); a_=pit*.5+.00135; w_=.0033
        for j in range(32): th=j/32*6.28319; e_=a_-w_; x_=math.cos(th)*w_+math.copysign(e_,math.cos(th)) if abs(math.cos(th))>1e-6 else 0; sp.points[j].co=(x_,math.sin(th)*w_,0,1)
        sp.use_cyclic_u=True; cu.materials.append(br); o=link(bpy.data.objects.new('lk',cu)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('X','Z')@Matrix.Rotation(math.radians(90*(i%2)+r.gauss(0,9)+20),3,'X').to_quaternion(); o.location=pts[k]; ch.append((o,pts[k].copy(),d0/ln[-1]))
    KN=KNOCKS
    for f in range(1,n+1): # the door is knocked: the chain shivers and settles
        t_=(f-1)/FPS; a_=sum(math.exp(-(t_-k_)*3.2)*math.sin((t_-k_)*31.) for k_ in KN if t_>=k_)
        for o,p0,u in ch: o.location=p0+Vector((0,-.0030*a_*math.sin(math.pi*u),.0016*a_*math.sin(2*math.pi*u))); o.keyframe_insert('location',frame=f)
    # outside: a dark porch, two far street lights, and two torches that search along the glass
    cube('pw',(2.4,Y+2.6,1.2),(2.2,.1,3.),mat('pw',(.10,.095,.085),.9)); [cube('fl',(x,Y+d_,z),(s_,.01,s_),emitmat('fl%d'%i,c_,e_)) for i,(x,d_,z,s_,c_,e_) in enumerate(((-1.5,16.,2.6,.30,(1.,.55,.22),26.),(3.6,24.,3.4,.34,(1.,.58,.25),24.),(1.3,30.,1.9,.5,(1.,.72,.45),3.)))]; light('AREA',(1.0,Y+5.,3.2),70,(.45,.58,1.),2.,(math.radians(115),0,0))
    tm,t,q,o_=newmat('torch'); c=nd(t,'TexCoord').outputs['Object']; d_=nd(t,'VectorMath',[c],operation='LENGTH').outputs['Value']; t.links.new(nd(t,'Emission',[(.88,.94,1.,1),q.mul(q.val('tk',1.),q.add(q.mul(q.ss(d_,.024,.010),24.),q.add(q.mul(q.ss(d_,.070,.0),1.3),q.mul(q.m('POWER',q.ss(d_,.34,.0),2.2),.13))))]).outputs[0],o_.inputs[0])
    for k,(ph,en,dep) in enumerate(((0.,17.,.95),(2.3,8.,1.5))):
        b=bmesh.new(); vs=[b.verts.new((math.cos(a_)*.34,0,math.sin(a_)*.34)) for a_ in np.linspace(0,6.28319,49)[:-1]]; b.faces.new(vs); T=obj('torch',b,[tm]); T.visible_shadow=False; T.visible_diffuse=False; T.visible_volume_scatter=False; l=light('SPOT',(0,0,0),en,(.86,.93,1.),.03); l.data.spot_size=math.radians(26); l.data.spot_blend=.7; l.rotation_mode='XYZ'; pr=None
        for f in range(1,n+1):
            t_=(f-1)/FPS; x=(.34+.40*math.sin(t_*.80+ph)+.05*noise.noise(Vector((t_*1.4,ph,0)))) if k==0 else (.62+.34*math.sin(t_*.62+ph)); z=1.17+.13*math.sin(t_*1.05+ph*1.7)+.03*noise.noise(Vector((t_*1.9,ph,5))); T.location=(x,Y+dep,z); l.location=(x,Y+dep-.02,z); aim(l,(x*.72-.02+.10*math.sin(t_*.9+ph),Y-.5,1.10+.10*math.sin(t_*.7+ph))); l.rotation_euler=l.rotation_euler if pr is None else l.rotation_euler.to_quaternion().to_euler('XYZ',pr); pr=l.rotation_euler.copy(); T.keyframe_insert('location',frame=f); l.keyframe_insert('location',frame=f); l.keyframe_insert('rotation_euler',frame=f)
    # inside: a faint warm lamp from another room, the torch bouncing back off the hall
    a1_=light('AREA',(-1.3,-.6,1.9),2.6,(1.,.60,.30),.35); aim(a1_,(-.1,Y,1.12)); a2_=light('AREA',(.75,.35,1.30),.55,(.60,.75,1.),.5); aim(a2_,(-.1,Y,1.12))
    volume((.1,.45,1.2),(3.2,1.0,2.4),.055,(1,.97,.93),.72); dust(420,(1.0,.7,.6),(.1,.55,1.15),4,n,(.00015,.0005))
    c=cam(50,2.2); camrun(c,n,lambda t,u:(.055+.006*t,-.03+.010*t,1.135),lambda t,u:(.075+.004*t,Y,1.118),lambda t,u:1.005-.010*t,(.0014,.0012),.5); return n
KNOCKS=(.10,.34,5.75,6.0) # the same moments as the knocks in v_audio.py
def build(shot,spp,WH):
    n=NEED[shot]
    if shot=='a1': import v_hill; return v_hill.opening(n,spp,WH) # the fence only; v_city.py puts the city behind it
    if shot=='h2': common.init(spp,*WH,exposure=.2,bloom=.26,bthr=1.4); vol_settings(1.,64); return frontdoor(NEED[shot])
    common.init(spp,*WH,exposure=.4,bloom=.5,bthr=1.1); vol_settings(1.,64); r=random.Random(5)
    if shot=='b2': # the bridge at night, fog on the river. one car crosses
        common.S.view_settings.exposure=1.75; skydusk((.006,.009,.017),(.016,.021,.034),(.060,.062,.070),.55,5.,.5); w=mat('riv',(.006,.009,.011),.04); terrain('rw',900,900,lambda X,Y:.07*fbm(X,Y,14.,4,2,.5)+.02*fbm(X,Y,2.6,3,5),w,(0,430,0)); q=M(w.node_tree); w2=nd(w.node_tree,'Bump',{'Strength':.28,'Distance':.05,'Height':q.noise(nd(w.node_tree,'TexCoord').outputs['Object'],1.3,5,.6)}); w.node_tree.links.new(w2.outputs[0],P(w).inputs['Normal'])
        for f in(1,n): bpy.data.objects['rw'].location.x=.16*(f-1)/FPS; bpy.data.objects['rw'].keyframe_insert('location',frame=f)
        lin(bpy.data.objects['rw']); cn=tex('concrete_wall_008',.12,1,(.62,.60,.56)); a=Vector((-46,40,0)); d=Vector((.60,1.,0)).normalized(); L=2400; zt=lambda s:9+32*math.exp(-((s-780)/520)**2); nrm=Vector((-d.y,d.x,0)); q_=np.arange(-160,L,8.); V=[]; prof=((-6.2,0),(6.2,0),(6.2,-.30),(3.6,-.62),(-3.6,-.62),(-6.2,-.30))
        for ss in q_: c0=a+d*float(ss); V+=[(*(c0+nrm*u).xy,zt(ss)+v) for u,v in prof]
        k=len(prof); i=np.arange(len(q_)-1)[:,None]*k+np.arange(k)[None]; j=np.arange(len(q_)-1)[:,None]*k+(np.arange(k)[None]+1)%k; npmesh('deck',np.array(V),np.stack([i,j,j+k,i+k],-1).reshape(-1,4),cn,None,(0,0,0),False)
        ws=grime(mat('corten',(.030,.019,.014),.72,.3),.18,1.2,.3)
        for sd,ga in((-1,0),(1,0)): # two weathering-steel plate girders, 3.4 m deep, with stiffeners
            RV=[]
            for ss in q_: c0=a+d*float(ss); RV+=[(*(c0+nrm*u*sd).xy,zt(ss)+v) for u,v in((3.45,-.62),(3.45,-4.05),(2.95,-4.05),(2.95,-4.0),(3.30,-3.98),(3.30,-.62))]
            i=np.arange(len(q_)-1)[:,None]*6+np.arange(5)[None]; npmesh('gird',np.array(RV),np.stack([i,i+1,i+7,i+6],-1).reshape(-1,4),ws,None,(0,0,0),False)
            RV=[]
            for ss in q_: c0=a+d*float(ss); RV+=[(*(c0+nrm*u*sd).xy,zt(ss)+v) for u,v in((6.2,0),(6.2,.82),(6.0,.82),(6.0,0))]
            i=np.arange(len(q_)-1)[:,None]*4+np.arange(3)[None]; npmesh('par',np.array(RV),np.stack([i,i+1,i+5,i+4],-1).reshape(-1,4),cn,None,(0,0,0),False); rl=mat('rail',(.05,.05,.052),.5,.6); sb=bmesh.new()
            for ss in np.arange(-60,900,5.5): c0=a+d*float(ss); c1=c0+nrm*6.05*sd; box(sb,(c1.x,c1.y,zt(ss)-2.3),(.30,.30,3.3)) if 0 else box(sb,(c1.x,c1.y,zt(ss)+1.02),(.07,.07,.42))
            obj('post',sb,[rl]); RV=[]
            for ss in q_: c0=a+d*float(ss); RV+=[(*(c0+nrm*u*sd).xy,zt(ss)+v) for u,v in((6.10,1.18),(6.10,1.26),(6.02,1.26))]
            i=np.arange(len(q_)-1)[:,None]*3+np.arange(2)[None]; npmesh('hr',np.array(RV),np.stack([i,i+1,i+4,i+3],-1).reshape(-1,4),rl,None,(0,0,0),False)
        an=math.atan2(nrm.y,nrm.x)
        def pier(c0,z):
            "two tapered legs joined by a cap whose underside is a shallow arch"
            b=bmesh.new(); H=z-4.05
            for s_ in(-1,1):
                L_=[]
                for h_,wx_,wy_,off in((0,2.9,2.0,3.05),(H*.5,2.45,1.75,2.92),(H-2.2,2.1,1.55,2.80)): L_.append([b.verts.new((s_*off+sx*wx_/2,sy*wy_/2,h_)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))])
                [b.faces.new((A[i],A[(i+1)%4],B[(i+1)%4],B[i])) for A,B in zip(L_,L_[1:]) for i in range(4)]
            nx=22; T_=[];B_=[]
            for q in range(nx+1): x=-4.7+9.4*q/nx; ar=H-2.2+(1.15*math.sqrt(max(0,1-(x/1.85)**2)) if abs(x)<1.85 else (-.0 if abs(x)<3.9 else (abs(x)-3.9)*1.1)); T_.append([b.verts.new((x,sy*.86,H)) for sy in(-1,1)]); B_.append([b.verts.new((x,sy*.86,ar)) for sy in(-1,1)])
            for q in range(nx): b.faces.new((B_[q][0],B_[q+1][0],T_[q+1][0],T_[q][0])); b.faces.new((B_[q+1][1],B_[q][1],T_[q][1],T_[q+1][1])); b.faces.new((B_[q][1],B_[q+1][1],B_[q+1][0],B_[q][0])); b.faces.new((T_[q][0],T_[q+1][0],T_[q+1][1],T_[q][1]))
            b.faces.new((B_[0][0],T_[0][0],T_[0][1],B_[0][1])); b.faces.new((B_[-1][1],T_[-1][1],T_[-1][0],B_[-1][0])); o=obj('pier',b,[cn]); o.location=(*c0.xy,0); o.rotation_euler=(0,0,an)
        for s_ in np.arange(-100,L,57.): c0=a+d*float(s_); z=zt(s_); pier(c0,z); cube('ft',(*c0.xy,.35),(12.5,5.6,1.9),cn,(0,0,an),.12); [cube('fd',(*(c0+nrm*q).xy,.1),(1.1,.5,1.5),mat('fend',(.03,.026,.022),.9),(0,0,an)) for q in(-6.6,6.6)]
        # the car: two lamps ahead, two red behind, moving away up the hump
        hl=emitmat('hl',(1.,.90,.72),160); tl=emitmat('tl',(1.,.05,.02),40); E=link(bpy.data.objects.new('car',None)); h=scatter('h',[(sx,2.2,.7,(.12,.05,.09)) for sx in(-.7,.7)],hl,sub=2); g=scatter('t',[(sx,-2.2,.8,(.16,.05,.07)) for sx in(-.7,.7)],tl,sub=2); bd=cube('bd',(0,0,.75),(1.8,4.4,1.2),mat('cb',(.02,.02,.022),.3)); sp=light('SPOT',(0,2.4,.8),26000,(1.,.88,.68),.12); sp.data.spot_size=math.radians(58); sp.data.spot_blend=.7; sp.rotation_euler=(math.radians(84),0,0); [setattr(o,'parent',E) for o in(h,g,bd,sp)]
        for f in range(1,n+1,3): s_=205-(f-1)/FPS*15.; c0=a+d*s_+nrm*(2.4); c1=a+d*(s_-3)+nrm*2.4; E.location=(*c0.xy,zt(s_)+.02); E.rotation_euler=(math.atan2(zt(s_-3)-zt(s_),3)*0,0,math.atan2(-d.y,-d.x)-math.pi/2); E.keyframe_insert('location',frame=f); E.keyframe_insert('rotation_euler',frame=f)
        lin(E); rm=mat('reed',(.05,.042,.022),.8)
        rbm=bmesh.new() # tules: tapering blades that lean, arch over, and sometimes snap
        for _ in range(900):
            x=r.choice((-1,1))*r.uniform(.8,6.); y=r.uniform(2.2,7.5); h_=r.uniform(.6,2.2)*(1.1 if abs(x)>2 else .5); a_=r.uniform(0,6.28); ln=r.uniform(.02,.45)**1.3*h_; w_=r.uniform(.003,.009); br=r.uniform(.55,.8) if r.random()<.14 else 9; p_=Vector((x,y,-.2)); pr=None; tw=r.uniform(0,3)
            for k in range(13):
                u=k/12; q_=Vector((x+math.cos(a_)*ln*u**2.2,y+math.sin(a_)*ln*u**2.2,-.2+h_*(u-.18*(ln/h_)*u**3)))
                if u>br: q_=Vector((x+math.cos(a_)*(ln*br**2.2+(u-br)*h_*.75),y+math.sin(a_)*(ln*br**2.2+(u-br)*h_*.75),-.2+h_*(br-(u-br)*.75)))
                s_=w_*(1-u**2.5)+.0004; d_=Vector((math.cos(tw+u),math.sin(tw+u),0))*s_; cu_=(rbm.verts.new(q_-d_),rbm.verts.new(q_+d_)); (rbm.faces.new((pr[0],pr[1],cu_[1],cu_[0])) if pr else None); pr=cu_
        obj('reeds',rbm,[rm])
        volume((0,450,16),(1100,1100,52),.0052,(.90,.95,1.),.62); c=cam(32,4.); camrun(c,n,lambda t,u:(0+.10*t,0,1.15+.03*t),lambda t,u:(3.+.1*t,90,8.4),lambda t,u:60,(.010,.002),.6)
    if shot=='b3': # one box on a shelf. the light of many days passes over it
        common.S.view_settings.exposure=.45; world((.006,.007,.010),1.); wl=tex('concrete_wall_008',.5,1,(.40,.38,.35)); cube('w',(0,2.35,1.4),(8,.1,3.4),wl); st=grime(mat('sh',(.16,.17,.165),.50,.55),.2,9,.4); wr=tex('metal_plate',.8,1,(.42,.43,.42),.6)
        for z in(.62,1.10,1.58): cube('pl',(0,1.95,z),(3.4,.52,.028),wr,bev=.003); cube('lip',(0,1.688,z-.012),(3.4,.012,.052),wr,bev=.002)
        for x in(-1.25,1.25): cube('up',(x,1.70,1.2),(.04,.04,2.6),st); cube('up',(x,2.18,1.2),(.04,.04,2.6),st)
        BX=PH('cardboard_box_01',.40,0); darken_all([m for x in BX[0] for m in x[3]],(.46,.43,.41)); Z=1.115; print('NOTE box',[round(v,3) for v in BX[1]]); fy=1.93-BX[1].y/2
        for x,y,a_,s in((.10,1.93,0.0,1.),(-.56,1.96,.05,.96),(.72,1.97,-.04,1.02),(-1.02,1.95,.02,.9)): put_(BX,(x,y,Z),a_,s)
        for x,a_,s in((-.75,.04,1.),(-.25,-.03,1.),(.35,.02,.98),(.9,.0,1.)): put_(BX,(x,1.95,.635),a_,s)
        label('1980',(.121,fy+.0012,Z+BX[1].z*.46),(0,.020,0),.062,.186,.086)
        # dust settled on the shelf and lid, more by the end
        dm=mat('fz',(.20,.185,.16),1.); D=scatter('dst',[(r.uniform(-.55,.8),r.uniform(1.70,1.80) if r.random()<.6 else r.uniform(1.8,2.1),Z+.0004+(BX[1].z if 0 else 0),(lambda s:(s,s,s*.5))(r.uniform(.0002,.0006))) for _ in range(9000)],dm,sub=1)
        # sun through a high barred window: the patch crosses the box again and again
        s_=light('SPOT',(0,-4.2,3.0),1500,(1.,.86,.68),.035); s_.data.spot_size=math.radians(24); s_.data.spot_blend=.12; T_=n/FPS; k_=3
        for f in range(1,n+1): t=(f-1)/FPS; u=(t/T_*k_)%1.; s_.location=(3.4-6.8*u,-4.2,2.2+1.1*math.sin(math.pi*u)); aim(s_,(.10+(-1.6+3.2*u)*.75,1.9,1.18)); s_.data.energy=1700*math.sin(math.pi*u)**.6*(1-.08*int(t/T_*k_)); [s_.keyframe_insert(p,frame=f) for p in('location','rotation_euler')]; s_.data.keyframe_insert('energy',frame=f)
        bm_=mat('bar',(.01,.01,.01),.8); [cube('bar',(x,-1.6,1.9),(.035,.02,2.4),bm_) for x in np.arange(-2.4,2.5,.30)]; [cube('barh',(0,-1.6,z),(5.,.02,.035),bm_) for z in(1.2,1.75,2.3)]
        volume((0,.4,1.4),(5,3.6,2.8),.10,(1,.93,.84),.6); dust(1500,(1.8,1.1,1.0),(0,1.1,1.25),3,n,(.0003,.0010)); c=cam(60,2.4); camrun(c,n,lambda t,u:(-.22+.020*t,.42+.020*t,1.31),lambda t,u:(.08,1.75,1.235),lambda t,u:fy-.42-.020*t,(.0016,.0014),.5)
    if shot=='h3': # a street of homes at night. the windows go dark, one after another
        common.S.view_settings.exposure=-.40; SY.mats(); skydusk((.004,.007,.017),(.011,.014,.026),(.034,.028,.028),.6,6.,.5); a=bmesh.new(); box(a,(0,40,-.05),(9.4,170,.1)); obj('road',a,[tex('asphalt_04',.33,.8,(.30,.30,.32),1.2)]); cc=tex('concrete_pavement',.6,1,(.62,.60,.56)); b=bmesh.new(); [box(b,(s*5.6,40,.05),(1.6,170,.2)) for s in(-1,1)]; [box(b,(s*8.5,y*17-4.4+(0 if s<0 else 6),.07),(8.,5.2,.12)) for s in(-1,1) for y in range(0,8)]; obj('walk',b,[cc]); lw=tex('withered_grass',.4,1,(.62,.56,.40),1.4)
        for s in(-1,1): X,Y=np.meshgrid(np.linspace(6.4,40,50),np.linspace(-20,130,200)); Z=.09+.05*fbm(X,Y,3.,3,int(s+3)); i=np.arange(199)[:,None]*50+np.arange(49)[None]; F=np.stack([i,i+1,i+51,i+50],-1).reshape(-1,4); F=F if s>0 else F[:,::-1]; npmesh('lawn',np.stack([X*s,Y,Z],-1).reshape(-1,3),F,lw)
        cols=((.60,.54,.44),(.52,.46,.40),(.62,.58,.50),(.50,.48,.42)); W=[]
        def lit(x,y,face,sd):
            "warm rooms behind drawn curtains, just in front of the glass"
            g=random.Random(sd); s=face
            for k,(yy,z,ww,hh) in enumerate(((3.6,1.55,2.2,1.5),(4.4,4.5,1.7,1.3),(1.2,4.5,1.3,1.3),(-3.4,4.7,1.8,1.2))):
                if g.random()<(.12 if k==0 else .45): continue
                xx=x if yy>-1 else x-s*2.4; m,t,q,o=newmat('win'); c=nd(t,'TexCoord').outputs['Object']; sp=nd(t,'SeparateXYZ',[c]); v=q.val('on',1.); fold=q.add(.62,q.mul(.38,q.noise(nd(t,'CombineXYZ',[0.,q.mul(sp.outputs[1],7.),q.mul(sp.outputs[2],.25)]).outputs[0],1.,4,.6))); pool=q.ss(q.noise(c,.8,2,.5),.25,.75,.35,1.); col=g.choice(((1.,.44,.13),(1.,.52,.19),(1.,.38,.10),(1.,.62,.34))); t.links.new(nd(t,'Emission',[(*col,1),q.mul(v,q.mul(fold,q.mul(pool,1.15)))]).outputs[0],o.inputs[0])
                pn=cube('pn',(0,0,0),(.012,ww-.02,hh-.02),m); pn.location=(xx+s*.034,y+yy,z); l=light('AREA',(xx+s*.35,y+yy,z),17*ww*hh,col,1.2); l.data.shape='RECTANGLE'; l.data.size=ww; l.data.size_y=hh; l.rotation_euler=(0,math.radians(-90*s),0); W.append((abs(y-6)+g.uniform(0,14),v.node,m,l,pn))
        for i in range(8): AN.tract(-12.5,i*17,1,i,wall=cols[i%4]); lit(-12.5,i*17,1,i+3); AN.tract(12.5,i*17+6,-1,i+20,wall=cols[(i+2)%4]); lit(12.5,i*17+6,-1,i+40)
        W.sort(key=lambda z:-z[0]); N=len(W); print('NOTE windows',N)
        for k,(d_,nd_,m,l,pn) in enumerate(W):
            f=int(18+(n-40)*(k/(N-1))**.80); vv=m.node_tree.nodes['on'].outputs[0]; e0=l.data.energy
            if k==N-1: continue # one house stays lit
            for fr,on in((1,1.),(f,1.),(f+1,0.)): vv.default_value=on; vv.keyframe_insert('default_value',frame=fr); l.data.energy=e0*on; l.data.keyframe_insert('energy',frame=fr)
        [AN.blades(110000,lambda X,Y:.09+X*0,*(q,q+7.5),-1.,46,(.05,.30),k_,.9,spread=1.,col=(.34,.28,.15),holes=[(-99,99,y*17-7.2+(0 if q<0 else 6),y*17-1.6+(0 if q<0 else 6)) for y in range(0,4)]) for k_,q in((3,-13.9),(4,6.4))]; AN.blades(60000,lambda X,Y:.085+X*0,-9.9,-6.42,1.75,7.0,(.035,.17),11,.35,spread=.9,col=(.36,.30,.17),holes=[(-99,99,17*0-7.2,17*0-1.6)]); AN.blades(9000,lambda X,Y:.085+X*0,-9.6,-6.42,2.0,8.0,(.14,.34),12,.6,spread=1.,col=(.42,.35,.20))
        rd=(.55,.045,.035); wd=(.10,.10,.10)
        for x,y,k in((-7.6,5.2,0),(7.6,13.4,1),(-7.7,22.6,1),(7.7,30.0,0),(-7.7,39.5,0),(7.8,47,1),(-7.8,56,1)): salesign(x,y,(.10 if x<0 else -.10),1-k,n,int(y))
        SY.cobra(-6.9,17.5,-1,(1.,.60,.27),4200); SY.cobra(6.9,74,1,(1.,.60,.27),2600); tr=template('tree_small_02',4.6,2,ph=True); [put_(tr,(s*8.6,y,.05),y,.9) for s,y in((-1,12),(1,20),(-1,29),(1,38),(-1,47),(1,56))]
        volume((0,50,6),(60,140,13),.0135,(1,.96,.90),.55); c=cam(50,1.4); camrun(c,n,lambda t,u:(-9.05+.04*t,.10+.08*t,.86),lambda t,u:(-5.35+.04*t,12,1.98),lambda t,u:math.hypot(1.45-.04*t,5.1-.08*t),(.006,.0024),.7) # sharp on the sign; the street behind is only windows going out
    if shot=='k6': # after the game: an empty gym, a ball that is still rolling. then the lights
        common.S.view_settings.exposure=.75; world((.5,.55,.62),.010); fl=maple(); cube('fl',(0,16,-.05),(44,40,.1),fl); w1=tex('concrete_wall_008',.25,1,(.30,.29,.27)); w2=mat('gw2',(.03,.045,.075),.6); cube('wb',(0,33.5,5),(44,.3,10.2),w1); cube('wb2',(0,33.3,1.2),(44,.3,2.4),w2); [cube('ws',(s*21.5,16,5),(.3,40,10.2),w1) for s in(-1,1)]; cube('rf',(0,16,10.4),(44,40,.2),mat('rf',(.05,.05,.055),.9)); tr=mat('truss',(.12,.12,.13),.5,.5)
        for x in range(-20,21,5): cube('tb',(x,16,9.9),(.22,40,.35),tr); [stick((x,y,9.9),(x,y+1.25,9.1),.04,tr) for y in np.arange(-3,34,2.5)]; [stick((x,y+1.25,9.1),(x,y+2.5,9.9),.04,tr) for y in np.arange(-3,34,2.5)]; stick((x,-4,9.1),(x,34,9.1),.06,tr)
        EN=(0.,260.,900.,380.); OFF={0:110,1:118,2:127,3:127} # rows of lamps go out, back to front
        for j,y in enumerate((27.5,19.5,11.5,3.5)):
            em=emitmat('hb',(1.,.93,.80),30); e_=em.node_tree.nodes['Emission'].inputs[1] if 'Emission' in em.node_tree.nodes else next(x for x in em.node_tree.nodes if x.type=='EMISSION').inputs[1]; Ls=[light('SPOT',(x,y,8.75),EN[j],(1.,.90,.74),.22) for x in(-11,-3.7,3.7,11)]
            for x in(-11,-3.7,3.7,11): cube('hb',(x,y,8.86),(1.15,.5,.07),em)
            for l in Ls: l.data.spot_size=math.radians(66); l.data.spot_blend=.8
            for f,on in((1,1.),(OFF[j],1.),(OFF[j]+1,.0)):
                e_.default_value=30*on; e_.keyframe_insert('default_value',frame=f)
                for l in Ls: l.data.energy=EN[j]*on; l.data.keyframe_insert('energy',frame=f)
        ln=mat('ln',(.72,.72,.68),.32); b=bmesh.new(); [box(b,(x,y,.0002),(sx,sy,.0004)) for x,y,sx,sy in((0,3.02,28.6,.05),(0,25.2,28.6,.05))]; obj('ln',b,[ln]); q=bpy.data.curves.new('ci','CURVE'); q.dimensions='3D'; q.bevel_depth=.03; s_=q.splines.new('POLY'); s_.points.add(63); [setattr(s_.points[i],'co',(1.83*math.cos(i/64*6.283),16.1+1.83*math.sin(i/64*6.283),-.02,1)) for i in range(64)]; s_.use_cyclic_u=True; q.materials.append(ln); link(bpy.data.objects.new('ci',q))
        al=tex('laminate_floor_02',.8,1,(.42,.27,.16)); dk=mat('dkb',(.03,.03,.033),.7); [AS.bleach(a_,b_,26.4,.35,8,.78,.40,al,dk) for a_,b_ in((-16,-7.4),(-3.4,16))]; ab=bmesh.new(); rb_=bmesh.new(); jk=[mat('jk%d'%i,v_,.9) for i,v_ in enumerate(((.10,.02,.02),(.03,.05,.12),(.16,.15,.13)))]
        for xa in(-11.4,1.9,8.6): # steps, handrails, things people forgot
            for i in range(8): box(ab,(xa,26.4+i*.78-.1,.35+i*.40+.10),(1.05,.62,.20)); box(ab,(xa,26.4+i*.78+.28,.35+i*.40+.32),(1.05,.05,.24))
            for i in range(0,8,2): stick((xa,26.4+i*.78,.45+i*.4),(xa,26.4+i*.78,1.42+i*.4),.024,tr); stick((xa,26.4+i*.78,1.42+i*.4),(xa,26.4+(i+1.4)*.78,1.42+(i+1.4)*.4),.024,tr)
        obj('aisle',ab,[mat('stepm',(.060,.058,.055),.6)]); [cube('left',(r.uniform(-14,14),26.7+k_*.78,.35+k_*.40+.50),(r.uniform(.25,.5),.3,r.uniform(.08,.22)),jk[r.randrange(3)],(0,0,r.uniform(-1,1)),.05) for k_ in(0,1,2,2,3,4,5,6)]
        H=template('hoop',None,0); print('NOTE hoop',[round(v,2) for v in H[1]]); gl=mat('bbd',(.55,.58,.60),.08); rm=mat('rim',(.60,.09,.015),.4)
        for s in(-1,1):
            cube('bb',(s*13.1,16.1,3.5),(.05,1.8,1.07),gl); [cube('bbs',(s*13.06,16.1,3.35+d),(.05,.6,.04),rm) for d in(-.22,.22)]; stick((s*14.8,16.1,0),(s*14.8,16.1,3.4),.12,tr); stick((s*14.8,16.1,3.4),(s*13.1,16.1,3.5),.08,tr); q=bpy.data.curves.new('rg','CURVE'); q.dimensions='3D'; q.bevel_depth=.012; s_=q.splines.new('POLY'); s_.points.add(31); [setattr(s_.points[i],'co',(s*12.72+.23*math.cos(i/32*6.283),16.1+.23*math.sin(i/32*6.283),3.05,1)) for i in range(32)]; s_.use_cyclic_u=True; q.materials.append(rm); link(bpy.data.objects.new('rg',q)); [wire((s*12.72+.23*math.cos(a),16.1+.23*math.sin(a),3.05),(s*12.72+.14*math.cos(a+.3),16.1+.14*math.sin(a+.3),2.62),.0,ln,.004,3) for a in np.arange(0,6.28,.52)]
        # litter of a crowd that just left
        pp=mat('cupm',(.55,.53,.50),.6); 
        for k in range(3): x,y=r.uniform(-7,7),r.uniform(17,24); z=0.; b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=20,radius1=.033,radius2=.045,depth=.11); o=obj('cup',b,[pp],(x,y,.045),(math.pi/2,0,r.uniform(0,6)))
        # rolls in, slows on the boards, stops: v0^2/2a
        B=ball(); B.rotation_mode='QUATERNION'; from mathutils import Quaternion; dirv=Vector((-.78,-.62,0)).normalized(); ax=Vector((0,0,1)).cross(dirv); t1=3.7; D=2.75; P1=Vector((.16,2.35,.121)); q0=Quaternion((.35,.8,.2),.9)
        for f in range(1,n+1): t=min(t1,(f-1)/FPS); s=D*(1-(1-t/t1)**2); wob=.0; B.location=P1-dirv*(D-s); B.rotation_quaternion=Quaternion(ax,(s-D)/.121)@q0; B.keyframe_insert('location',frame=f); B.keyframe_insert('rotation_quaternion',frame=f)
        # the one light that stays: double doors left open on a lit corridor, and its long reflection on the boards
        DX=-5.3; em,t,q,o_=newmat('corr'); oc=nd(t,'NewGeometry').outputs['Position']; sp_=nd(t,'SeparateXYZ',[oc]); z_=sp_.outputs[2]; g_=q.add(q.mul(q.ss(z_,.2,2.2),.75),q.add(q.mul(q.ss(z_,.75,.0),.45),.22)); g_=q.mul(g_,q.add(.55,q.mul(q.ss(sp_.outputs[0],DX-.45,DX+.30),.60))); t.links.new(nd(t,'Emission',[(1.,.80,.55,1),q.mul(g_,2.6)]).outputs[0],o_.inputs[0]) # lit ceiling, wall, polished floor
        cube('corr',(DX,33.12,1.07),(.90,.03,2.10),em); fr=mat('dfr',(.02,.02,.022),.5); [cube('dfr',(DX+q_,33.05,1.12),(.07,.12,2.3),fr) for q_ in(-.50,.50,1.46)]; cube('dfr',(DX+.48,33.05,2.22),(2.0,.12,.08),fr)
        lf_=mat('lf',(.060,.038,.026),.42); d_=cube('leaf',(0,0,0),(.88,.045,2.12),lf_); d_.location=(DX-.50-.44*math.cos(2.0)-.36,33.-.44*math.sin(2.0),1.10); d_.rotation_euler=(0,0,2.0); cube('leaf',(DX+.98,33.02,1.10),(.88,.045,2.12),lf_)
        l=light('AREA',(DX,32.95,1.15),430,(1.,.80,.55),.9); l.data.shape='RECTANGLE'; l.data.size=.9; l.data.size_y=2.1; aim(l,(1.2,2.,.0)); l.visible_glossy=False
        k_=light('AREA',(-2.3,4.9,1.0),85.,(1.,.80,.55),.5); aim(k_,(.16,2.3,.14)); k_.visible_glossy=False; kc=bpy.data.collections.new('ballonly'); [kc.objects.link(o_) for o_ in bpy.data.objects if o_.name.split('.')[0] in('ball','peb')]; k_.light_linking.receiver_collection=kc; volume((0,16,5),(42,38,10),.0042,(1,.98,.95),.5)
        c=cam(40,1.6); camrun(c,n,lambda t,u:(-.16+.012*t,.90+.018*t,.215),lambda t,u:(-.34,6.5,.285),lambda t,u:lerp(3.4,1.42,ease(t/3.4))-.012*t,(.0024,.0014),.6)
    if shot=='k7': import v_desk; v_desk.desk(n,spp,WH) # the old empty classroom is in v_syc.py
    if shot=='k3': import v_lot; v_lot.lot(n,spp,WH) # the old wide view of the lot is AS.build('k3',spp,WH)
    if shot=='p2': # one phone on a dark table. it keeps lighting up
        common.S.view_settings.exposure=.55; world((.05,.07,.12),.05); import v_desk; wd=v_desk.varnish((.070,.036,.018),(.150,.082,.040),1.,.24,3.); cube('tb',(0,1.2,-.02),(4,4,.04),wd); e,vo=phone(f'{R}/cache/p2/s_0001.png',n,2.1,t_=.0060); e.location=(.02,.62,0); e.rotation_euler=(0,0,.30)
        T=[.9,1.9,2.75,3.45,4.05,4.6,5.1,5.55,5.98,6.4,6.8,7.2]; l=light('AREA',(0,0,.03),0,(.80,.88,1.),.07); l.data.size=.06; l.rotation_euler=(math.pi,0,0); l.parent=e; l.visible_camera=False
        lev=lambda t:max([0.]+[(1. if t-t0<.75 else max(0.,1-(t-t0-.75)/.35)) for t0 in T if t>=t0])
        for f in range(1,n+1):
            t_=(f-1)/FPS; k=lev(t_); vo.default_value=k; vo.keyframe_insert('default_value',frame=f); l.data.energy=.34*k; l.data.keyframe_insert('energy',frame=f); last=max([t0 for t0 in T if t_>=t0] or [-9]); bz=1. if 0<=t_-last<.30 else 0.; i=sum(t_>=t0 for t0 in T); e.location=(.02+.0011*i+.00011*bz*math.sin(f*2.4),.62-.0007*i,.00004*bz*(f%2)); e.rotation_euler=(0,0,.30-.006*i+.0005*bz*math.sin(f*2.9)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
        # a cold line of window light far off, a glass left half full
        g=mat('gls',(1,1,1),.02,0,**{'Transmission Weight':1.,'IOR':1.45}); gp=[(.0,.0),(.031,.0),(.034,.004),(.037,.095),(.0355,.095),(.0325,.010),(.0,.009)]; b=bmesh.new(); nu=64; rg=[[b.verts.new((x*math.cos(i/nu*6.2832),x*math.sin(i/nu*6.2832),z)) if x>0 else None for i in range(nu)] for x,z in gp]; c0,c1=b.verts.new((0,0,0)),b.verts.new((0,0,.009))
        for i in range(nu): j=(i+1)%nu; b.faces.new((c0,rg[1][j],rg[1][i])); [b.faces.new((rg[k][i],rg[k][j],rg[k+1][j],rg[k+1][i])) for k in range(1,5)]; b.faces.new((rg[5][i],rg[5][j],c1))
        gl=obj('glass',b,[g],(.19,.80,.0005)); [setattr(p,'use_smooth',True) for p in gl.data.polygons]; common.S.cycles.transmission_bounces=6; wl=light('AREA',(-1.6,3.6,1.1),26,(.50,.66,1.),1.); wl.data.shape='RECTANGLE'; wl.data.size=.12; wl.data.size_y=1.2; aim(wl,(.1,.7,0)); wr=light('AREA',(-1.1,1.5,.42),1.5,(1.,.62,.34),.25); aim(wr,(-.05,.66,0)); rk=light('AREA',(1.3,1.9,.35),3.4,(.55,.70,1.),.35); aim(rk,(.02,.62,0)); volume((0,1.,.5),(3,3,1.2),.045,(.85,.92,1.),.5); dust(300,(.6,.6,.35),(.05,.62,.18),4,n,(.00015,.00045))
        c=cam(65,2.8); camrun(c,n,lambda t,u:(-.085+.0045*t,.205+.004*t,.074-.0008*t),lambda t,u:(-.004,.600,.0135),lambda t,u:.344-.004*t,(.0014,.0012),.5) # low, from the edge of the table: the light on the wood, not the screen
    return n
