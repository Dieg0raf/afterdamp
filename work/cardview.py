import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np,sys,subprocess,imageio_ffmpeg,re
FF=imageio_ffmpeg.get_ffmpeg_exe()
def exr(f):
    p=subprocess.run([FF,'-i',f],capture_output=True,text=True).stderr; w,h=map(int,re.search(r', (\d+)x(\d+)',p).groups()); b=subprocess.run([FF,'-loglevel','error','-i',f,'-f','rawvideo','-pix_fmt','gbrapf32le','-'],capture_output=True).stdout; a=np.frombuffer(b,np.float32).reshape(4,h,w); return np.stack([a[1],a[0],a[2],a[3]],-1)
def ramp(v):
    xs=[0,.03,.12,.35,.8,2.]; C=np.array([[0,0,0],[.10,.012,.001],[.75,.14,.012],[1.6,.55,.07],[3.,1.6,.42],[4.5,3.2,1.4]]); return np.stack([np.interp(v,xs,C[:,i]) for i in range(3)],-1)
o=[]
for f in sys.argv[2:]:
    i=exr(f); R=i[...,2]; A=i[...,3] if i.shape[2]>3 else R*0; print(f,'max',R.max().round(2),'p95',np.percentile(R[R>.001],95).round(3) if (R>.001).any() else 0,'A',A.max().round(2)); c=ramp(R)+A[...,None]*.02; c=1-np.exp(-c*1.1); o.append(cv2.resize(((c**(1/2.2))[...,::-1]*255).astype(np.uint8),(480,480*i.shape[0]//i.shape[1])))
h=max(x.shape[0] for x in o); cv2.imwrite(sys.argv[1],np.hstack([np.vstack([x,np.zeros((h-x.shape[0],480,3),np.uint8)]) for x in o]))
