# real hair: thousands of separate strands grown on each actor's own head, lying the way combed, tied, curly or cropped hair lies
from ad_people import *
import common
from mathutils.bvhtree import BVHTree
HM={}
def hairmat(mel=.93,red=.45,rough=.30,gray=0.):
    k=(mel,red,rough)
    if k in HM: return HM[k]
    m,t,q,o=newmat('hair'); b=t.nodes.new('ShaderNodeBsdfHairPrincipled'); b.model='CHIANG'; b.parametrization='MELANIN'
    for n,v in(('Melanin',mel),('Melanin Redness',red),('Roughness',rough),('Radial Roughness',.42),('Coat',0.),('Random Color',.25),('Random Roughness',.35)):
        if n in b.inputs: b.inputs[n].default_value=v
    i=nd(t,'HairInfo'); 
    if 'Random' in b.inputs and 'Random' in i.outputs: t.links.new(i.outputs['Random'],b.inputs['Random'])
    t.links.new(b.outputs[0],o.inputs[0]); HM[k]=m; return m
def headmesh(av):
    "head skin in rest space, metres: triangles, their uv and which picture they use"
    d=avatar(av)
    if 'hm' in d: return d['hm']
    P_=[];F=[];U=[];K=[];n0=0; im={}
    for m in d['me']:
        W=np.array(d['arm'].matrix_basis@m.matrix_parent_inverse@m.matrix_basis); me=m.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@W[:3,:3].T+W[:3,3]; me.calc_loop_triangles(); uv=me.uv_layers[0].data
        kind=[('head' if 'head' in (s.material.name if s.material else '') else 'op' if 'opac' in (s.material.name if s.material else '') else 'body') for s in m.material_slots]
        for s in m.material_slots:
            if s.material and 'head' in s.material.name:
                for x in s.material.node_tree.nodes:
                    if x.type=='TEX_IMAGE' and x.image.colorspace_settings.name!='Non-Color': im['i']=x.image
        for t in me.loop_triangles:
            k=kind[t.material_index]
            if k=='body': continue
            F.append([i+n0 for i in t.vertices]); U.append([tuple(uv[l].uv) for l in t.loops]); K.append(k)
        P_.append(v); n0+=len(v)
    P_=np.concatenate(P_); I=im['i']; w,h=I.size; px=np.empty(w*h*4,np.float32); I.pixels.foreach_get(px); px=px.reshape(h,w,4)[...,:3]
    d['hm']=(P_,np.array(F),np.array(U),np.array(K),px); return d['hm']
def smoothhead(av):
    "the head skin rounded off, so hair does not lie in flat facets"
    d=avatar(av)
    if 'bv' in d: return d['bv']
    P_,F,U,K,px=headmesh(av); hd=F[K=='head']; b=bmesh.new(); V={}
    for i in np.unique(hd): V[int(i)]=b.verts.new(P_[i])
    for f in hd:
        try: b.faces.new([V[int(i)] for i in f])
        except ValueError: pass
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004); me=bpy.data.meshes.new('sm'); b.to_mesh(me); b.free(); o=link(bpy.data.objects.new('sm',me)); q=o.modifiers.new('s','SUBSURF'); q.levels=2; q.render_levels=2; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); d['bv']=BVHTree.FromPolygons([v.co.copy() for v in e.data.vertices],[tuple(f.vertices) for f in e.data.polygons]); bpy.data.objects.remove(o); return d['bv']
def meshpony(av):
    "centre line of a ponytail that is modelled into the head, top to bottom, or None"
    P_,F,U,K,px=headmesh(av); V=P_[np.unique(F[K=='head'])]; z,x,y,dy,dx=headtop(av); nk=rest(av,'Bip01 Neck'); q=V[(V[:,1]>max(nk.y+.085,y+.055))&(V[:,2]<z-.12)&(np.abs(V[:,0]-x)<.12)]
    if len(q)<12: return None
    e=np.linspace(q[:,2].max(),q[:,2].min(),6); o=[]
    for a,b in zip(e[:-1],e[1:]): w=q[(q[:,2]<=a+.004)&(q[:,2]>=b-.004)]; (o.append(w.mean(0)) if len(w)>2 else None)
    return o
def grow(av,style='combed',n=16000,L=.055,tie=None,seed=1,dark=.42,lift=.0035,frizz=.014,line=.50,curl=0.,nape=-.62,r0=.00030,top=9.,clump=.55,mess=0.):
    """strands in rest space. style: combed (falls from the crown), tied (runs to the tie point), crop (stands off the scalp), long (falls past the shoulders)
    dark = how bright the head picture may be and still count as hair; line = height of the front hairline"""
    P_,F,U,K,px=headmesh(av); r=np.random.default_rng(seed); z,cx,cy,dy,dx=headtop(av); C=np.array([cx,cy,z-.115]); hd=F[K=='head']; ud=U[K=='head']; T=P_[hd]; nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nr,axis=1); nr/=ar[:,None]+1e-12; ce=T.mean(1)
    if ((nr*(ce-C)).sum(1)*ar).sum()<0: nr=-nr
    ok=ce[:,2]>z-.34; pr=ar*ok; i=r.choice(len(T),n*4,p=pr/pr.sum()); a,b=r.random(n*4),r.random(n*4); f=a+b>1; a[f],b[f]=1-a[f],1-b[f]; w=np.stack([1-a-b,a,b],-1); p=(T[i]*w[...,None]).sum(1); uv=(ud[i]*w[...,None]).sum(1); N=nr[i]; h,wd=px.shape[:2]; c=px[np.clip((uv[:,1]%1*h).astype(int),0,h-1),np.clip((uv[:,0]%1*wd).astype(int),0,wd-1)]; lum=c@np.array([.21,.72,.07])
    d=(p-C)/np.linalg.norm(p-C,axis=1)[:,None]; fr=np.clip(-d[:,1],0,1); hl=np.where(d[:,1]<-.15,line*np.clip((fr-.15)/.55,0,1)+.18,np.where(d[:,1]<.25,.02,nape)); keep=(lum<dark)&(d[:,2]>hl+r.normal(0,.03,n*4))&(p[:,2]<z-.115 if top<9 else True); p,N,d=p[keep][:n],N[keep][:n],d[keep][:n]; n=len(p)
    bv=smoothhead(av); S=9 if style!='long' else 16; gi=r.choice(n,min(n,420),replace=False); near_=np.argmin(((p[:,None,:]-p[gi][None])**2).sum(-1),1) if n<30000 else np.zeros(n,int); cl=near_; cj_=r.normal(0,1,420)[cl]; ln=L*r.uniform(.65,1.15,n); fz=r.random(n)<frizz; lf=lift*(1+mess*2.2*np.abs(cj_)); off=np.where(fz,lf*r.uniform(1.3,2.8,n),lf*r.uniform(.15,1.,n)); crown=np.array([cx,cy+.02,z]); X=np.zeros((n,S,3)); X[:,0]=p-N*.001; q=p.copy(); st=ln/(S-1); dr=np.zeros((n,3)); ph=r.uniform(0,6.283,n); cj=r.normal(0,1,(420,3))
    tp=np.array(tie) if tie is not None else None; j_=r.normal(0,1,(n,3))
    for s in range(1,S):
        if style=='tied': g=tp-q
        elif style=='crop': g=N*1.4+np.array([0,.25,-.5])
        else: g=(q-crown)*np.array([1,1,.4])*np.clip(1-s/S,0,1)[...,None]*1.5+np.array([0,.03,-.16]) if style=='combed' else np.array([0,.012,-.16])+(q-crown)*np.array([1.,1.,0])*max(0,.8-s*.22)-((q-np.array([cx,cy+.03,0]))*np.array([1,1,0])*np.clip(np.hypot(q[:,0]-cx,q[:,1]-cy-.03)-.088,0,.1)[:,None]*22. if s>3 else 0)
        g=g/np.linalg.norm(g,axis=1)[:,None] if g.ndim==2 else np.tile(g/np.linalg.norm(g),(n,1))
        g=g+j_*(.07+.16*fz[:,None])+cj[cl]*(.13+mess)+r.normal(0,.035,(n,3)); dr=dr*.55+g; dr/=np.linalg.norm(dr,axis=1)[:,None]; q2=q+dr*st[:,None]
        if style!='crop':
            for k in range(n):
                co,no,_,di=bv.find_nearest(Vector(q2[k]))
                if co is None: continue
                no=np.array(no); v=q2[k]-np.array(co); out=float(v@no); o_=off[k]
                if style=='long' and s>5: 
                    if out<o_ and di<.05: q2[k]=np.array(co)+no*o_
                elif di<.06: q2[k]=np.array(co)+no*(o_ if not(fz[k] and s>4) else max(o_,out))
        q=q2; X[:,s]=q
    if clump and style!='crop':
        G=X[gi][near_]; w=(clump*np.linspace(0,1,S)**.8)[None,:,None]*(1-.8*fz[:,None,None]); X=X*(1-w)+(G+(X[:,:1]-G[:,:1])*.18)*w
    if curl: t=np.linspace(0,1,S)[None]*ln[:,None]/.011*6.283+ph[:,None]; e1=np.cross(N,[0,0,1.]); e1/=np.linalg.norm(e1,axis=1)[:,None]+1e-9; e2=np.cross(N,e1); X+=curl*np.linspace(0,1,S)[None,:,None]**.5*(np.cos(t)[...,None]*e1[:,None]+np.sin(t)[...,None]*e2[:,None])
    return X,np.full(n,r0)*r.uniform(.8,1.25,n)
def ponybones(av):
    b=[x for x in avatar(av)['names'] if 'onytail' in x]; return [np.array(rest(av,x)) for x in sorted(b)]
def tailpath(pts,n=5200,seed=2,r_=.030):
    "hair hanging along a path of points: full near the tie, thinning to a loose tip"
    r=np.random.default_rng(seed); S=15; P_=np.array(pts); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; u=np.linspace(0,1,S); a=r.uniform(0,6.283,n); k=np.sqrt(r.random(n)); ln=r.uniform(.72,1.06,n); w=np.interp(u,[0,.12,.5,1],[.38,.80,1.,.42])*r_; X=np.zeros((n,S,3)); j=r.normal(0,.006,(n,3)); f=r.random(n)<.03; j[f]*=3
    for s in range(S): q=np.stack([np.interp(u[s]*ln*s_[-1],s_,P_[:,i]) for i in range(3)],-1); X[:,s]=q+np.stack([np.cos(a)*k*w[s],np.sin(a)*k*w[s]*.8,0*a],-1)+j*u[s]
    return X,np.full(n,.00022)
def tail(p0,L=.24,n=2600,seed=2,r_=.017,sway=.02,back=.05):
    "a tied tail hanging from p0, pinched at the tie and loose at the end"
    r=np.random.default_rng(seed); S=14; u=np.linspace(0,1,S); a=r.uniform(0,6.283,n); k=np.sqrt(r.random(n)); ln=L*r.uniform(.7,1.08,n); w=np.interp(u,[0,.10,.45,1],[.45,.85,1.,.55])*r_; X=np.zeros((n,S,3)); j=r.normal(0,.004,(n,3))
    for s in range(S): X[:,s]=np.array(p0)+np.stack([np.cos(a)*k*w[s]+sway*math.sin(u[s]*2.6)*.5+j[:,0]*u[s],np.sin(a)*k*w[s]*.75+back*math.sin(min(1,u[s]*2.2)*1.57)*(1-.45*u[s])+j[:,1]*u[s],-ln*u[s]**1.12+back*.25*math.sin(min(1,u[s]*3)*3.14)],-1)
    return X,np.full(n,.00022)
def bun(p0,R=.036,n=5200,seed=3):
    "hair wound into a knot: strands laid round and round a small ball"
    r=np.random.default_rng(seed); S=13; X=np.zeros((n,S,3)); t0=r.uniform(0,6.283,n); el=r.normal(0,.62,n); rr=R*(1+r.normal(0,.05,n)+.05*np.sin(t0*3+seed)); rr[r.random(n)<.02]*=1.12
    for s in range(S): t=t0+s/(S-1)*r.uniform(1.6,2.4,n)*1.; e=el+.22*np.sin(t*2+seed+el*2); x=np.stack([np.cos(t)*np.cos(e),np.sin(e)*.72,np.sin(t)*np.cos(e)*.92],-1); X[:,s]=np.array(p0)+x*rr[:,None]
    return X,np.full(n,.00022)
def hairobj(parts,m,name='hair'):
    X=np.concatenate([p[0].reshape(-1,3) for p in parts]); sz=[p[0].shape[1] for p in parts for _ in range(len(p[0]))]; c=bpy.data.hair_curves.new(name); c.add_curves(sz); c.attributes['position'].data.foreach_set('vector',X.astype(np.float32).ravel()); R_=np.concatenate([(p[1][:,None]*np.linspace(1,.45,p[0].shape[1])[None]).ravel() for p in parts]).astype(np.float32); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',R_); c.materials.append(m); c.update_tag(); return link(bpy.data.objects.new(name,c))
HC={}; HOW={} # HOW: a different haircut for one actor in one shot
# how each figure wears its hair: style and settings
DO=dict(Female_Adult_09=dict(s='bun'),Male_Adult_09=dict(s='pony',L=.20),Female_Adult_01=dict(s='pony',dark=.55,mel=.45),Female_Adult_12=dict(s='pony'),Female_Adult_15=dict(s='long',L=.30,mel=.72,red=.7),Female_Adult_08=dict(s='long',L=.30),Female_Adult_14=dict(s='combed',L=.09),Female_Adult_07=dict(s='pony'),Female_Adult_11=dict(s='curlbun'),Male_Adult_12=dict(s='buzz'),Male_Adult_04=dict(s='curly'),Male_Adult_20=dict(s='combed',L=.032),Male_Adult_16=dict(s='combed',L=.03,dark=.55,mel=.5),Male_Adult_02=dict(s='combed',L=.05),Male_Adult_07=dict(s='combed',L=.025),Business_Male_01=dict(s='combed',L=.05),Business_Male_03=dict(s='combed',L=.035),Business_Male_06=dict(s='combed',L=.03),Business_Female_02=dict(s='combed',L=.08,dark=.5,mel=.55))
def hair(a,ms,av,n=22000,**over):
    "give an actor real hair over the painted cap; the flat hair cards are switched off for this actor"
    k=dict(DO.get(av,dict(s='combed',L=.035))); (k:=dict(k,**HOW[a.name]) if a.name in HOW else k); k.update(over); s=k.pop('s'); mel=k.pop('mel',.93); red=k.pop('red',.45); key=(av,s,str(sorted(k.items())),n); m=hairmat(mel,red); z,x,y,dy,dx=headtop(av)
    if key not in HC:
        if s=='bun': t=(x,y+dy*.5+.012,z-.150); P=[grow(av,'tied',n,.075,t,1,**k),bun((t[0],t[1]+.022,t[2]))]
        elif s=='pony':
            t=(x,y+dy*.5+.006,z-.120); L=k.pop('L',.24); pb=meshpony(av) or []
            if len(pb)>2: t=(pb[0][0],pb[0][1]-.012,pb[0][2]+.012); e_=pb[-1]+(pb[-1]-pb[0])*.55; pts=[pb[0]]+pb[1:]+[np.array([pb[-1][0],pb[-1][1]*.6+e_[1]*.4,min(e_[2],pb[-1][2]-.05)])]; print('NOTE pony',[[round(float(v),3) for v in q] for q in pts],'head',[round(v,3) for v in(x,y,z,dy)])
            else: pts=[np.array(t)+np.array(v) for v in((0,0,0),(0,.035,-.02),(0,.040,-.09),(0,.022,-L))]
            P=[grow(av,'tied',n,.075,t,1,**k),tailpath(pts)]
        elif s=='curlbun': t=(x,y+dy*.4,z-.05); P=[grow(av,'tied',n,.06,t,1,lift=.006,curl=.0012,**k),bun((t[0],t[1]+.02,t[2]+.02),.045)]
        elif s=='buzz': P=[grow(av,'crop',int(n*1.6),.0045,None,1,dark=9.,frizz=0,r0=.00030,line=.42,**k)]
        elif s=='curly': P=[grow(av,'crop',int(n*1.5),.050,None,1,dark=k.pop('dark',.35),frizz=.1,curl=.0042,**k)]
        elif s=='long': P=[grow(av,'long',n,k.pop('L',.30),None,1,lift=.010,**k)]
        else: P=[grow(av,'combed',n,k.pop('L',.035),None,1,**k)]
        o=hairobj(P,m); HC[key]=o.data; bpy.data.objects.remove(o); print('NOTE hair',av,s,[len(p[0]) for p in P])
    o=link(bpy.data.objects.new('hair',HC[key])); wear(a,av,'Bip01 Head',o,Matrix())
    for q in ms:
        for sl in q.material_slots:
            if sl.material and 'opac' in sl.material.name: sl.link='OBJECT'; sl.material=clear()
    return o
def clear():
    m=bpy.data.materials.get('clearhair')
    if not m: m,t,q,o=newmat('clearhair'); t.links.new(nd(t,'BsdfTransparent').outputs[0],o.inputs[0])
    return m

def groom(shot,near=5.5,mid=13.):
    "after a shot is staged: anyone who comes near the lens gets real hair and a smooth outline; further off, lighter hair; far away nothing"
    S=common.S; c=S.camera; n=S.frame_end; L=[]; fr=sorted({1,max(1,n//3),max(1,2*n//3),n}); D={i:9e9 for i in range(len(CAST))}
    for f in fr:
        S.frame_set(f); cp=c.matrix_world.translation
        for i,q in enumerate(CAST):
            if q['a'].name in bpy.data.objects: D[i]=min(D[i],(q['a'].matrix_world@q['a'].pose.bones['Bip01 Head'].head-cp).length)
    S.frame_set(1); k=[0,0]
    for i,q in enumerate(CAST):
        a,ms,av=q['a'],q['ms'],q['av']
        if D[i]>mid or a.get('nohair'): continue
        nr=D[i]<near; k[0 if nr else 1]+=1
        if nr:
            for m in ms: z=m.modifiers.new('round','SUBSURF'); z.levels=0; z.render_levels=2 if D[i]<3 else 1
        if a.get('cover') or av in('Male_Adult_18','Male_Adult_17','Wood_Male_01','Delivery_Male_01'): continue
        o=dict(n=22000 if nr else 9000); 
        if not nr: o['r0']=.0004
        if a.get('hat'): o.update(s='combed',L=.03,top=1.,n=9000)
        try: hair(a,ms,av,**o)
        except Exception as e: print('NOTE no hair for',av,repr(e)[:120])
    print('NOTE groomed',shot,'near',k[0],'mid',k[1])
