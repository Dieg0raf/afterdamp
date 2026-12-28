# version 2, Nortonville, July 1876: eleven lamps, the blast, the gas. Nobody on screen.
from v_kit import *
from v_edl import NEED
import ad_mine as AM
YS=[2.55,3.75,5.05,6.45,7.95,9.55,11.3,13.2,15.3,17.6,20.2] # eleven lanterns, one hook each, left and right by turns
SIDE=(1,-1,1,1,-1,1,-1,-1,1,-1,1); HZ=(0,.05,-.06,.03,-.02,.07,.02,-.05,.04,0,.03) # hung wherever a man was working, not in pairs
def place(i): s=SIDE[i]; return (s*(.86-.012*i),YS[i],1.47+HZ[i])
def rails(y0,y1,cx,g=.45):
    "light iron rail spiked to rough ties that reach well past it, sunk in the dirt"
    r=random.Random(1); b=bmesh.new(); s=bmesh.new(); iron=AM.MM['iron']
    for y in np.arange(y0,y1,.66):
        m0=len(s.verts); w_=r.uniform(.75,.86); d_=r.uniform(.085,.115); v=[]
        for i in range(15):
            u=i/14*2-1; k=1+.10*noise.noise(Vector((u*2.3,y*3.,0))); tz=.088+.006*noise.noise(Vector((u*3.,y,4.)))-.010*abs(u)**6
            v.append([s.verts.new((u*w_,q_*d_*k+.010*noise.noise(Vector((u*4,y*2,q_))),z_)) for q_,z_ in((-1,-.06),(-1.,tz-.016),(-.82,tz),(0,tz+.003),(.82,tz),(1.,tz-.016),(1,-.06))])
        [s.faces.new((A[j],A[j+1],B[j+1],B[j])) for A,B in zip(v,v[1:]) for j in range(6)]; s.faces.new(v[0]); s.faces.new(v[-1][::-1]); Rm=Matrix.Rotation(r.gauss(0,.035),3,'Z'); s.verts.ensure_lookup_table(); o_=Vector((cx(y)+r.gauss(0,.03),y+r.gauss(0,.04),r.gauss(0,.004))); [setattr(q,'co',Rm@q.co+o_) for q in s.verts[m0:]]
        for q in(-g,g):
            for e in(-1,1): box(b,(cx(y)+q+e*.045,y+r.gauss(0,.02),.098),(.018,.018,.018)) # spikes
    for y in np.arange(y0,y1,.5):
        for q in(-g,g): j=.004*math.sin(y*1.7+q); box(b,(cx(y)+q+j,y+.25,.122),(.030,.503,.016),0,.004); box(b,(cx(y)+q+j,y+.25,.105),(.011,.503,.026)); box(b,(cx(y)+q+j,y+.25,.092),(.062,.503,.007))
    obj('rail',b,[iron]); o=obj('tie',s,[tex('rough_wood',1.6,1,(.20,.165,.135),1.6)]); [setattr(p_,'use_smooth',True) for p_ in o.data.polygons]
AM.rails=rails
def rack(n,e=2.6,skip=(),start=0):
    "eleven scanned lanterns on hooks along the drift"
    L=[]
    for i in range(len(YS)):
        if i in skip: L.append(None); continue
        x,y,z=place(i); L.append(Lamp((x,y,z),e*(1+.05*i),.7+i*1.3,n=n,seed=i+start,hang=False)); s=1 if x>0 else -1; ir=AM.MM['iron']
        stick((x,y,z+.283),(x,y,z+.40),.003,ir,6); stick((x,y,z+.40),(x+s*.46,y,z+.43),.006,ir,6) # wire up to a spike driven in the prop
    return L
def rock():
    "local sandstone, tan under the coal dirt, with the black seam running through it"
    m=tex('rock_face',.42,1.05,(.78,.62,.46),1.5); t=m.node_tree; q=M(t); p=P(m); g=nd(t,'NewGeometry').outputs['Position']; s=nd(t,'SeparateXYZ',[g]); z=s.outputs[2]; w=q.add(z,q.mul(q.sub(q.noise(g,.55,5,.6),.5),.42)); band=q.mul(q.ss(w,.86,.93),q.ss(w,1.36,1.28)); lay=q.noise(nd(t,'Mapping',[g,None,None,(.5,.5,9.)]).outputs[0],1.2,5,.65); bc=p.inputs['Base Color'].links[0].from_socket; soot_=q.ss(q.add(q.noise(g,1.1,7,.7),q.mul(q.sub(lay,.5),.6)),.38,.62)
    tan=q.mix(q.mul(soot_,.80),bc,(.026,.022,.019)); tan=q.mix(q.mul(q.ss(z,.45,.0),.75),tan,(.020,.017,.015)); coal=q.mix(q.noise(g,14.,4,.6),(.0030,.0028,.0027),(.012,.0112,.0105)); t.links.new(q.mix(band,tan,coal),p.inputs['Base Color']); rl=p.inputs['Roughness'].links[0].from_socket; v=nd(t,'TexVoronoi',{'Vector':nd(t,'Mapping',[g,None,(.2,.1,.4),(17.,17.,24.)]).outputs[0],'Scale':1.}); cr=nd(t,'SeparateColor',[v.outputs['Color']]).outputs[0]; t.links.new(q.add(q.mul(rl,q.sub(1.,band)),q.mul(band,q.add(.52,q.mul(cr,.34)))),p.inputs['Roughness'])
    b0=p.inputs['Normal'].links[0].from_socket; b1=nd(t,'Bump',{'Strength':1.,'Distance':.022,'Height':q.add(q.mul(band,q.mul(cr,1.)),q.mul(q.sub(1.,band),lay))}); t.links.new(b0,b1.inputs['Normal']); b2=nd(t,'Bump',{'Strength':.35,'Distance':.003,'Height':q.noise(g,95.,5,.7)}); t.links.new(b1.outputs[0],b2.inputs['Normal']); t.links.new(b2.outputs[0],p.inputs['Normal']); t.links.new(q.sub(.5,q.mul(band,.32)),p.inputs['Specular IOR Level']); return m
def tunnel(y0=-4,y1=34,w=1.45,h=2.25,seed=3,nu=300,bend=0.):
    "hewn drift in one skin. sandstone breaks in smooth curved spalls that meet at crests, so the surface never tears into loose sheets"
    AM.MM['rock']=rock(); L=y1-y0; yy=np.concatenate([np.arange(y0,min(9.,y1),.022),np.arange(min(9.,y1),y1,.05)]); nv=len(yy); e=.46; a=np.linspace(-.02,1.02,6000); th=math.pi*(1.5-2*a); cs,sn=np.cos(th),np.sin(th); x=w*np.sign(cs)*np.abs(cs)**e; z=h/2+h/2*np.sign(sn)*np.abs(sn)**e; l=np.concatenate([[0],np.cumsum(np.hypot(np.diff(x),np.diff(z)))]); S=np.linspace(0,l[-1],nu); x=np.interp(S,l,x); z=np.interp(S,l,z); S_g,Y=np.meshgrid(S,yy)
    tx,tz=np.gradient(x),np.gradient(z); k=np.maximum(np.hypot(tx,tz),1e-6); nx_,nz=-tz/k,tx/k; o=np.sign((x*nx_+(z-h/2)*nz).mean()); nx_,nz=nx_*o,nz*o; g=np.ones(21)/21; nx_=np.convolve(np.pad(nx_,10,'edge'),g,'valid'); nz=np.convolve(np.pad(nz,10,'edge'),g,'valid')
    wx=.16*fbm(S_g,Y,.9,3,seed+40,.5); wy=.20*fbm(S_g,Y,1.1,3,seed+41,.5)
    def spall(cs_,dep,sd,ay=.62,flat=.55): # lower envelope of shallow bowls: every break is concave, every edge is a continuous crest
        rg=np.random.default_rng(sd); G=(int(S[-1]/cs_)+7,int(L/cs_)+7); jx,jy,h_,ta,tb=[rg.random(G) for _ in range(5)]; u=(S_g+wx)/cs_+2; v=(Y-y0+wy)/cs_*ay+2; iu,iv=np.floor(u).astype(int),np.floor(v).astype(int); out=np.full(u.shape,9.)
        for a_ in(-2,-1,0,1,2):
            for b_ in(-2,-1,0,1,2): p_=np.clip(iu+a_,0,G[0]-1); q_=np.clip(iv+b_,0,G[1]-1); du=u-(p_+jx[p_,q_]); dv=v-(q_+jy[p_,q_]); out=np.minimum(out,h_[p_,q_]*.75+(du*du+dv*dv)*.62+flat*((ta[p_,q_]-.5)*du+(tb[p_,q_]-.5)*dv))
        return -out*cs_*dep
    wall=np.clip((z-.05)*3.2,0,1)[None]; bed=np.sin((z[None]+.10*fbm(S_g,Y,1.5,3,seed+9,.5))*14.)*.010; d=.10*fbm(S_g,Y,2.4,3,seed,.45)+.62*spall(.62,.55,seed)+.42*spall(.26,.55,seed+1)+.30*spall(.10,.5,seed+2)+bed+.0045*fbm(S_g,Y,.09,4,seed+5,.6); d=-(d-np.median(d)); d=np.clip(d,-.15,.45)*(.10+.90*wall)+.03
    X=x[None]+d*nx_[None]; Z=z[None]+d*nz[None]; Z=np.where(Z<.03,Z*.35,Z); X=X+bend*(Y/20.)**2; i=np.arange(nv-1)[:,None]*nu+np.arange(nu-1)[None]; F=np.stack([i,i+nu,i+nu+1,i+1],-1).reshape(-1,4); npmesh('tunnel',np.stack([X,Y,Z],-1).reshape(-1,3),F,AM.MM['rock'],None,(0,0,0),True); return lambda y:bend*(y/20.)**2
AM.tunnel=tunnel
def prop(a,b,r,m,seed,fine=True):
    "round mine timber cut with an axe: tapered, bent, split along the grain, built upright so the grain always runs its length"
    a,b=Vector(a),Vector(b); d=b-a; L=d.length; n,k=(46,40) if fine else (9,14); rg=np.random.default_rng(seed); z=np.linspace(0,1,n); an=np.linspace(0,2*math.pi,k,endpoint=False); A,Z=np.meshgrid(an,z); X_=np.cos(A)*1.4+seed*3.1; Y_=np.sin(A)*1.4; lo=fbm(X_,Y_+Z*L*.9,1.1,3,seed,.5); gr=fbm(X_*3,Y_*3+Z*L*.35,.55,3,seed+7,.6); R=r*(1.06-.12*Z)*(1+.10*lo+.05*gr)+.0022*fbm(X_*11,Y_*11+Z*L*.5,.5,3,seed+17,.6)
    for _ in range(5): c=rg.uniform(0,6.28); w=.05+.05*rg.random(); z0=rg.uniform(-.2,.7); l_=rg.uniform(.35,1.); dd=(A-c-.10*np.sin(Z*L*2+c)+math.pi)%(2*math.pi)-math.pi; R=R*(1-.17*np.exp(-(dd/w)**2)*np.clip((Z-z0)*9,0,1)*np.clip((z0+l_-Z)*9,0,1))
    bx=.035*np.sin(z*3+seed)*L/2; by=.028*np.sin(z*4.3+seed*2)*L/2; V=np.stack([bx[:,None]+R*np.cos(A),by[:,None]+R*np.sin(A),Z*L],-1).reshape(-1,3); i=np.arange(n-1)[:,None]*k+np.arange(k)[None]; j=np.arange(n-1)[:,None]*k+(np.arange(k)[None]+1)%k; F=np.stack([i,j,j+k,i+k],-1).reshape(-1,4); o=npmesh('prop',V,F,m,None,(0,0,0),True); q=len(o.data.polygons)
    e=[]; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); [bm.faces.new([bm.verts[v] for v in (range(k-1,-1,-1) if t_==0 else range((n-1)*k,n*k))]) for t_ in(0,1)]; bm.to_mesh(o.data); bm.free(); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def timbers(y0,y1,cx,w=1.36,h=2.10,step=1.35,seed=2):
    "a set every four and a half feet: two props, a cap, poles packed across the roof, slabs behind the props"
    r=random.Random(seed); y=y0; i=0; wd=tex('rough_wood',1.7,1,(.40,.31,.24),1.9); lg=tex('jolcham_oak_bark_01',1.6,1,(.34,.28,.23),1.4); g=r.gauss
    while y<y1:
        c=cx(y); f=y<10; R_=r.uniform(.125,.155)
        for s in(-1,1): prop((c+s*(w+g(0,.02)),y+g(0,.04),-.05),(c+s*(w-.13+g(0,.03)),y+g(0,.03),h-.10),r.uniform(.12,.15),wd,i*7+(1 if s<0 else 2),f); cube('wedge',(c+s*(w-.13),y,h-.055),(.20,.16,.05),wd,(0,g(0,.06),g(0,.2)),.006)
        prop((c-w-.16,y+g(0,.03),h+.08+g(0,.02)),(c+w+.16,y+g(0,.03),h+.08+g(0,.02)),R_,wd,i*7+3,f)
        q=-w+.02
        while q<w: rr=r.uniform(.045,.085); q+=rr; (prop((c+q+g(0,.02),y-.12,h+.08+R_+rr*.8+g(0,.01)),(c+q+g(0,.03),y+step+.12,h+.08+R_+rr*.8+g(0,.015)),rr,lg if r.random()<.6 else wd,i*31+int(q*40)+90,f) if r.random()<.86 else None); q+=rr+.012
        for s in(-1,1):
            z=.42+r.random()*.3
            while z<h-.1:
                rr=r.uniform(.05,.09)
                if r.random()<.42: prop((c+s*(w+.13),y-.15,z+g(0,.03)),(c+s*(w+.13),y+step+.15,z+g(0,.04)),rr,lg if r.random()<.5 else wd,i*31+int(z*50)+500,f)
                z+=rr*2+.05
        y+=step+g(0,.06); i+=1
def ground(cx,y1):
    "the floor men and carts have packed down: coal dirt over the ties, banked against the walls"
    yy=np.concatenate([np.arange(-3.6,7.,.011),np.arange(7.,y1,.04)]); xx=np.linspace(-1.75,1.75,300); X,Y=np.meshgrid(xx,yy); ax=np.abs(X); bank=np.clip((ax-.62)/.95,0,1); Z=.066+.21*bank**1.6+.030*fbm(X,Y,.75,4,3,.5)*(.35+bank)+.012*fbm(X+.3*fbm(X,Y,.3,2,21,.5),Y+.3*fbm(X,Y,.3,2,22,.5),.13,3,5,.5)-.016*np.exp(-((ax-.45)/.075)**2)-.010*np.exp(-(X/.16)**2)
    m=tex('dry_ground_rocks',.9,1,(.27,.225,.19),1.5); t=m.node_tree; q=M(t); p=P(m); g=nd(t,'NewGeometry').outputs['Position']; rl=p.inputs['Roughness'].links[0].from_socket; wt=q.ss(q.noise(g,1.3,6,.62),.55,.68); t.links.new(q.mix(wt,rl,(.20,.20,.20)) if 0 else q.add(q.mul(rl,q.sub(1.,q.mul(wt,.62))),0.),p.inputs['Roughness']); bc=p.inputs['Base Color'].links[0].from_socket; t.links.new(q.mix(q.mul(wt,.55),bc,(.018,.015,.013)),p.inputs['Base Color'])
    n=len(xx); i=np.arange(len(yy)-1)[:,None]*n+np.arange(n-1)[None]; npmesh('ground',np.stack([X+np.array([cx(v) for v in yy])[:,None],Y,Z],-1).reshape(-1,3),np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4),m,None,(0,0,0),True); GZ.clear(); GZ.update(x=xx,y=yy,z=Z); return m,lambda x:.066+.21*min(1,max(0,(abs(x)-.62)/.95))**1.6
GZ={}
def at(x,y): return float(GZ['z'][int(np.abs(GZ['y']-y).argmin()),int(np.abs(GZ['x']-x).argmin())])
def set_mine(y1=34,puddle=False):
    AM.mmats(); cx=tunnel(y1=y1); timbers(-3.4,y1-1,cx); AM.rails(-4,y1,cx); world((.0,.0,.0),0); gm,gz=ground(cx,y1); r=random.Random(8); small=[];big=[]
    for _ in range(9000): x=r.gauss(0,.75); y=-1.5+r.random()**1.7*14; q=.004+r.random()**4*.020; small.append((cx(y)+max(-1.5,min(1.5,x)),y,gz(x)+q*.25,(q,q*r.uniform(.6,1),q*r.uniform(.5,.9))))
    for _ in range(620): s=r.choice((-1,1)); y=r.uniform(-3,y1-2); q=.02+r.random()**3.2*.10; x=s*(1.34-abs(r.gauss(0,.20))); big.append((cx(y)+x,y,gz(x)+q*.35,(q,q*r.uniform(.6,1),q*r.uniform(.5,.9))))
    small=[v for v in small if abs(abs(v[0])-.45)>.05]; chunks('ballast',small,AM.MM['rock'],4,10,True,.55); chunks('rubble',big,AM.MM['rock'],8); return cx
AM.set_mine=set_mine
def build(shot,spp,WH):
    n=NEED[shot]; common.init(spp,*WH,exposure=.62,bloom=.5,bthr=1.1); vol_settings(1.,64)
    if shot=='m5': # before the shift ends
        cx=AM.set_mine(28); volume((0,12,1.2),(3.2,34,2.8),.022,(1,.90,.78),.55); [l.run() for l in rack(n,1.25)]; dust(500,(1.6,3.,1.6),(0,2.4,1.3),2,n)
        c=cam(32,2.8); camrun(c,n,lambda t,u:(-.10+.012*t,-.35+.16*t,1.42),lambda t,u:(.02,10,1.30),lambda t,u:lerp(3.3,4.4,u),(.004,.002),.5)
    if shot=='m6': # one lamp. the air pulls back, dust starts to fall
        cx=AM.set_mine(20); volume((0,8,1.2),(3.2,26,2.8),.030,(1,.90,.78),.55); L=rack(n,1.35); g=lambda t:ease((t-1.15)/.22)
        for i,l in enumerate(L):
            q=lambda t,i=i:1-(.62*g(t-.02*i))*(.75+.5*noise.noise(Vector((t*9,i,3)))); l.run(q,lambda t,i=i:(g(t)*(.50+.25*noise.noise(Vector((t*8,i,0)))),.35*g(t)*noise.noise(Vector((t*7,i,9)))),(lambda t,i=i:(.10*g(t)*math.sin((t-1.15)*7+i)*math.exp(-(t-1.15)*.5) if t>1.15 else 0,.05*g(t)*math.sin((t-1.15)*6+i)*(1 if t>1.15 else 0))))
        # grit shaken from the roof: falls with gravity, each speck its own start
        r=random.Random(5); m=AM.MM['rock']
        for k in range(16):
            t0=1.1+r.random()*1.3; P_=[(r.uniform(-1.0,1.2),r.uniform(1.4,4.8),r.uniform(-.25,.25),(r.uniform(.0012,.0048),)*3) for _ in range(46)]; o=scatter('grit',P_,m,sub=1)
            for f in range(1,n+1): t=(f-1)/FPS-t0; o.location=(0,0,2.25-4.2*max(0,t)**2 if t>0 else 3.2); o.keyframe_insert('location',frame=f)
            lin(o)
        dust(900,(1.6,2.6,1.7),(.2,2.9,1.4),3,n,(.0005,.0016),drift=(.0,-.25,-.10)); x,y,z=place(0)
        c=cam(65,2.); camrun(c,n,lambda t,u:(.10+.012*t,1.02,1.50),lambda t,u:(x-.16,y,z+.125),lambda t,u:math.hypot(x-.10,y-1.02),(.0016+.0,.0018),.6,None)
        for f in range(1,n+1): # the ground jolts a moment after the air moves
            t=(f-1)/FPS; k=math.exp(-max(0,t-1.35)*2.2)*(1 if t>1.35 else 0); common.S.frame_set(f); c.location=c.location+Vector((.010*k*math.sin(t*61),0,.013*k*math.sin(t*53+1))); c.keyframe_insert('location',frame=f)
    if shot=='m7': # the flame comes down the drift
        cx=AM.set_mine(); C=(.10,-.4,1.38); volume((0,14,1.2),(3.2,40,2.8),.034,(1,.88,.75),.55)
        front=lambda t:max(-.75,19.5-1.0*t-.62*t*t-.10*t**3); hitf=lambda y:next((f for f in range(1,n+1) if front((f-1)/FPS)<=y),n) if y<19.4 else -14; L=rack(n,1.2)
        for i,l in enumerate(L):
            h=hitf(YS[i])/FPS; l.run(lambda t,h=h:1.+1.6*ease((t-h+.7)/.6) if t<h else .0,lambda t,h=h:(-1.15*ease((t-h+.9)/.5),0),lambda t,h=h,i=i:(-1.05*ease((t-h+.35)/.35)+.10*math.sin(t*9+i)*ease((t-h+.9)/.5),.12*math.sin(t*7+i*2)*ease((t-h+.9)/.5)))
        def burn(born,seed):
            def g(f):
                k=max(0,f-born)*1.15+6
                if k<=46: return int(k)
                z=(k-46+seed*7)%44; return int(46-z) if z<22 else int(24+z-22)
            return g
        ys=[20.4,19.6,18.8]+[18.8-.90*i for i in range(1,21)]+[-.12,-.75]; r=random.Random(8)
        for i,y in enumerate(ys):
            near=y<4; born=hitf(y)-7; o=flame('boom',(cx(y)+r.uniform(-.28,.28)*(.5 if near else 1),y,-.55-.25*r.random()),4.9+.8*r.random(),20,n,C,st=1.9 if y>3 else 1.9 if y>1 else 2.5,hot=.55,smoke=0,solid=.93,sx=1.1,flip=bool(i%2),idx=burn(born,i)); top=flame('boom',(cx(y)+r.uniform(-.3,.3)*(.5 if near else 1),y+.12,2.85+.25*r.random()),4.9+.7*r.random(),20,n,C,st=1.05 if y>1 else 1.5,hot=.68,smoke=.25,solid=.93,sx=1.15,flip=not bool(i%2),lean=math.pi,idx=burn(born,i+3))
            if born>1:
                for f,v in((1,True),(born,False)): [(setattr(w_,'hide_render',v),w_.keyframe_insert('hide_render',frame=f)) for w_ in(o,top)]
            gone=hitf(y-2.4) if y-2.4>-.75 else n+9 # once it burns well ahead of this one, take it out: each clear sheet costs the ray a step
            if gone<n: [(setattr(w_,'hide_render',True),w_.keyframe_insert('hide_render',frame=max(gone,2))) for w_ in(o,top)]
        for i,(dy,z_,h_,op) in enumerate(((-1.0,2.55,1.0,.85),(-2.3,2.45,.62,.6),(-3.7,2.40,.45,.4))): # it rolls under the roof, upside down
            o=flame('boom',(0,18.,z_),h_,30+i*17,n,C,st=0.,smoke=op,sx=2.6,flip=bool(i%2),lean=math.pi,slow=.8)
            for f in range(1,n+1): y=front((f-1)/FPS)+dy; o.location=(cx(y)+.12*math.sin(f*.13+i),max(y,-.9),z_); o.keyframe_insert('location',frame=f)
            lin(o)
        # behind the front everything is burning: one glowing wall, uneven, so no black shows through the gaps
        fw,t,q,o_=newmat('fwall'); g_=nd(t,'NewGeometry').outputs['Position']; n_=q.noise(nd(t,'Mapping',[g_,None,None,(1.,.35,1.)]).outputs[0],1.5,7,.66,1.); s_=nd(t,'SeparateXYZ',[g_]).outputs; x_=q.mul(s_[0],.62); z_=q.mul(q.sub(s_[2],.80),.66); co=q.ss(q.sub(1.,q.add(q.mul(x_,x_),q.mul(z_,z_))),.12,.95); hot_=q.mul(co,q.add(.35,q.mul(q.ss(n_,.36,.72),.9))) # hottest low in the middle, dying into smoke at the edges
        t.links.new(nd(t,'Emission',[q.mix(q.ss(hot_,.10,.85),(.50,.06,.004),(1.,.50,.12)),q.add(.035,q.mul(hot_,2.4))]).outputs[0],o_.inputs[0]); wl=cube('fw',(0,0,0),(3.6,.02,3.2),fw); wl.visible_diffuse=False; wl.visible_shadow=False
        for f in range(1,n+1): wl.location=(0,max(front((f-1)/FPS)+2.2,-1.6),1.2); wl.keyframe_insert('location',frame=f)
        lin(wl)
        L1=light("POINT",(0,19,1.25),260,(1.,.42,.12),.7); L2=light("AREA",(0,22.,1.2),360,(1.,.46,.15),2.); L2.data.size=2.2; L2.rotation_euler=(math.radians(-90),0,0)
        for f in range(1,n+1,2):
            y=front((f-1)/FPS)
            for L_,d,e0 in((L1,.7,430),(L2,3.,460)): L_.location=(cx(y+d),y+d,1.25); L_.data.energy=e0*(.25+.75*min(1,max(0,(19.5-y)/9))); L_.keyframe_insert('location',frame=f); L_.data.keyframe_insert('energy',frame=f)
        embers(240,(2.4,14,2.),(0,15,.2),(.0015,.0045),40,2,n,(0,-3.2,.2))
        c=cam(30,2.6); camrun(c,n,lambda t,u:(C[0],C[1]-.10*t,C[2]),lambda t,u:(.02,12,1.16),lambda t,u:6.6-5.4*ease(min(1,max(0,(t-1.9)/2.0))),(.012,.006),2.0)
        for f,v in((1,.62),(90,.55),(96,-.7),(101,-5.),(108,-10.)): common.S.view_settings.exposure=v; common.S.view_settings.keyframe_insert('exposure',frame=f) # the glass blackens
        for f in range(1,n+1): t=(f-1)/FPS; k=ease((t-1.2)/2.4)*.020; common.S.frame_set(f); c.location=c.location+Vector((k*noise.noise(Vector((t*13,1,0))),0,k*noise.noise(Vector((t*13,5,0))))); c.keyframe_insert('location',frame=f)
    if shot in('m8','m9'): # after. dust, and the lamps that are left
        common.S.view_settings.exposure=.7; cx=AM.set_mine(24); r=random.Random(3)
        pts=[(cx(y)+r.uniform(-1.2,1.2),y,q*.30,(q,q*r.uniform(.6,1),q*r.uniform(.5,.9))) for y,q in[(r.uniform(.6,13),.02+r.random()**4*.28) for _ in range(800)]]; pts=[p for p in pts if p[1]>3.2 or p[3][0]<.05 or abs(p[0])>.7]; chunks('fall',pts,AM.MM['rock'],5); wd=tex('rough_wood',.9,1,(.30,.25,.20),1.6); 
        if shot=='m8': prop((-1.30,5.9,.30),(.98,5.2,.17),.12,wd,3); prop((-.62,7.4,.20),(1.28,8.3,.62),.11,wd,8); prop((-1.32,4.1,.52),(-.55,5.0,.18),.10,wd,11)
    if shot=='m8': # four lamps still burn. each one fades and goes
        volume((0,10,1.2),(3.2,32,2.8),.052,(1,.86,.70),.55); AF=[(0,2.0,99),(3,1.0,2.7),(5,1.0,3.9),(2,1.6,4.9)] # lamp number, strength, second it dies
        T0={0:(2.2,99),2:(1.8,4.75),3:(1.5,3.55),5:(1.5,2.2)}
        for i in range(8):
            x,y,z=place(i)
            if i in T0: e,d=T0[i]; l=Lamp((x,y,z),e*1.25,.7+i*1.3,n=n,seed=i+20); l.run(lambda t,d=d:max(0.,(1-.80*ease((t-d+2.3)/2.1))*(1-ease((t-d)/.4))*(1+.25*noise.noise(Vector((t*6,d,0))))),None,lambda t,i=i:(.05*math.sin(t*2.1+i)*math.exp(-t*.35),.03*math.sin(t*1.7+i)*math.exp(-t*.35)))
            else: l=Lamp((x,y,z),0.,.7+i*1.3,.18*(1 if i%2 else -1),n=1); l.run(lambda t:0.)
            s=1 if x>0 else -1; stick((x,y,z+.283),(x,y,z+.40),.003,AM.MM['iron'],6); stick((x,y,z+.40),(x+s*.46,y,z+.43),.006,AM.MM['iron'],6)
        m=AM.MM['rock'] # dirt still letting go of the roof, a pinch at a time
        for k in range(14):
            t0=-.4+r.random()*5.6; y_=r.uniform(1.9,6.5); x_=r.uniform(-.8,.8); o=scatter('grit',[(x_+r.gauss(0,.05),y_+r.gauss(0,.05),r.uniform(-.35,.05),(r.uniform(.0010,.0042),)*3) for _ in range(34)],m,sub=1)
            for f in range(1,n+1): t=(f-1)/FPS-t0; o.location=(0,0,2.12-4.6*max(0,t)**2 if t>0 else 3.4); o.keyframe_insert('location',frame=f)
            lin(o)
        dust(2600,(2.,4.5,2.),(0,2.6,1.2),4,n,(.0005,.0022),drift=(.03,-.05,-.06))
        c=cam(35,2.8); camrun(c,n,lambda t,u:(-.10+.010*t,-.35+.05*t,1.42),lambda t,u:(.02,10,1.30),lambda t,u:3.6,(.003,.0018),.5)
    if shot=='m9': # the last lamp, on the floor, in bad air. room on the right for the word
        volume((0,7,1.),(3.2,24,2.8),.040,(1,.86,.70),.5); p=(.22,1.62,max(at(.22+a_*.05,1.62+b_*.05) for a_ in(-1,0,1) for b_ in(-1,0,1))-.004); print('NOTE lamp stands at',round(p[2],3)); l=Lamp(p,.95,.5,-0.05,n=n,seed=41)
        l.run(lambda t:max(0.,(1-.86*ease((t-.6)/5.4))*(1-ease((t-6.55)/.55))*(1+.22*noise.noise(Vector((t*5.2,1,0)))))); dust(1600,(1.6,2.2,1.1),(.2,1.5,.5),6,n,(.0004,.0014),drift=(.02,-.01,-.035))
        chunks('near',[v for v in[(x_,y_,at(x_,y_)+q*.18,(q,q*r.uniform(.6,1.),q*r.uniform(.45,.8))) for x_,y_,q in[(r.uniform(-1.,1.),r.uniform(.95,2.7),.0012+r.random()**5*.034) for _ in range(5200)]] if math.hypot(v[0]-.22,v[1]-1.62)>.085 and not(v[1]<1.6 and v[0]>.0 and v[3][0]>.010)],tex('dark_rock',2.6,1,(.62,.55,.47),1.2),9,14,True,.75)
        c=cam(50,2.4); camrun(c,n,lambda t,u:(-.04-.006*t,.42+.018*t,.33),lambda t,u:(-.12,1.75,.195),lambda t,u:math.hypot(.28,1.20-.018*t),(.0016,.0012),.5)
    return n
