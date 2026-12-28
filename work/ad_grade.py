# film finish shared by stills and the edit: sharpen, grade by look, halation, vignette, grain. usage: ad_grade.py look in.png out.png
import cv2,numpy as np,sys
W,H=1920,804
X,Y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); VIG=(1-.26*np.clip(X**2*.75+Y**2*.45,0,1.4)**1.3)[...,None]
GR=[]; rg=np.random.default_rng(3)
for i in range(12): n=cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),.9); GR.append((n/n.std())[...,None])
# look: gain, saturation, shadow tint BGR, highlight tint BGR, contrast, lift
LOOK=dict(lamp=(1.05,.96,(.008,.006,.003),(-.08,-.02,.03),.20,.004),dusk=(1.05,.90,(.014,.009,.002),(-.06,-.01,.03),.16,.006),river2=(1.05,.88,(.016,.010,.003),(-.05,-.01,.03),.16,.006),cold=(1.05,.72,(.014,.010,.004),(.01,.01,.0),.18,.005),gym=(1.03,.92,(.012,.010,.002),(-.02,.0,.01),.16,.005),night=(1.12,1.02,(.016,.009,-.002),(-.10,-.01,.03),.16,.006),fire=(1.02,.95,(.010,.005,.002),(-.21,.028,.02),.16,.003),mine=(1.05,.86,(.008,.006,.002),(-.24,.045,.02),.14,.003),fall=(1.05,.95,(.014,.009,.0),(-.08,-.01,.02),.15,.003),day51=(1.03,.80,(.010,.012,.012),(-.10,.01,.04),.08,.016),river=(1.0,.70,(.018,.012,.004),(.02,.01,.0),.08,.012),school=(1.05,1.0,(.012,.010,.0),(-.05,.0,.02),.12,.006),dawn=(1.04,1.0,(.014,.006,.004),(-.08,-.01,.04),.09,.010),gold=(.92,.88,(.050,.018,-.012),(-.11,.006,.017),.42,.000),plain=(1,1,(0,0,0),(0,0,0),.08,.0))
def grade(x,look):
    "x BGR 0..1"
    g,sat,sh,hi,con,lift=LOOK[look]; x=np.clip(x*g,0,None); l=(x@np.array([.07,.72,.21],np.float32))[...,None]; k=np.clip(1-l*2.6,0,1)*np.clip(l*14,0,1)
    x=x+k*np.array(sh,np.float32); x=l+(x-l)*sat; h=np.clip((l-.35)*1.6,0,1); x=np.clip(x*(1+h*np.array(hi,np.float32)),0,1); x=x*(1-con)+con*(x*x*(3-2*x)); return lift+x*(1-lift)
def finish(im,look,i=0,scale=True):
    x=im.astype(np.float32)/(65535 if im.dtype==np.uint16 else 255); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_LANCZOS4) if x.shape[1]!=W else x; b=cv2.GaussianBlur(x,(0,0),1.3); x=np.clip(x+(x-b)*.45,0,1); x=grade(x,look); h=cv2.GaussianBlur(np.clip(x-.62,0,1),(0,0),9); x=x+h*np.array([.05,.16,.40],np.float32); x=x*VIG
    return x
def grain(x,i=0,k=1.):
    l=x.mean(2,keepdims=True); return x+k*GR[(i*5)%12][::(1 if i%2 else -1),::(1 if (i//2)%2 else -1)]*(.0025+.0090*np.sqrt(np.clip(l,0,1))*(1-l*.6))
if __name__=='__main__':
    im=cv2.imread(sys.argv[2],cv2.IMREAD_UNCHANGED); cv2.imwrite(sys.argv[3],(np.clip(grain(finish(im,sys.argv[1])),0,1)*255+.5).astype(np.uint8))
