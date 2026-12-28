# shared pieces for version 2: real lanterns, simple figures far away
from ad_old import *
from ad_china import flick,grounded
import common
PH=lambda n,sz=None,ax=0,**k: template(n,sz,ax,ph=True,**k)
def part(T,*names):
    "only the named pieces of a scanned set, sitting on z=0 and centred"
    L=[x for x in T[0] if any(x[2].startswith(n) for n in names)]; pts=[x[1]@Vector(q) for x in L for q in bpy_box(x[0])]; lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); c=(lo+hi)/2; N=Matrix.Translation((-c.x,-c.y,-lo.z)); return [(a,N@m,n,q) for a,m,n,q in L],hi-lo
def bpy_box(me):
    v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo,hi=v.min(0),v.max(0); return [(x,y,z) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]
def wick(h=.030,st=30.):
    "flame as a soft teardrop: blue at the root, orange, near white in the middle"
    m,t,q,o=newmat('flm'); c=nd(t,'TexCoord').outputs['Generated']; s=nd(t,'SeparateXYZ',[c]); z=s.outputs[2]; lw=nd(t,'LayerWeight',{'Blend':.35}).outputs['Facing']; v=q.val('st',st); r=q.mix(q.ss(z,.05,.34),(.035,.10,.95),q.mix(q.ss(z,.20,.85),(1.,.54,.17),(1.,.30,.045))); e=nd(t,'Emission',[r,q.mul(v,q.mul(q.add(.10,q.mul(q.ss(z,.12,.42),q.sub(1.15,q.mul(z,.55)))),q.sub(1.05,lw)))]); tr=nd(t,'BsdfTransparent'); mx=nd(t,'MixShader',[q.mul(q.sub(1.,q.pw(lw,1.6)),q.add(.35,q.mul(.6,q.ss(z,.1,.4)))),tr.outputs[0],e.outputs[0]]); t.links.new(mx.outputs[0],o.inputs[0])
    b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=24,v_segments=28,radius=1)
    for v_ in b.verts: z_=(v_.co.z+1)/2; k=(math.sin(math.pi*min(1,z_**.62))**.9)*(1-.35*z_)*.36; a=math.atan2(v_.co.y,v_.co.x); up_=.16*math.sin(math.cos(a)*k*9.+.8)*z_**3; v_.co=Vector((math.cos(a)*k*h*1.32+.07*h*z_**2,math.sin(a)*k*h*.62,z_*h*(1+up_)))
    ob=obj('wick',b,[m]); [setattr(p,'use_smooth',True) for p in ob.data.polygons]; ob.visible_shadow=False; return ob,m
def wick2(h=.030,st=9.,seed=0):
    "the flame of a flat wick, made of glowing gas and not of a surface: wide where it leaves the wick, thin as a leaf, an uneven top. what you see is how much gas the eye looks through, so the edges are soft and the foot is almost clear. shape keys to drift between"
    m,t,q,o=newmat('flm'); v=q.val('st',st); z=nd(t,'SeparateXYZ',[nd(t,'TexCoord').outputs['Object']]).outputs[2]; zh=q.mul(z,1./h); em=nd(t,'Emission',[q.mix(q.ss(zh,.03,.26),(.16,.26,1.),(1.,.50,.165)),q.mul(q.mul(v,float(os.environ.get('FLK','34'))),q.add(.10,q.mul(q.ss(zh,.05,.42),.90)))]); t.links.new(em.outputs[0],o.inputs['Volume']); rg=np.random.default_rng(seed+5); ns,nz=28,22
    def leaf(b,k,wd,z0,z1,th): # lens-shaped across: thick in the middle, nothing at the sides
        V=[]; 
        for j in range(nz+1): u=j/nz; V.append([(math.cos(a_),math.sin(a_),u) for a_ in np.linspace(0,2*np.pi,ns+1)[:-1]])
        G=[[b.verts.new((0,0,0)) for _ in r_] for r_ in V]; [b.faces.new((G[j][i],G[j][(i+1)%ns],G[j+1][(i+1)%ns],G[j+1][i])) for j in range(nz) for i in range(ns)]; b.faces.new(G[0][::-1]); b.faces.new(G[-1]); return np.array(V).reshape(-1,3)
    def shape(P0,k,wd,z0,z1,th):
        p=rg.uniform(0,6.28,6); c,s_,u=P0[:,0],P0[:,1],P0[:,2]; w=wd*(.80+.26*np.sin(np.clip(u/.45,0,1)*math.pi/2))*np.clip(1-np.clip((u-.26)/.74,0,1)**1.45,0,1)**.80; w=np.maximum(w,.004); x=np.sign(c)*np.abs(c)**.85*w; d=np.clip(1-(x/np.maximum(w,1e-6))**2,0,1); y=np.sign(s_)*d*th*(.35+.65*np.sin(np.clip(u/.55,0,1)*math.pi/2))*np.clip((1-u)/.35,0,1)**.5
        top=1+u**2*(.10*np.sin(x*5.+p[0])+.05*np.sin(x*13.+p[1])); ln=u**2*.16*math.sin(p[2]); return np.stack([(x+ln+.03*u*np.sin(u*6+p[3]))*h,y*h,(z0+(z1-z0)*u)*h*top],-1)
    def one(nm,wd,z0,z1,th,keys):
        b=bmesh.new(); P0=leaf(b,0,wd,z0,z1,th); ob=obj(nm,b,[m]); A=shape(P0,0,wd,z0,z1,th); [setattr(v_,'co',Vector(A[i_])) for i_,v_ in enumerate(ob.data.vertices)]
        if keys:
            ob.shape_key_add(name='B')
            for k in range(1,5): K=ob.shape_key_add(name=f'k{k}'); K.data.foreach_set('co',shape(P0,k,wd,z0,z1,th).astype(np.float32).ravel())
        ob.visible_shadow=False; return ob
    wb=bmesh.new(); box(wb,(0,0,-.09*h),(.50*h,.07*h,.42*h)); wk_=obj('wickcloth',wb,[mat('wickm',(.018,.013,.010),.95)]) # the flat cloth wick itself, charred
    ob=one('wick',.42,.0,1.16,.15,True); c_=one('wickc',.26,.17,.92,.115,False); c_.parent=ob; wk_.parent=ob; return ob,m
def chimney():
    "lamp glass: clear, smoked toward the top, with a thin reflection. replaces the scan's milky glass so the flame shows"
    m,t,q,o=newmat('chim'); g=nd(t,'TexCoord').outputs['Generated']; z=nd(t,'SeparateXYZ',[g]).outputs[2]; so=q.add(q.mul(q.ss(q.noise(g,3.,6,.6),.35,.75),.30),q.mul(q.ss(z,.45,1.),.62)); so=q.m('MINIMUM',so,.85); d=nd(t,'BsdfTranslucent',[(.60,.42,.26,1)]); tr=nd(t,'BsdfTransparent'); t.links.new(q.mix(so,(.97,.95,.92),(.22,.15,.09)),tr.inputs[0]); a=nd(t,'MixShader',[q.add(.0005,q.mul(so,.0022)),tr.outputs[0],d.outputs[0]]); gl=nd(t,'BsdfAnisotropic',{'Color':(1,1,1,1),'Roughness':.06}); lw=nd(t,'LayerWeight',{'Blend':.18}).outputs['Fresnel']; mx=nd(t,'MixShader',[q.mul(lw,.22),a.outputs[0],gl.outputs[0]]); t.links.new(mx.outputs[0],o.inputs[0]); return m
def onlyother(l,obs):
    k=bpy.data.collections.new('nl'); [k.objects.link(o) for o in obs]; l.light_linking.receiver_collection=k
    for q in k.collection_objects: q.light_linking.link_state='EXCLUDE'
class Lamp:
    "a scanned lantern, 29 cm tall, with a live flame. level(f,v) sets how strongly it burns"
    def __init__(s,loc,e=3.,yaw=0.,tilt=0.,n=1,seed=0,hang=False,flicker=.12,kind='Lantern_01',fz=.074,fh=.034,dirt=(.62,.52,.44),sc=1.,throw=9.,up=.13,st=8.5):
        T=PH(kind); s.e=e; s.n=n; s.seed=seed; s.sc=sc; darken_all([m for x in T[0] if 'glass' not in x[2].lower() for m in x[3]],dirt); s.g,L=put_(T,loc,yaw,sc); s.L=L; s.g.rotation_euler=(0,tilt,yaw)
        for o in L:
            if 'glass' in o.name.lower(): o.visible_shadow=False; o.visible_diffuse=False; o.material_slots[0].link='OBJECT'; o.material_slots[0].material=MO.setdefault('chim',None) or MO.__setitem__('chim',chimney()) or MO['chim']
        s.w,s.m=wick2(fh,seed=seed); s.w.parent=s.g; wk=cube('wk',(0,0,fz+.0005),(.0135,.0028,.0050),MO.get('wkm') or MO.setdefault('wkm',mat('wkm',(.012,.008,.006),1.)),bev=.0004); wk.parent=s.g; wk.visible_shadow=False;  s.w.location=(0,0,fz); s.l=light('POINT',(0,0,fz+fh*.62),e,(1.,.50,.19),.010); s.l.parent=s.g; s.l2=light('POINT',(0,0,fz+fh*.62),e*throw,(1.,.50,.19),.012); s.l2.parent=s.g; s.thr=throw; onlyother(s.l2,L+[s.w]); s.l3=light('POINT',(0,0,.37),e*throw*.20,(1.,.46,.16),.05); s.l3.parent=s.g; onlyother(s.l3,L+[s.w]); s.st=s.m.node_tree.nodes['st'].outputs[0]; s.fl=flicker; s.up=up; s.fs=st; s.lv=lambda t:1.
        if hang: s.hook=stick((loc[0],loc[1],loc[2]+.285*sc),(loc[0],loc[1],loc[2]+.40*sc),.0042,mat('hk',(.05,.04,.035),.5,.8))
    def run(s,lv=None,lean=None,swing=None):
        lv=lv or s.lv; r=s.g.rotation_euler.copy()
        for f in range(1,s.n+1):
            t=(f-1)/FPS; k=lv(t); q=1+s.fl*noise.fractal(Vector((t*5.5,s.seed*3.7,0)),1.,2.,3); s.l.data.energy=s.e*max(0,k)*q; s.l2.data.energy=s.l.data.energy*s.thr; s.l3.data.energy=s.l2.data.energy*s.up; s.st.default_value=s.fs*min(1.,.25+k*.9)*(1 if k>.004 else 0); h=max(.02,min(1.3,k**.45*(1+.22*(q-1)/max(.01,s.fl)*.12*4))); s.w.scale=(max(.02,min(1.1,.35+.65*k**.4)) if k>.004 else .001,)*2+(h if k>.004 else .001,)
            a=lean(t) if lean else (0,0); s.w.rotation_euler=(a[0]+.05*noise.noise(Vector((t*3.1,s.seed,1))),a[1]+.05*noise.noise(Vector((t*2.7,s.seed,2))),0)
            for k_,K in enumerate(s.w.data.shape_keys.key_blocks[1:]): K.value=max(0.,min(.5,.18+.8*noise.noise(Vector((t*4.6,s.seed*2.3,k_*7.1))))); K.keyframe_insert('value',frame=f)
            if swing:
                w=swing(t); s.g.rotation_euler=(r.x+w[0],r.y+w[1],r.z); s.g.keyframe_insert('rotation_euler',frame=f)
                if getattr(s,'piv',0): s.l0=getattr(s,'l0',None) or s.g.location.copy(); s.g.location=s.l0+Vector((0,0,s.piv))-Euler(s.g.rotation_euler).to_matrix()@Vector((0,0,s.piv)); s.g.keyframe_insert('location',frame=f) # it swings from its hook
            for o,p in((s.w,'scale'),(s.w,'rotation_euler')): o.keyframe_insert(p,frame=f)
            s.l.data.keyframe_insert('energy',frame=f); s.l2.data.keyframe_insert('energy',frame=f); s.l3.data.keyframe_insert('energy',frame=f); s.st.keyframe_insert('default_value',frame=f)
        return s
def dust(n,vol,ctr,seed=1,frames=1,size=(.0004,.0012),st=.35,drift=(.02,0,.012),col=(1.,.72,.45)):
    "specks of dust hanging in a beam: lit matter, not sparks"
    r=random.Random(seed); m=mat('dustm',(.75,.68,.60),1.); O=[]
    for c in range(5):
        P_=[(ctr[0]+r.uniform(-.5,.5)*vol[0],ctr[1]+r.uniform(-.5,.5)*vol[1],ctr[2]+r.uniform(-.5,.5)*vol[2],(lambda s:(s,s,s))(r.uniform(*size)*(1 if r.random()<.9 else 2.)))for _ in range(n//5)]; o=scatter('dust',P_,m,sub=1); o.visible_shadow=False; O.append(o)
        if frames>1:
            for f in range(1,frames+1,6): t=(f-1)/FPS; o.location=[drift[i]*t*(.7+.2*c)+.012*noise.noise(Vector((t*.5,c*3.,i*5.))) for i in range(3)]; o.keyframe_insert('location',frame=f)
            lin(o)
    return O

def phone(seq,n,st,start=0,crack=0,w=.0748,h=.1525,t_=.0078,rc=.0105):
    "a plain modern phone lying face up: rounded metal frame, one sheet of glass, fingerprints. seq = first frame of a numbered set. returns the empty, the brightness socket"
    e=link(bpy.data.objects.new('ph',None))
    def rr(w,h,r,k=10): return [(sx*(w/2-r)+r*math.cos(a0+j/k*math.pi/2),sy*(h/2-r)+r*math.sin(a0+j/k*math.pi/2)) for sx,sy,a0 in((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,1.5*math.pi)) for j in range(k+1)]
    b=bmesh.new(); L=[]
    for z,i in((0.,.0016),(.0004,.0006),(.0014,0.),(t_-.0014,0.),(t_-.0004,.0005),(t_,.0014)): L.append([b.verts.new((x,y,z)) for x,y in rr(w-2*i,h-2*i,rc-i)])
    for a,c in zip(L,L[1:]): [b.faces.new((a[j],a[(j+1)%len(a)],c[(j+1)%len(a)],c[j])) for j in range(len(a))]
    b.faces.new(L[0][::-1]); b.faces.new(L[-1]); fr=grime(mat('phf',(.10,.10,.105),.34,.9),.14,70); o=obj('phb',b,[fr]); o.parent=e; [setattr(p,'use_smooth',True) for p in o.data.polygons if len(p.vertices)==4]
    b=bmesh.new(); i=.0019; O=rr(w-2*i,h-2*i,rc-i); f=b.faces.new([b.verts.new((x,y,0)) for x,y in O]); ul=b.loops.layers.uv.new('UVMap'); W,H=w-.0062,h-.0062
    for l in f.loops: l[ul].uv=(.5+l.vert.co.x/W,.5+l.vert.co.y/H)
    m,t,q,o_=newmat('scr'); uv=nd(t,'TexCoord').outputs['UV']; tx=t.nodes.new('ShaderNodeTexImage'); im=bpy.data.images.load(seq); im.source='SEQUENCE'; tx.image=im; tx.extension='CLIP'; tx.image_user.frame_duration=n; tx.image_user.frame_start=1; tx.image_user.use_auto_refresh=True; t.links.new(uv,tx.inputs[0]); v=q.val('on',1.); sm=q.noise(uv,2.4,8,.68,1.6); sc=nd(t,'TexNoise',{'Vector':nd(t,'Mapping',[uv,None,(0,0,.6),(3.,90.,1.)]).outputs[0],'Scale':1.6,'Detail':4.}).outputs[0]
    pr=nd(t,'BsdfPrincipled',{'Base Color':(.003,.003,.004,1),'Roughness':q.add(.045,q.add(q.mul(q.ss(sm,.44,.66),.26),q.mul(q.ss(sc,.62,.72),.12)))}); tex_=tx.outputs[0]
    if crack: # one impact near a corner: long cracks running out, short ones across
        rg=random.Random(crack); cb=bmesh.new(); P0=Vector((w*.30,h*.34,0))
        def line(a,d,L_,wd,dep):
            p=Vector(a)
            for k in range(int(L_/.004)):
                d=(d+Vector((rg.gauss(0,.022),rg.gauss(0,.022),0))+(Vector((-d.y,d.x,0))*rg.gauss(0,.22) if rg.random()<.06 else Vector((0,0,0)))).normalized(); p2=p+d*.004
                if abs(p2.x)>w/2-.0024 or abs(p2.y)>h/2-.0024: break
                s=Vector((-d.y,d.x,0))*wd*(1-.6*k*.004/L_); cb.faces.new([cb.verts.new(c) for c in(p-s,p+s,p2+s,p2-s)]); p=p2
                if dep and rg.random()<.16: line(p,Vector((d.y,-d.x,0))*rg.choice((-1,1))+d*.7,L_*.4,wd*.7,dep-1)
        [line(P0,Vector((math.cos(a),math.sin(a),0)),L_,wd_,1) for a,L_,wd_ in[(k_*.419+rg.gauss(0,.10),rg.choice((.016,.030,.055,.10,.15,.18,.18)),rg.uniform(.00005,.00019)) for k_ in range(15)]]
        for rr_,ga in((.0034,.35),(.0062,.5),(.0105,.68),(.018,.80)): # broken rings between the long cracks
            a=0.
            while a<6.28:
                da=rg.uniform(.25,.55)
                if rg.random()>ga: p1=P0+Vector((math.cos(a),math.sin(a),0))*rr_*rg.uniform(.85,1.12); p2=P0+Vector((math.cos(a+da),math.sin(a+da),0))*rr_*rg.uniform(.85,1.12); s_=Vector((-(p2-p1).y,(p2-p1).x,0)).normalized()*rg.uniform(.00004,.00010); cb.faces.new([cb.verts.new(c) for c in(p1-s_,p1+s_,p2+s_,p2-s_)])
                a+=da
        for _ in range(150): # crushed glass where it hit
            a,d_=rg.uniform(0,6.28),abs(rg.gauss(0,.0019)); c_=P0+Vector((math.cos(a)*d_,math.sin(a)*d_,rg.uniform(0,.00012))); q_=rg.uniform(.00012,.00045); th=rg.uniform(0,6.28); cb.faces.new([cb.verts.new(c_+Vector((math.cos(th+k_)*q_,math.sin(th+k_)*q_,rg.uniform(0,.00018)))) for k_ in(0,2.1,4.0)])
        gm=mat('crk',(.62,.66,.70),.22,.1); P(gm).inputs['Emission Color'].default_value=(.62,.72,.95,1); P(gm).inputs['Emission Strength'].default_value=.30; co=obj('crk',cb,[gm],(0,0,t_+.00012)); co.parent=e
    em=nd(t,'Emission',[tex_,q.mul(v,st)]); ad=nd(t,'AddShader',[pr.outputs[0],em.outputs[0]]); t.links.new(ad.outputs[0],o_.inputs[0]); s=obj('scr',b,[m],(0,0,t_+.00006)); s.parent=e; return e,v.node.outputs[0]
