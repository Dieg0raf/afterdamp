# checks a finished cut: length, decode, flashes, sound hits against picture. ad_check.py file.mp4
import numpy as np,subprocess,imageio_ffmpeg,ad_edl as E,sys
F=sys.argv[1]; FF=imageio_ffmpeg.get_ffmpeg_exe(); r=subprocess.run([FF,'-v','error','-i',F,'-vf','scale=192:80','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True); print('decode errors:',r.stderr.decode()[:300] or 'none')
v=np.frombuffer(r.stdout,np.uint8).reshape(-1,80,192).astype(float)/255; a=np.frombuffer(subprocess.run([FF,'-v','error','-i',F,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
print('frames',len(v),'expected',E.TOTAL,'| picture',round(len(v)/24,3),'s sound',round(len(a)/48000,3),'s')
L=v**2.2; d=np.diff(L,axis=0); f=((np.abs(d)>.10)&(np.minimum(L[1:],L[:-1])<.8)).mean((1,2))>.25; c=np.convolve(f,np.ones(24),'full')[:len(f)]
print('large light changes in any one second: max',int(c.max()),'at',round((c.argmax()+1)/24,2),'s'); print(' seconds with 5 or more:',sorted({round((i+1)/24,1) for i in np.nonzero(c>=5)[0]})[:40])
import collections; w=collections.Counter(next(e[1] for q,e in reversed(E.T) if q<=i+1) for i in np.nonzero(f)[0]); print(' by shot',dict(w))
hop=480; e=np.array([np.sqrt((a[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(len(a)//hop)]); lg=20*np.log10(e+1e-4)
def onset(t,w=.25): # largest rise in level near t
    i0=int((t-w)*100); s=lg[i0:int((t+w)*100)]; g=s[3:]-s[:-3]; k=int(g.argmax()); return i0/100+(k+2)/100,g[k]
m=v.mean((1,2))
def pic(t,w=8): i=round(t*24); q=np.abs(np.diff(v[max(0,i-w):i+w],axis=0)).mean((1,2)); return (max(0,i-w)+int(q.argmax())+1)/24
print('hit             planned  picture   sound   sound-picture ms')
for n,t in [('s3 cut',E.at('s3')),('f1 fall',E.at('f1')),('m2 blast',E.at('m2')),('c3 fire',E.at('c3')),('climb start',E.MSTART),('climb end',E.MEND),('title',E.at('AFTERDAMP'))]: p=pic(t); o,g=onset(t); print(f'{n:14s} {t:8.3f} {p:8.3f} {o:8.3f}  {1000*(o-p):7.0f}   (+{g:.0f} dB)')
