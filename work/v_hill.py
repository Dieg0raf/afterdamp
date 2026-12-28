# the opening: a dark hilltop above Antioch, by the old mine road. a barbed wire fence and dry wild oats in focus.
# the city behind them is drawn by v_city.py from the real street lamps, through the same camera (cache/a1_cam.json)
from v_kit import *
import json
def wood():
    m=tex('weathered_planks',2.2,1,(.52,.47,.41),1.6); P(m).inputs['Specular IOR Level'].default_value=.2; return m
def opening(n,spp,WH):
    common.init(spp,*WH,exposure=.35,bloom=.3,bthr=1.3); S_=common.S; S_.render.film_transparent=True; S_.render.use_compositing=False; S_.render.image_settings.color_mode='RGBA'; world((.030,.040,.070),.30); r=random.Random(11); rn=np.random.default_rng(4)
    # the post: split from an old log, checked and grey, leaning
    na,nz=72,260; A_,Z_=np.meshgrid(np.linspace(0,2*np.pi,na+1)[:-1],np.linspace(-.1,1.275,nz)); ch=np.zeros_like(A_)
    for _ in range(13): ph,w_,dp,z0=rn.uniform(0,6.28),rn.uniform(.025,.07),rn.uniform(.002,.0105),rn.uniform(-.2,.9); d_=np.abs((A_-ph-.12*np.sin(Z_*3.1+ph)+np.pi)%(2*np.pi)-np.pi); ch-=dp*np.exp(-(d_/w_)**2)*np.clip((Z_-z0)*5,0,1)
    R_=.054*(1+.10*np.sin(A_*2+.7)+.05*np.sin(A_*3-1.)+.03*np.sin(Z_*4.))+ch+.0022*fbm(A_*.8,Z_*1.,.12,4,3,.55)+.0010*fbm(np.cos(A_)*2,np.sin(A_)*2+Z_*.6,.05,4,6,.6); e_=np.clip((Z_-1.235)/.04,0,1); lip=.022*np.sin(A_+2.)+.007*np.sin(3*A_+.4)+.004*fbm(np.cos(A_),np.sin(A_),.3,3,5,.5); lip-=sum(q_*np.exp(-(((A_-a0+np.pi)%(2*np.pi)-np.pi)/.07)**2) for a0,q_ in((.9,.030),(2.7,.018),(4.4,.034))); R_=R_*(1-.13*e_**2); Z2=Z_+lip*e_**1.4; V=np.stack([np.cos(A_)*R_+.035*Z_,np.sin(A_)*R_+.02*Z_,Z2],-1).reshape(-1,3); i=np.arange(nz-1)[:,None]*na+np.arange(na)[None]; j=np.arange(nz-1)[:,None]*na+(np.arange(na)[None]+1)%na; F=np.stack([i,j,j+na,i+na],-1).reshape(-1,4); wm=wood(); PX,PY=-.62,2.24; npmesh('post',V,F,wm,None,(PX,PY,0),True); cb=bmesh.new(); rg=[cb.verts.new(v) for v in V[(nz-1)*na:]]; ct=cb.verts.new((.035*1.27,.02*1.27,1.262)); [cb.faces.new((rg[k],rg[(k+1)%na],ct)) for k in range(na)]; obj('cap',cb,[wm],(PX,PY,0))
    # two strands of old barbed wire
    im,t,q,o=newmat('rustw'); c=nd(t,'NewGeometry').outputs['Position']; k=q.noise(c,160.,5,.65); p=nd(t,'BsdfPrincipled',{'Base Color':q.mix(q.ss(k,.35,.65),(.17,.075,.036),(.055,.032,.022)),'Metallic':.35,'Roughness':.72}); t.links.new(p.outputs[0],o.inputs[0])
    def path(P_,rad,cyc=False): cu=bpy.data.curves.new('wr','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); sp.points.add(len(P_)-1); [setattr(sp.points[k_],'co',(*p_,1)) for k_,p_ in enumerate(P_)]; cu.materials.append(im); return link(bpy.data.objects.new('wr',cu))
    for z0,sag,sd in((1.192,.030,0.),(.905,.042,1.7)):
        for x0,x1,y1 in((PX+.02,2.6,2.52),(PX+.02,-2.6,2.05)):
            y0=PY-.066; ln=math.hypot(x1-x0,y1-y0); f_=lambda u:Vector((x0+(x1-x0)*u,y0+(y1-y0)*u,z0-sag*4*u*(1-u)*ln/3.2+.0025*math.sin(u*23+sd)+.0015*math.sin(u*61+sd*3))); N_=int(ln/.0035)
            for h_ in(0,math.pi): path([f_(k_/N_)+Vector((0,math.cos(k_*.0035/.030*6.283+h_)*.0012,math.sin(k_*.0035/.030*6.283+h_)*.0012)) for k_ in range(N_+1)],.00105)
            s_=.09+.03*sd
            while s_<ln-.05: # barbs: two short wires wound round, four cut points
                c_=f_(s_/ln); d_=(f_(min(1,s_/ln+.01))-c_).normalized(); a0=r.uniform(0,6.28); e1=d_.cross(Vector((0,1,0))).normalized(); e2=d_.cross(e1)
                for q_ in(-1,1):
                    P_=[]; b0=a0+(1.5 if q_>0 else 0)
                    for k_ in range(29): u=k_/28; th=b0+u*2.4*6.283; P_.append(c_+d_*(q_*.0032+(u-.5)*.0058)+(e1*math.cos(th)+e2*math.sin(th))*.0026)
                    t0=(P_[0]-P_[1]).normalized(); t1=(P_[-1]-P_[-2]).normalized(); P_=[P_[0]+t0*.0125,P_[0]+t0*.004]+P_+[P_[-1]+t1*.004,P_[-1]+t1*.0125]; path(P_,.00088)
                s_+=.127+r.gauss(0,.006)
        stp=[Vector((PX+.026+.018*z0*0+sx,PY-.055-.010*abs(k_-4)/4*0,z0+zz)) for k_,(sx,zz) in enumerate(((-.006,.012),(-.006,.004),(-.005,-.006),(.001,-.010),(.007,-.006),(.008,.004),(.008,.012)))]; path([p_+Vector((.035*z0-.018,-.012,0)) for p_ in stp],.0016)
    # wild oats, dead and dry since May: hollow stems, a loose hanging head, papery husks with long awns
    def paper(nm,c0,c1,tr): m,t,q,o=newmat(nm); g=nd(t,'NewGeometry').outputs['Random Per Island']; c=q.mix(g,c0,c1); d_=nd(t,'BsdfDiffuse',[c]); l_=nd(t,'BsdfTranslucent',[c]); mx=nd(t,'MixShader',[tr,d_.outputs[0],l_.outputs[0]]); gl=nd(t,'BsdfAnisotropic',{'Color':(1,1,1,1),'Roughness':.42}); m2=nd(t,'MixShader',[.05,mx.outputs[0],gl.outputs[0]]); t.links.new(m2.outputs[0],o.inputs[0]); return m
    hm=paper('husk',(.30,.255,.185),(.44,.385,.285),.42); sm=paper('stemd',(.40,.33,.21),(.56,.47,.32),.25); KP=[]
    def leafy(b,p0,d,L,w,cu,n_=7,cup=.35):
        d=d.normalized(); s=d.cross(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))).normalized(); nn=d.cross(s); pr=None; p=p0.copy()
        for k in range(n_+1):
            u=k/n_; ww=w*math.sin(math.pi*min(1,.12+.88*u)**.8)*(1-u**6)+.00006; row=[b.verts.new(p+s*ww*q_+nn*(cup*ww*(abs(q_)**2))) for q_ in(-1,-.4,.4,1)]
            if pr: [b.faces.new((pr[j_],pr[j_+1],row[j_+1],row[j_])) for j_ in range(3)]
            pr=row; d=(d+Vector((0,0,-cu/n_))).normalized(); p=p+d*(L/n_)
        return p
    def tubeb(b,P_,R0,R1,k6=5):
        pr=None
        for k,p in enumerate(P_):
            d=(P_[min(k+1,len(P_)-1)]-P_[max(k-1,0)]).normalized(); e1=d.cross(Vector((0,1,.01))).normalized(); e2=d.cross(e1); w_=R0+(R1-R0)*k/(len(P_)-1); row=[b.verts.new(p+(e1*math.cos(t_*6.283/k6)+e2*math.sin(t_*6.283/k6))*w_) for t_ in range(k6)]
            if pr: [b.faces.new((pr[t_],pr[(t_+1)%k6],row[(t_+1)%k6],row[t_])) for t_ in range(k6)]
            pr=row
    def oat(x,y,h,detail=True):
        b=bmesh.new(); hb=bmesh.new(); a=r.uniform(0,6.28); ln=r.uniform(.05,.24)*h; N_=20; P_=[Vector((math.cos(a)*ln*(k/N_)**2.2+.003*math.sin(k*.9+a),math.sin(a)*ln*(k/N_)**2.2,h*(k/N_)-.06*ln*(k/N_)**4)) for k in range(N_+1)]; tubeb(b,P_,.0022,.0009)
        for _ in range(r.randint(1,3)): k=r.randint(4,11); a2=r.uniform(0,6.28); leafy(b,P_[k],Vector((math.cos(a2)*.5,math.sin(a2)*.5,1)),r.uniform(.10,.24),r.uniform(.0016,.0032),r.uniform(1.2,3.2),12,.6) # curled dead leaves
        for lv in range(r.randint(4,6)):
            k=N_-1-lv*2; p0=P_[k]
            for _ in range(r.randint(2,4) if detail else 2):
                a2=r.uniform(0,6.28); L_=(.028+.020*lv)*r.uniform(.6,1.25); Q=[p0+Vector((math.cos(a2)*L_*u,math.sin(a2)*L_*u,L_*(1.0*u-1.05*u*u))) for u in np.linspace(0,1,7)]; tubeb(b,Q,.00062,.00036,3); p1=Q[-1]
                dn=(Vector((math.cos(a2)*.25,math.sin(a2)*.25,-1.))+Vector((r.gauss(0,.12),r.gauss(0,.12),0))).normalized(); sd=dn.cross(Vector((r.gauss(0,1),r.gauss(0,1),.1))).normalized(); op=r.uniform(.10,.34); sz=r.uniform(.017,.025)
                leafy(hb,p1,dn+sd*op,sz,.0021,-.1,7,.8); leafy(hb,p1,dn-sd*op,sz*.93,.0021,-.1,7,.8)
                if r.random()<.55: leafy(hb,p1,dn,sz*.62,.0011,0,5,.5)
                if detail and r.random()<.6: a3=dn+sd*r.uniform(-.5,.5); M_=[p1+dn*sz*.3,p1+dn*sz*.3+a3*.014,p1+dn*sz*.3+a3*.014+(a3+Vector((r.gauss(0,.7),r.gauss(0,.7),0)))*.017]; tubeb(hb,M_,.00022,.00009,3)
        o1=obj('oat',b,[sm],(x,y,0)); o2=obj('oath',hb,[hm]); o2.parent=o1; [setattr(f_,'use_smooth',True) for o_ in(o1,o2) for f_ in o_.data.polygons]; KP.append((o1,r.uniform(.8,1.25),r.uniform(.6,1.4),x)); return o1
    for x,y,h in((-.40,2.16,1.04),(-.30,2.26,.92),(-.47,2.10,.86),(-.18,2.20,.83),(-.78,2.12,1.12),(-.71,2.30,.98),(.44,2.22,.90),(.58,2.16,1.06),(.66,2.28,.95),(.74,2.12,.85),(.33,2.30,.80),(.80,2.22,1.16),(-.86,2.24,1.0),(-.05,2.24,.78),(.12,2.14,.76)): oat(x,y,h)
    for _ in range(95): y=r.choice((r.uniform(.55,1.55),r.uniform(2.7,6.2))); oat(r.uniform(-.27,.27)*(y+1.43),y,r.uniform(.60,.98) if y>2 else r.uniform(.72,.98),False)
    for o_,w_,am,x_ in KP:
        o_.rotation_mode='XYZ'
        for f in range(1,n+3,2): t_=(f-1)/FPS; g_=.55+.45*math.sin(t_*.9-x_*1.3)+.25*math.sin(t_*2.1-x_*2.); o_.rotation_euler=(math.radians(.7*am*math.sin(t_*w_*3.7+x_*3.)),math.radians(am*(1.3*g_+.55*math.sin(t_*w_*5.1-x_*4.))),0); o_.keyframe_insert('rotation_euler',frame=f)
    # light: the whole town glowing from behind and below, a little cold sky from the left
    l=light('AREA',(.6,9.,.2),520,(1.,.66,.36),6.); l.data.shape='RECTANGLE'; l.data.size=9; l.data.size_y=1.6; aim(l,(0,2.2,1.)); l2=light('AREA',(-3.4,1.0,3.0),46.,(.46,.60,1.),1.2); aim(l2,(-.3,2.2,1.)); l3=light('AREA',(2.8,.4,1.6),3.5,(.80,.80,.95),1.2); aim(l3,(0,2.2,1.))
    CY=-1.43; fo=lambda t:1/lerp(1/3.64,1/8.0,ease((t-4.0)/2.6))
    c=cam(85,3.4); camrun(c,n,lambda t,u:(.0+.012*t,CY+.004*t,1.16+.002*t),lambda t,u:(.0+.006*t,40.,1.16-40*math.tan(math.radians(2.55))),lambda t,u:fo(t),(.0060,.0011),.55)
    J=[]
    for f in range(0,n+2): S_.frame_set(f); m=c.matrix_world; J.append(dict(m=[list(v) for v in m],s=c.data.dof.focus_distance))
    json.dump(dict(lens=85,fstop=3.4,cy=CY,cz=1.16,frames=J),open(f'{common.R}/cache/a1_cam.json','w')); return n
