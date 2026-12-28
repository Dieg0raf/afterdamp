# people: Rocketbox avatars (MIT) driven by its motion-capture clips, retargeted bone by bone
from f2_kit import *
import glob
AN={}; AV={}; CAST=[]
def clip(n):
    if n not in AN:
        z=np.load(f'{R}/cache/anim/{n}.npz'); N=[str(x) for x in z['names']]; AN[n]=(N,{k:i for i,k in enumerate(N)},z['R'],z['H'],float(z['fps']))
    return AN[n]
def avatar(n):
    "load once; returns template dict"
    if n in AV: return AV[n]
    p=glob.glob(f'{R}/dl/rb/Avatars/*/{n}/Export/{n}.fbx')[0]; b=set(bpy.data.objects); m0=set(bpy.data.materials); bpy.ops.import_scene.fbx(filepath=p,use_anim=False); o=[x for x in bpy.data.objects if x not in b]
    arm=[x for x in o if x.type=='ARMATURE'][0]; me=[x for x in o if x.type=='MESH']; T=os.path.dirname(p)+'/../Textures/'
    for m in [x for x in bpy.data.materials if x not in m0]:
        t=m.node_tree; k=m.name.split('.')[0]; kind='head' if 'head' in k else 'opacity' if 'opac' in k else 'body'; g=lambda s:(glob.glob(T+f'*{kind}*{s}*.jpg')+glob.glob(T+f'*{kind}*{s}*.png')+[None])[0]
        for x in list(t.nodes): t.nodes.remove(x)
        out=t.nodes.new('ShaderNodeOutputMaterial'); q=M(t); p_=nd(t,'BsdfPrincipled'); t.links.new(p_.outputs[0],out.inputs[0]); c=g('color'); im=q.img(c) if c else None
        oi=nd(t,'ObjectInfo'); 
        if im:
            hs=nd(t,'HueSaturation',{'Saturation':1.,'Color':im.outputs[0]}); (t.links.new(oi.outputs['Alpha'],hs.inputs['Saturation']) if kind=='body' else None); t.links.new(q.mix(1. if kind=='body' else .35,hs.outputs[0],oi.outputs['Color'],'MULTIPLY'),p_.inputs['Base Color'])
            if kind=='opacity': t.links.new(im.outputs[1],p_.inputs['Alpha'])
        nm=g('normal'); nr=None
        if nm and kind!='opacity': x=q.img(nm,True); w=nd(t,'NormalMap',{0:.9,1:x.outputs[0]}); nr=w.outputs[0]
        if kind!='opacity' and im: # tell skin from cloth by its colour, then treat each as what it is
            tc=nd(t,'TexCoord'); go=tc.outputs['Generated']; uv=tc.outputs['UV']; sp=nd(t,'SeparateColor',[im.outputs[0]]); R1,G1,B1=sp.outputs[0],sp.outputs[1],sp.outputs[2]; rb=q.div(q.sub(R1,B1),q.add(R1,.02)); gr=q.div(G1,q.add(R1,.02)); sk=q.mul(q.mul(q.ss(rb,.34,.52),q.ss(gr,.86,.74)),q.mul(q.ss(gr,.28,.40),q.ss(R1,.035,.10)))
            if kind=='head': sk=q.m('MAXIMUM',sk,q.mul(q.ss(R1,.05,.12),.9))
            n1=q.noise(uv,38.,5,.6); n2=q.noise(uv,420.,3,.6); vo=nd(t,'TexVoronoi',{'Vector':uv,'Scale':520.}); vo.feature='SMOOTH_F1'
            base=p_.inputs['Base Color'].links[0].from_socket; blot=q.mix(q.mul(sk,q.ss(n1,.35,.68,0.,.55)),base,q.mix(1.,base,(1.10,.80,.74),'MULTIPLY')); t.links.new(blot,p_.inputs['Base Color'])
            t.links.new(q.mul(sk,.22),p_.inputs['Subsurface Weight']); p_.inputs['Subsurface Radius'].default_value=(1.,.32,.16); p_.inputs['Subsurface Scale'].default_value=.007
            rs=q.add(.40,q.mul(n1,.26)); t.links.new(q.add(q.mul(sk,rs),q.mul(q.sub(1.,sk),.90 if kind=='body' else .62)),p_.inputs['Roughness']); t.links.new(q.add(.18,q.mul(sk,.26)),p_.inputs['Specular IOR Level']); 
            pore=nd(t,'Bump',{'Strength':.16,'Distance':.0006,'Height':q.add(q.mul(vo.outputs[0],.7),q.mul(n2,.5))}); nr and t.links.new(nr,pore.inputs['Normal'])
            if kind=='body': # folds: long soft creases that pull across the body, plus the weave
                mp=nd(t,'Mapping',[go]); mp.inputs['Scale'].default_value=(5.,3.2,9.); mp.inputs['Rotation'].default_value=(.35,.5,.2); f1=q.noise(mp.outputs[0],1.5,3,.5,1.1); fr=q.m('ABSOLUTE',q.sub(f1,.5)); fo=nd(t,'Bump',{'Strength':.55,'Distance':.022,'Height':q.mul(q.sub(1.,sk),q.pw(q.sub(1.,q.mul(fr,2.)),3.))}); t.links.new(pore.outputs[0],fo.inputs['Normal']); we=nd(t,'Bump',{'Strength':.20,'Distance':.0008,'Height':q.mul(q.sub(1.,sk),q.noise(uv,900.,2,.7))}); t.links.new(fo.outputs[0],we.inputs['Normal']); t.links.new(we.outputs[0],p_.inputs['Normal']); t.links.new(q.mul(q.sub(1.,sk),.18),p_.inputs['Sheen Weight'])
            else: t.links.new(pore.outputs[0],p_.inputs['Normal'])
        else: p_.inputs['Roughness'].default_value=.6; p_.inputs['Specular IOR Level'].default_value=.2
    bpy.context.view_layer.update(); W=arm.matrix_world.copy(); names=[x.name for x in arm.data.bones]; RL={}
    for x in arm.data.bones: RL[x.name]=(np.array((x.parent.matrix_local.inverted()@x.matrix_local if x.parent else x.matrix_local))[:3,:3],x.parent.name if x.parent else None)
    hip=(W@arm.data.bones['Bip01 Pelvis'].head_local); d=dict(arm=arm,me=me,W=W,names=names,RL=RL,hip=np.array(hip),extra=[x for x in o if x not in me and x is not arm]); AV[n]=d
    for x in o: x.hide_render=True; x.hide_viewport=True
    return d
SKIP=('Eye','Mouth','Lip','Cheek','Nose','Jaw','Tongue','Caninus','Masseter')
def rot(ax,a):
    c,s=math.cos(a),math.sin(a); x,y,z=ax; C=1-c; return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def person(av,cl,loc=(0,0,0),yaw=0,n=1,phase=0.,speed=1.,tint=(1,1,1),sc=1.,fn=None,travel=True,start=1,sat=1.):
    """place one actor for n frames. cl = clip name, or [(clip, seconds)] played in turn with short blends.
    walks and runs travel along the facing direction. fn(t,Rw,idx,hip)->(Rw,hip) may bend the pose in world space (actor faces -Y before yaw)"""
    d=avatar(av); a=d['arm'].copy(); a.data=d['arm'].data; a.animation_data_clear(); link(a); a.hide_render=a.hide_viewport=False; ms=[]
    for m in d['me']:
        c=m.copy(); link(c); c.hide_render=c.hide_viewport=False; c.parent=a; c.matrix_parent_inverse=Matrix(); c.matrix_basis=d['arm'].matrix_basis.inverted()@Matrix() if False else m.matrix_basis.copy(); c.matrix_parent_inverse=m.matrix_parent_inverse.copy(); c.color=(*tint,sat); ms.append(c)
        for q in c.modifiers:
            if q.type=='ARMATURE': q.object=a
    Z=Matrix.Translation(loc)@Matrix.Rotation(yaw,4,'Z')@Matrix.Diagonal((sc,sc,sc,1)); W=d['W']; a.matrix_world=Z@W; Wi=np.array(W.to_3x3().normalized()).T; seq=[(cl,1e9)] if isinstance(cl,str) else cl
    def sample(t):
        t=t*speed+phase; off=np.zeros(3); s0=0
        for i,(c,dur) in enumerate(seq):
            if t<dur or i==len(seq)-1: break
            t-=dur
            N,I,Rr,H,fps=clip(c); T=len(Rr)-1; p=I['Bip01 Pelvis']; off=off+(H[-1,p]-H[0,p])*np.array([1,1,0])*(dur*fps/T)
        N,I,Rr,H,fps=clip(c); T=len(Rr)-1; p=I['Bip01 Pelvis']; f=t*fps; cyc=math.floor(f/T); f-=cyc*T; k=int(f); u=f-k; k2=min(k+1,T); X=Rr[k]*(1-u)+Rr[k2]*u; h=H[k,p]*(1-u)+H[k2,p]*u; tr=(H[-1,p]-H[0,p])*np.array([1,1,0]); h=h-H[0,p]*np.array([1,1,0])+(tr*cyc+off if travel else -tr*(k+u)/T*0); return I,X,h
    B=[b for b in d['names'] if not any(s in b for s in SKIP)]; Q=np.zeros((n,len(B),4)); L=np.zeros((n,3)); prev={}
    for f in range(n):
        t=f/FPS; I,X,h=sample(t); X=X.copy(); h=h.copy()
        if fn: X,h=fn(t,X,I,h)
        done={}
        for j,b in enumerate(B):
            RLb,par=d['RL'][b]; Pm=done.get(par,np.eye(3)) if par else np.eye(3)
            if b in I: G=Wi@X[I[b]]; U,_,V=np.linalg.svd(G); G=U@V; bs=(Pm@RLb).T@G
            else: bs=np.eye(3); G=Pm@RLb
            done[b]=Pm@RLb@bs; q=Matrix(bs.tolist()).to_quaternion()
            if b in prev and q.dot(prev[b])<0: q.negate()
            prev[b]=q; Q[f,j]=q
        # hip travel: difference from this avatar's own rest hip, expressed in the pelvis bone's rest frame
        k=d['hip'][2]/(.92 if av.startswith(('Female','Medical_F','Business_F')) else .9); want=np.array([h[0]*1.,h[1]*1.,h[2]*k]); dl=want-np.array([d['hip'][0]*0+0,0,d['hip'][2]]); dl=dl+np.array([-d['hip'][0]*0,0,0]); v=(W.to_3x3().inverted()@Vector(dl)); L[f]=np.array(d['arm'].data.bones['Bip01 Pelvis'].matrix_local.to_3x3().inverted()@v)
    for j,b in enumerate(B): a.pose.bones[b].rotation_mode='QUATERNION'
    if n==1:
        for j,b in enumerate(B): a.pose.bones[b].rotation_quaternion=Q[0,j]
        a.pose.bones['Bip01 Pelvis'].location=L[0]
    else:
        act=bpy.data.actions.new('p'); a.animation_data_create(); a.animation_data.action=act; pb=a.pose.bones['Bip01 Pelvis']; 
        for b in B: a.pose.bones[b].keyframe_insert('rotation_quaternion',frame=start)
        pb.keyframe_insert('location',frame=start); fr=np.arange(start,start+n,dtype=np.float64); ix={b:j for j,b in enumerate(B)}
        for l in act.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        b=fc.data_path.split('"')[1]; v=L[:,fc.array_index] if 'location' in fc.data_path else Q[:,ix[b],fc.array_index]; fc.keyframe_points.clear(); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.stack([fr,v],1).ravel()); fc.keyframe_points.foreach_set('interpolation',np.ones(n,dtype=np.int32)); fc.update()
    CAST.append(dict(a=a,ms=ms,av=av)); a['av']=av; a['cl']=str(cl); a['ph']=float(phase); a['n']=n; return a,ms
def attach(o,a,bone,loc=(0,0,0),rot_=(0,0,0),sc=1.):
    "fix a prop to a bone, in metres in the bone's own axes from its head"
    c=o.constraints.new('CHILD_OF') if False else None; e=link(bpy.data.objects.new('hold',None)); k=e.constraints.new('COPY_TRANSFORMS'); k.target=a; k.subtarget=bone; e2=link(bpy.data.objects.new('hold2',None)); e2.parent=e; s=a.matrix_world.to_scale().x; e2.scale=(1/s,)*3; o.parent=e2; o.location=loc; o.rotation_euler=rot_; o.scale=(sc,)*3; return e
def lowest(a,ms):
    "height of the lowest vertex, in metres, for checking contact with the ground"
    dg=bpy.context.evaluated_depsgraph_get(); z=9
    for m in ms: e=m.evaluated_get(dg); v=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',v); w=np.array(e.matrix_world); v=v.reshape(-1,3); z=min(z,float((v@w[2,:3]+w[2,3]).min()))
    return z

ARM=lambda s:tuple(f'Bip01 {s} {k}' for k in('UpperArm','Forearm','Hand','Finger'))
LEG=lambda s:tuple(f'Bip01 {s} {k}' for k in('Thigh','Calf','Foot','Toe'))
def turn(X,I,keys,Rm):
    "turn whole limb (all bones whose names start with any key) in world space"
    for n,i in I.items():
        if n.startswith(keys): X[i]=Rm@X[i]
    return X
UP=('Bip01 Spine','Bip01 Neck','Bip01 Head','Bip01 L Clav','Bip01 R Clav','Bip01 L UpperArm','Bip01 L Forearm','Bip01 L Hand','Bip01 L Finger','Bip01 R UpperArm','Bip01 R Forearm','Bip01 R Hand','Bip01 R Finger','Bip01 Ponytail','Bip01 MJaw','Bip01 REye','Bip01 LEye')
def topple(t0,dur,ang=86,axis=(1,0,0),thick=.13,spin=0,knees=35,arms=60,cf=.9,ez=.75):
    """a body losing its legs: buckles at the knees, then goes over like a dropped weight and stays down.
    axis (1,0,0) with positive angle falls forward (toward -Y, the facing side); negative falls backward"""
    N0,I0,R0,_,_=clip('m_idle_neutral_01')
    def fn(t,X,I,h):
        u=max(0,min(1,(t-t0)/dur)); s=1 if ang>0 else -1
        if u>0:
            w=ease(min(1,u*1.8)); X[:]=X*(1-w)+np.stack([R0[0][I0[n]] if n in I0 else X[i] for n,i in I.items()])*w
            a=math.radians(ang)*(u**1.9); b=math.sin(math.pi*u**ez)*(1-u)**.15; e=ease(u)
            for S_1,f in(('L',1.),('R',.6)):
                kn=math.radians(knees*2)*b*f; q=math.radians(9 if S_1=='L' else -7)*e; turn(X,I,(f'Bip01 {S_1} Thigh',),rot((0,0,1),0)@rot((1,0,0),-kn*.7)); turn(X,I,(f'Bip01 {S_1} Calf',f'Bip01 {S_1} Foot',f'Bip01 {S_1} Toe'),rot((1,0,0),kn*cf)); turn(X,I,LEG(S_1),rot((0,1,0),q)); turn(X,I,(f'Bip01 {S_1} Foot',f'Bip01 {S_1} Toe'),rot((1,0,0),math.radians(48)*e*s))
            turn(X,I,ARM('L'),rot((0,1,0),-math.radians(arms*.9)*w)@rot((1,0,0),-math.radians(70)*b)); turn(X,I,ARM('R'),rot((0,1,0),math.radians(arms*.55)*w)@rot((1,0,0),-math.radians(45)*b)); turn(X,I,('Bip01 L Forearm','Bip01 L Hand','Bip01 L Finger'),rot((0,1,0),-math.radians(55)*e)); turn(X,I,UP,rot((1,0,0),math.radians(24)*b*s)); turn(X,I,('Bip01 Head',),rot((0,0,1),math.radians(50)*e))
            X[:]=rot(axis,a)@X; h=np.array([h[0],h[1],0])+np.array([0,-s,0])*h[2]*math.sin(abs(a))*.8+np.array([0,0,max(thick,h[2]*(1-.2*b)*math.cos(a))])
            if spin: X[:]=rot((0,0,1),math.radians(spin)*u)@X
        return X,h
    return fn
def aim_arms(t0,side='R',pitch=90,yaw=0,both=False):
    "raise an arm straight out in front (cover, pointing, torch, lantern)"
    def fn(t,X,I,h):
        u=min(1,max(0,(t-t0)/.25)) if t0>=0 else 1
        for s in (('L','R') if both else (side,)): turn(X,I,ARM(s),rot((0,0,1),math.radians(yaw))@rot((1,0,0),-math.radians(pitch)*u))
        return X,h
    return fn
def chain(*F):
    def fn(t,X,I,h):
        for f in F: X,h=f(t,X,I,h)
        return X,h
    return fn
def duck(a=22,head=15):
    "run hunched, head down, one forearm over the head"
    def fn(t,X,I,h):
        turn(X,I,UP,rot((1,0,0),math.radians(a))); turn(X,I,('Bip01 Head',),rot((1,0,0),math.radians(head))); h=h.copy(); h[2]-=.05; return X,h
    return fn

def skid(t0,tau=.24):
    "the run stops with the hit: the last speed dies away instead of carrying the body along the road"
    S_={}
    def fn(t,X,I,h):
        h=h.copy(); g=h[:2].copy()
        if t<=t0: S_['v']=(g-S_['g'])*FPS if 'g' in S_ else g*0; S_['g']=g; S_["z"]=h[2]
        else:
            k=t-t0; h[2]=S_["z"]; h[:2]=S_['g']+S_['v']*tau*(1-math.exp(-k/tau))
        return X,h
    return fn
def lie_flat(t0,dur,z=dict(UpperArm=-.30,Forearm=-.15,Hand=-.06,Thigh=-.16,Calf=-.06),spine=-.02):
    "once down, every limb lies along the road: swing each bone until its slope is the one a resting body has"
    ax=np.array([1.,0,0])
    def to(X,I,b,keys,zt,w):
        d=X[I[b]]@ax; hz=np.hypot(d[0],d[1]); 
        if hz<1e-3: return
        zz=d[2]*(1-w)+zt*w; q=math.sqrt(max(0,1-zz*zz)); e_=np.array([d[0]/hz*q,d[1]/hz*q,zz]); c=np.cross(d,e_); s_=np.linalg.norm(c)
        if s_>1e-6: turn(X,I,keys,rot(c/s_,math.atan2(s_,float(d@e_))))
    def fn(t,X,I,h):
        w=ease(max(0,min(1,(t-t0)/dur)))
        if w>0:
            to(X,I,'Bip01 Spine1',UP,spine,w)
            for k in 'LR':
                to(X,I,f'Bip01 {k} UpperArm',ARM(k),z.get(k+'UpperArm',z['UpperArm']),w); to(X,I,f'Bip01 {k} Forearm',ARM(k)[1:],z.get(k+'Forearm',z['Forearm']),w); to(X,I,f'Bip01 {k} Hand',ARM(k)[2:],z.get(k+'Hand',z['Hand']),w); to(X,I,f'Bip01 {k} Thigh',LEG(k),z.get(k+'Thigh',z['Thigh']),w); to(X,I,f'Bip01 {k} Calf',LEG(k)[1:],z.get(k+'Calf',z['Calf']),w)
        return X,h
    return fn
def sprawl(t0,dur,L=(20,-46),R=(-6,10),arm=(34,-52),roll=0.):
    "nobody lands straight as a plank: one leg stays bent out to the side, one arm ends up away from the body"
    def fn(t,X,I,h):
        w=ease(max(0,min(1,(t-t0)/dur)))
        if w>0:
            for k,(a_,b_) in dict(L=L,R=R).items(): turn(X,I,LEG(k),rot((0,0,1),math.radians(a_)*w)); turn(X,I,LEG(k)[1:],rot((0,0,1),math.radians(b_)*w))
            turn(X,I,ARM('L'),rot((0,0,1),math.radians(arm[0])*w)); turn(X,I,ARM('L')[1:],rot((0,0,1),math.radians(arm[1])*w))
            if roll: # comes to rest half on one side: one shoulder and one hip up
                Rr=rot((0,1,0),math.radians(roll)*w); X[:]=np.stack([Rr@m for m in X])
                for k in 'LR': turn(X,I,LEG(k)[2:],rot((1,0,0),math.radians(30)*w))
        return X,h
    return fn
def parts_low(a,ms,z0=0.):
    "lowest point of each body part above z0, for checking that a body lies on the ground"
    dg=bpy.context.evaluated_depsgraph_get(); o={}
    for m in ms:
        e=m.evaluated_get(dg); n=len(e.data.vertices); v=np.empty(n*3,np.float32); e.data.vertices.foreach_get('co',v); w=np.array(e.matrix_world); z=v.reshape(-1,3)@w[2,:3]+w[2,3]-z0; g=[x.name.replace('Bip01 ','') for x in m.vertex_groups]
        for i,q in enumerate(m.data.vertices):
            if q.groups: k=g[max(q.groups,key=lambda r:r.weight).group].rstrip('0123456789'); o[k]=min(o.get(k,9),float(z[i]))
    return {k:round(x,3) for k,x in sorted(o.items()) if any(j in k for j in('Spine','Arm','arm','Hand','Thigh','Calf','Foot','Head','Pelvis','Toe'))}
def ground_fix(a,ms,n,z0=0.,step=1,f0=1,sink=None):
    "for falls and crawls: measure the lowest point of the body each frame and set it on the ground"
    S=common.S; Z=[]; base=a.location.z
    for f in range(f0,n+1,step): S.frame_set(f); Z.append((f,lowest(a,ms)))
    e=[z-z0 for _,z in Z]
    if sink: q,fa,fb=sink; e=[d+q*ease(max(0,min(1,(f-fa)/(fb-fa)))) for (f,_),d in zip(Z,e)] # soft parts give: the weight of the body presses it down
    for (f,_),d in zip(Z,e): a.location.z=base-d; a.keyframe_insert('location',index=2,frame=f)
    print('NOTE ground fix',a.name,'was',round(min(e),3),round(max(e),3)); S.frame_set(1)

AVN={}
def wear(a,av,bone,T,M,sc=1.):
    "fix a prop template (or object) to a bone. M places it on the avatar standing at the origin in its rest pose, facing -Y, metres"
    d=avatar(av); B=d['W']@d['arm'].data.bones[bone].matrix_local; e=link(bpy.data.objects.new('hold',None)); k=e.constraints.new('COPY_TRANSFORMS'); k.target=a; k.subtarget=bone; L=B.inverted()@M@Matrix.Scale(sc,4); out=[]
    if isinstance(T,tuple):
        for me,mw,nm,_ in T[0]: o=link(bpy.data.objects.new(nm,me)); o.parent=e; o.matrix_parent_inverse=Matrix(); o.matrix_basis=L@mw; out.append(o)
    else: T.parent=e; T.matrix_parent_inverse=Matrix(); T.matrix_basis=L@T.matrix_basis; out.append(T)
    return out
def rest(av,bone): d=avatar(av); return (d['W']@d['arm'].data.bones[bone].matrix_local).translation.copy()
def headtop(av):
    d=avatar(av)
    if 'top' not in d:
        z=-9;c=[];h=rest(av,'Bip01 Head')
        for m in d['me']:
            v=np.empty(len(m.data.vertices)*3,np.float32); m.data.vertices.foreach_get('co',v); W=np.array(d['arm'].matrix_basis@m.matrix_parent_inverse@m.matrix_basis); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]; c.append(v)
        v=np.concatenate(c); w=v[(v[:,2]>h.z+.09)&(np.abs(v[:,0]-h.x)<.16)]; d['top']=(float(w[:,2].max()),float((w[:,0].max()+w[:,0].min())/2),float((w[:,1].max()+w[:,1].min())/2),float(w[:,1].max()-w[:,1].min()),float(w[:,0].max()-w[:,0].min()))
    return d['top']
