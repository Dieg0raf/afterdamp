import cv2,numpy as np,subprocess,imageio_ffmpeg,f2_edl as edl,sys
F=sys.argv[1]
FF=imageio_ffmpeg.get_ffmpeg_exe()
v=np.frombuffer(subprocess.run([FF,'-v','error','-i',F,'-vf','scale=192:80','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,80,192).astype(float)/255
a=np.frombuffer(subprocess.run([FF,'-v','error','-i',F,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32)
print('frames',len(v),'expected',edl.TOTAL,'audio s',len(a)/24000)
e=np.array([np.sqrt((a[i*1000:(i+1)*1000]**2).mean()+1e-12) for i in range(min(len(v),len(a)//1000))]); de=np.diff(np.log10(e+1e-3))
for n,t in (('card',17.5),('dark Earth',edl.at('e2')),('montage start',edl.MSTART),('hard cut',edl.MEND),('title',97.0),('door shot',edl.at('d1')),('end card',edl.ENDC)):
    f=round(t*24); w=slice(f-4,f+6); dv=np.abs(np.diff(v.mean((1,2))))[w]; da=np.abs(de)[w]; print(f'{n:14s} frame {f} picture change @ {f-4+int(np.argmax(dv))+1}  sound change @ {f-4+int(np.argmax(da))+1}')
L=(v**2.2); fl=[]
for i in range(1,len(L)): d=L[i]-L[i-1]; fl.append(((np.abs(d)>.10)&(np.minimum(L[i],L[i-1])<.8)).mean()>.25)
fl=np.array(fl); r=np.convolve(fl,np.ones(24),'full')[:len(fl)]; print('large-area flash transitions per second: max',int(r.max()),'at',round(int(r.argmax())/24,1),'s  (general limit is 6 = three flashes)')
