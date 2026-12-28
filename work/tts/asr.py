from faster_whisper import WhisperModel
import soundfile as sf,re,glob,sys,numpy as np; sys.path.insert(0,'tts')
from scipy.signal import resample_poly
from math import gcd
from audition import L
T=dict(L); m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4); w=lambda s:re.sub(r"[^a-z ]","",s.lower().replace('-',' ')).split()
def ed(a,b):
    d=np.arange(len(b)+1)
    for i,x in enumerate(a,1):
        p=d.copy(); d[0]=i
        for j,y in enumerate(b,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(x!=y))
    return d[-1]
for f in sorted(glob.glob('tts/aud/*.wav')):
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); g=gcd(sr,16000); y=resample_poly(x,16000//g,sr//g).astype('float32'); s,_=m.transcribe(y,beam_size=5,language='en'); t=' '.join(q.text.strip() for q in s); k=T[f[-5]]
    # pitch by autocorrelation on voiced frames
    F=[]; n=640; E=np.sqrt(np.convolve(y*y,np.ones(n)/n,'same'))
    for i in range(0,len(y)-n*2,160):
        if E[i+n]<E.max()*.12: continue
        z=y[i:i+n*2]-y[i:i+n*2].mean(); a=np.correlate(z,z,'full')[len(z)-1:]; lo,hi=16000//320,16000//60; j=lo+np.argmax(a[lo:hi]); 
        if a[j]>.45*a[0]: F.append(16000/j)
    F=np.array(F); st=12*np.log2(F/np.median(F)); q=(E<E.max()*.03); print(f"{f[8:-4]:14s} errors {ed(w(k),w(t))}/{len(w(k))}  pitch {np.median(F):4.0f} Hz  movement {np.percentile(st,90)-np.percentile(st,10):4.1f} st  silence {q.mean()*100:3.0f}%  | {t}")
