# the opening: Antioch at night from over the river, looking to Mount Diablo. ground, streets, river and hills are the real ones (USGS, OpenStreetMap, Terrain Tiles)
from v_kit import *
import v_land as LD
def dz(X,Y): return LD.hgt(X+.009*KX_,Y-.013*110990)
KX_=87715.376
def opening(n,spp,WH):
    common.init(spp,*WH,exposure=.55,bloom=.5,bthr=1.1); skydusk((.004,.006,.014),(.012,.014,.026),(.050,.030,.022),.9,7.,.5); D=np.load(f'{common.R}/geo/night.npz',allow_pickle=True); E=D['E']; wf=D['wf']; H,W=E.shape; x0,y1,S=-5200.,4200.,4.
    HZ=(.030,.019,.013); g=np.random.default_rng(6)
    im=bpy.data.images.new('lightmap',W,H,float_buffer=True); M=np.load(f'{common.R}/geo/light.npy').astype(np.float32)[::-1,:,::-1]; px=np.ones((H,W,4),np.float32); px[...,:3]=M; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(px.ravel()); im.pack() if 0 else None
    # town mesh: 4 m squares near the river, trees and roofs raised from the photo
    r0,r1=int((y1-1500)/S),H-1; ys=np.concatenate([np.arange(r0,r0+420),np.arange(r0+420,r1,2)]); xs=np.arange(0,W,1)
    def sheet(ys,xs):
        X=x0+xs[None]*S+S/2; Y=y1-ys[:,None]*S-S/2; X,Y=np.broadcast_arrays(X,Y); Z=np.maximum(0,dz(X,Y))*(1-wf[np.ix_(ys,xs)])+E[np.ix_(ys,xs)]-3*wf[np.ix_(ys,xs)]; a,b=len(ys),len(xs); i=np.arange(a-1)[:,None]*b+np.arange(b-1)[None]; F=np.stack([i,i+b,i+b+1,i+1],-1).reshape(-1,4); return np.stack([X,Y,Z],-1).reshape(-1,3),F,np.stack([(X-x0)/(W*S),1-(y1-Y)/(H*S)],-1).reshape(-1,2)
    m,t,q,o=newmat('town'); uv=nd(t,'TexCoord').outputs['UV']; al=q.img(f'{common.R}/geo/albedo.jpg',vec=uv).outputs[0]; tx=t.nodes.new('ShaderNodeTexImage'); tx.image=im; tx.extension='CLIP'; t.links.new(uv,tx.inputs[0]); al2=q.mix(.25,al,(.18,.16,.14)); e=nd(t,'Emission',[q.mix(1.,q.mix(1.,al2,tx.outputs[0],'MULTIPLY'),(1,1,1),'MULTIPLY'),.40]); df=nd(t,'BsdfDiffuse',[q.mix(1.,al,(.5,.5,.6),'MULTIPLY')]); ad=nd(t,'AddShader',[df.outputs[0],e.outputs[0]]); t.links.new(ad.outputs[0],o.inputs[0]); hazed(m,HZ,15000.,.92)
    V,F,U=sheet(ys,xs); npmesh('town',V,F,m,U,(0,0,0),False)
    # everything past the photo: real ground and hills up to Mount Diablo
    hx=np.concatenate([np.arange(-26000,x0,60.),np.arange(x0,x0+W*S,40.),np.arange(x0+W*S,17000,80.)]); hy=np.concatenate([np.arange(-21000,-14500,70.),np.arange(-14500,-3560,36.),np.arange(-3560,1200,60.)]); X,Y=np.meshgrid(hx,hy); Z=np.maximum(0,dz(X,Y)); det=np.clip((Z-30)/110,0,1)*(6*fbm(X,Y,260.,5,3,.6)+5*np.clip(fbm(X,Y,70.,4,8,.6)-.05,0,1)); ins=(X>x0+20)&(X<x0+W*S-20)&(Y>-3560); Z=np.where(ins,Z-40,Z+det); i=np.arange(len(hy)-1)[:,None]*len(hx)+np.arange(len(hx)-1)[None]; hm,t2,q2,o2=newmat('hill'); pos=nd(t2,'NewGeometry').outputs['Position']; k_=q2.ss(q2.noise(pos,.0042,7,.62),.48,.60); df2=nd(t2,'BsdfDiffuse',[q2.mix(k_,(.075,.064,.045),(.020,.022,.017))]); t2.links.new(df2.outputs[0],o2.inputs[0]); hazed(hm,HZ,17000.,.90)
    npmesh('hills',np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i,i+1,i+len(hx)+1,i+len(hx)],-1).reshape(-1,4),hm)
    # the river
    w=mat('riv',(.004,.006,.008),.24); q3=M_(w); c3=nd(w.node_tree,'NewGeometry').outputs['Position']; bp=nd(w.node_tree,'Bump',{'Strength':.55,'Distance':1.6,'Height':q3.add(q3.noise(nd(w.node_tree,'Mapping',[c3,None,(0,0,.5),(.020,.055,1.)]).outputs[0],1.,6,.62),q3.mul(q3.noise(c3,.004,3,.5),1.))}); w.node_tree.links.new(bp.outputs[0],P(w).inputs['Normal']); wb=bmesh.new(); wb.faces.new([wb.verts.new(v) for v in((-26000,-200,-.6),(17000,-200,-.6),(17000,9000,-.6),(-26000,9000,-.6))]); obj('riv',wb,[w])
    cam0=np.array([-560.,3300.,520.])
    def lights(name,P_,C_,I_,h,k,nb=6):
        "each lamp is drawn about one pixel wide whatever its distance, with its light spread to match, so nothing sparkles"
        P3=np.c_[P_,np.maximum(0,dz(P_[:,0],P_[:,1]))+h]; d=np.linalg.norm(P3-cam0,axis=1); r=np.clip(d*.00050,.55,4.)*np.clip(np.random.default_rng(len(P_)).lognormal(-.06,.26,len(P_)),.62,1.9); b=np.clip(np.round(np.log2(np.maximum(1e-3,I_*k*(.9/r)**2))*1.5)/1.5,-6,9); hue=np.round(C_*4)/4; key=[(float(x),*map(float,y)) for x,y in zip(b,hue)]; G={}
        for j,kk in enumerate(key): G.setdefault(kk,[]).append(j)
        for kk,js in G.items(): mm=emitmat('lp',tuple(min(1.,max(.02,v)) for v in kk[1:]),2**kk[0]); s=scatter(name,[(*P3[j],(r[j],)*3) for j in js],mm,sub=1); s.visible_shadow=False
        print('NOTE',name,len(P_),'in',len(G),'groups')
    ok=lambda P_:(P_[:,1]>-3560)
    a=ok(D['L'])&(g.random(len(D['L']))>.07); nl=int(a.sum()); lights('lamp',D['L'][a]+g.normal(0,2.2,(nl,2)),np.clip(D['C'][a]*g.normal(1,.10,(nl,3)),.02,1),D['I'][a]*g.lognormal(-1.05,1.20,nl),8.6,15.); a=ok(D['WL']); lights('win',D['WL'][a],D['WC'][a],D['WI'][a]*g.lognormal(-.9,1.25,int(a.sum())),3.,7.)
    # beyond the map: scattered farm and suburb lights, thinning out
    far=np.c_[g.uniform(-12000,14000,700),g.uniform(-9000,1000,700)]; far=far[((far[:,0]<x0)|(far[:,0]>x0+W*S)|(far[:,1]<-3560))&(dz(far[:,0],far[:,1])<110)]; lights('far',far,np.where(g.random((len(far),1))<.6,[[1.,.56,.22]],[[.88,.92,1.]]),g.lognormal(-.2,.6,len(far)),6.,13.)
    # cars: white coming, red going, along the real roads
    hd=emitmat('hd',(1.,.93,.80),30.); td=emitmat('td',(1.,.045,.02),16.); mesh={}
    for nm,mm in(('h',hd),('t',td)): b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=1,radius=1.); ob=obj('car_'+nm,b,[mm]); mesh[nm]=ob.data; ob.hide_render=True
    N=0
    for k,p in D['cars']:
        p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; T=s[-1]; v={'motorway':28.,'trunk':25.}.get(k,16.); gap={'motorway':62.,'trunk':70.}.get(k,135.)
        if T<60: continue
        for sd in(1,-1):
            for q_ in np.arange(g.uniform(0,gap),T,gap):
                if g.random()<.45: continue
                q0=q_+g.normal(0,gap*.35); sp=v*g.uniform(.86,1.14); fs=(1,n//3,2*n//3,n); D_=[np.clip(q0+sd*sp*(f-1)/FPS,0,T) for f in fs]
                if D_[0]==D_[-1] or min(D_)<=0 or max(D_)>=T: continue
                at=lambda u:np.array([np.interp(u,s,p[:,0]),np.interp(u,s,p[:,1])]); A_=[at(u) for u in D_]; e=(A_[-1]-A_[0])/max(1e-6,np.linalg.norm(A_[-1]-A_[0])); nr=np.array([e[1],-e[0]])*(4.5 if k not in('motorway','trunk') else 7.)
                if A_[0][1]<-3500 or A_[0][1]>1300: continue
                front=(cam0[:2]-A_[0])@e>0; o_=link(bpy.data.objects.new('car',mesh['h' if front else 't'])); d=np.linalg.norm(A_[0]-cam0[:2]); r_=max(.6,d*.00042); o_.scale=(r_,)*3; o_.visible_shadow=False; N+=1
                for f,u in zip(fs,A_): o_.location=(u[0]+nr[0],u[1]+nr[1],max(0,float(dz(np.array([u[0]]),np.array([u[1]]))[0]))+1.6); o_.keyframe_insert('location',frame=f)
                lin(o_)
    print('NOTE cars',N); c=cam(32,8.,False); c.data.clip_end=60000; camrun(c,n,lambda t,u:(cam0[0]-46*t,cam0[1]-66*t,cam0[2]-11*t),lambda t,u:(-1560-18*t,-900,40),None,(.7,.0014),.45)
    return n
M_=lambda m:M(m.node_tree)
