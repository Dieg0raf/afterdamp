# checks a finished cut: length, decode, flashes, sound hits against picture. v_check.py file.mp4
import numpy as np,subprocess,imageio_ffmpeg,v_edl as E,sys,collections
F=sys.argv[1]; FF=imageio_ffmpeg.get_ffmpeg_exe(); r=subprocess.run([FF,'-v','error','-i',F,'-vf','scale=192:80','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True); print('decode errors:',r.stderr.decode()[:300] or 'none')
v=np.frombuffer(r.stdout,np.uint8).reshape(-1,80,192).astype(float)/255; a=np.frombuffer(subprocess.run([FF,'-v','error','-i',F,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
print('frames',len(v),'expected',E.TOTAL,'| picture',round(len(v)/24,3),'s sound',round(len(a)/48000,3),'s | under 3:00:',len(v)/24<=180)
L=v**2.2; d=np.diff(L,axis=0); f=((np.abs(d)>.10)&(np.minimum(L[1:],L[:-1])<.8)).mean((1,2))>.25; c=np.convolve(f,np.ones(24),'full')[:len(f)]
print('large light changes (up or down) in any one second: max',int(c.max()),'at',round((c.argmax()+1)/24,2),'s; two changes make one flash, limit is 5 flashes')
name=lambda i: next(e[1] for q,e in reversed(E.T) if q<=i); print(' by shot',dict(collections.Counter(name(i+1) for i in np.nonzero(f)[0])))
hop=240; e=np.array([np.sqrt((a[i*hop:(i+1)*hop]**2).mean()+1e-12) for i in range(len(a)//hop)]); lg=20*np.log10(e+1e-4)
def onset(t,w=.25): i0=int((t-w)*200); s=lg[i0:int((t+w)*200)]; g=s[5:]-s[:-5]; k=int(g.argmax()); return i0/200+(k+3)/200,g[k]
def pic(t,w=5): i=round(t*24); q=np.abs(np.diff(v[max(0,i-w):i+w],axis=0)).mean((1,2)); return (max(0,i-w)+int(q.argmax())+1)/24
print('hit           planned  picture   sound   sound-picture ms')
for n,t in [('fire','c7'),('fire ends','m5'),('blast','m7'),('dark after','m8'),('2020 yard','k3'),('gunfire','s9'),('phone','s12'),('title','AFTERDAMP')]: t=E.at(t); p=pic(t); o,g=onset(t); print(f'{n:12s} {t:8.3f} {p:8.3f} {o:8.3f}  {1000*(o-p):7.0f}   (+{g:.0f} dB)')
x=len(np.nonzero((v.max((1,2))<.02))[0]); print('all-black frames',x)
