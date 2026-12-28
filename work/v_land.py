# the real place: elevation (Terrain Tiles / USGS 3DEP), aerial photo (USGS), streets (OpenStreetMap)
from f2_kit import *
import common
G_=f'{common.R}/geo'; _D=None
def dem():
    "height in metres, low ground cleaned; grid origin = Antioch waterfront 38.018, -121.815"
    global _D
    if _D is None:
        d=np.load(f'{G_}/dem.npz'); H=d['H'].copy(); H[H<0]=0; _D=(H,float(d['x0']),float(d['y0']),float(d['step']))
    return _D
KX,KY=math.cos(math.radians(38.018))*111320,110990
def hgt(X,Y):
    H,x0,y0,s=dem(); i=np.clip((Y-y0)/s,0,H.shape[0]-1.01); j=np.clip((X-x0)/s,0,H.shape[1]-1.01); a,b=i.astype(int),j.astype(int); u,v=i-a,j-b; return H[a,b]*(1-u)*(1-v)+H[a+1,b]*u*(1-v)+H[a,b+1]*(1-u)*v+H[a+1,b+1]*u*v
def skyline(lat,lon,bearing,hz,col=(.012,.013,.016),haze=(.10,.075,.075),L=16000.,r0=1500.,r1=31000.,half=62,na=1700,nr=620,up=1.,z=0.):
    "real hills as seen from one point: a fan of terrain with world +Y along the bearing. hz = colour the far air fades to"
    ox,oy=(lon+121.815)*KX,(lat-38.018)*KY; a=np.radians(np.linspace(-half,half,na)); r=np.exp(np.linspace(math.log(r0),math.log(r1),nr)); A,Rr=np.meshgrid(a,r); b=A+math.radians(bearing); X,Y=ox+Rr*np.sin(b),oy+Rr*np.cos(b); h=hgt(X,Y); h=np.where(h<6,0,h); g=np.gradient(h,axis=0)
    # below 20 m the survey holds nothing: add gullies and tree cover at their usual size so the ridge line is not smooth
    det=(5.*fbm(X,Y,230.,5,3,.6)+3.5*np.clip(fbm(X,Y,60.,4,8,.6)-.05,0,1))*np.clip((h-25)/90,0,1); hh=h*up+det-Rr**2/(2*6371000*1.15)-3.*(h<1); V=np.stack([Rr*np.sin(A),Rr*np.cos(A),hh+z],-1).reshape(-1,3); i=np.arange(nr-1)[:,None]*na+np.arange(na-1)[None]; F=np.stack([i,i+1,i+na+1,i+na],-1).reshape(-1,4)
    m,t,q,o=newmat('realhills'); pos=nd(t,'NewGeometry').outputs['Position']; d=nd(t,'VectorMath',[pos],operation='LENGTH').outputs['Value']; k=q.sub(1.,q.exp(q.mul(d,-1./L))); zz=nd(t,'SeparateXYZ',[pos]).outputs[2]; low=q.exp(q.mul(q.m('MAXIMUM',zz,0.),-1/170.)); k=q.m('MINIMUM',q.add(k,q.mul(low,.30)),.97); tr=q.mix(q.ss(q.noise(pos,.0042,7,.62),.50,.60),(1,1,1),(.42,.46,.36)); df=nd(t,'BsdfDiffuse',[q.mix(1.,col,tr,'MULTIPLY')]); em=nd(t,'Emission',[(*haze,1),k]); mx=nd(t,'AddShader',[nd(t,'MixShader',[k,df.outputs[0],None]).outputs[0],em.outputs[0]]); t.links.new(mx.outputs[0],o.inputs[0]); ob=npmesh('skyline',V,F,m); common.S.camera and None; return ob
def seat_cam(): common.S.camera.data.clip_end=60000
