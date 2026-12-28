# every take: words heard by speech-to-text, pitch, how long; run in ./venv
import sys,os,re,glob,json,numpy as np,soundfile as sf; sys.path.insert(0,'.')
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
from math import gcd
import v_edl as E
D=sys.argv[1]; T={n:s for n,_,s in E.VO}; m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=6)
NUM={'1851':'eighteen fifty one','1980':'nineteen eighty','2008':'two thousand and eight','2020':'twenty twenty','2023':'twenty twenty three','2024':'twenty twenty four','37':'thirty seven','25':'twenty five','4th':'fourth','3':'three','eight thousand':'eight thousand'}
def w(s):
    s=s.lower().replace('-',' ')
    for a,b in NUM.items(): s=re.sub(rf'\b{a}\b',b,s)
    return re.sub(r"[^a-z ]","",s).split()
def ed(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        p=d[:]; d[0]=i
        for j,y in enumerate(b,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(x!=y))
    return d[-1]
O=json.load(open(D+'/check.json')) if os.path.exists(D+'/check.json') else {}
for f in sorted(glob.glob(D+'/n*_*.wav'),key=lambda f:(int(re.findall(r'n(\d+)_',f)[0]),f)):
    k=os.path.basename(f)[:-4]
    if k in O: continue
    x,sr=sf.read(f); x=x if x.ndim==1 else x.mean(1); g=gcd(sr,16000); y=resample_poly(x,16000//g,sr//g).astype('float32'); s,_=m.transcribe(np.pad(y,8000),beam_size=5,language='en',word_timestamps=False); s=list(s); t=' '.join(q.text.strip() for q in s); r=T[k.split('_')[0]]
    n=640; e=np.sqrt(np.convolve(y*y,np.ones(n)/n,'same')); F=[]
    for i in range(0,len(y)-n*2,160):
        if e[i+n]<e.max()*.12: continue
        z=y[i:i+n*2]-y[i:i+n*2].mean(); a=np.correlate(z,z,'full')[len(z)-1:]; j=50+np.argmax(a[50:266])
        if a[j]>.45*a[0]: F.append(16000/j)
    F=np.array(F or [1]); O[k]=dict(err=int(ed(w(r),w(t))),n=len(w(r)),lp=round(float(np.mean([q.avg_logprob for q in s])),2) if s else -9,pitch=round(float(np.median(F))),dur=round(len(x)/sr,2),text=t)
    print(k,O[k],flush=True)
json.dump(O,open(D+'/check.json','w'),indent=1)
