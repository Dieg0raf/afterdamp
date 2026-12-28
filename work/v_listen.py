# can the words be made out in the finished mix? python v_listen.py v_mix.wav
import sys,numpy as np,soundfile as sf,re,json
from scipy.signal import resample_poly
import v_edl
from faster_whisper import WhisperModel
x,sr=sf.read(sys.argv[1]); bed=np.load('cache/v_bed.npy'); L=json.load(open('tts/vo/len.json')); M=WhisperModel('small.en',device='cpu',compute_type='int8',local_files_only=True); nm=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower().replace("-"," ")).split()
def wer(a,b):
    d=np.arange(len(b)+1)
    for i,p in enumerate(a,1):
        e=d.copy(); d[0]=i
        for j,q in enumerate(b,1): d[j]=min(e[j]+1,d[j-1]+1,e[j-1]+(p!=q))
    return int(d[-1])
db=lambda v:20*np.log10(np.sqrt((v**2).mean())+1e-9)
for n,t,s in v_edl.VO:
    i,j=int(t*sr),int((t+L[n])*sr); v,_=sf.read(f'tts/vo/{n}.wav'); y=x[max(0,i-sr//3):j+sr//3].mean(1); g=resample_poly(y,1,3).astype(np.float32); t_=' '.join(z.text.strip() for z in M.transcribe(g,beam_size=5)[0]); b=bed[i:j]; print(f'{n:4s} voice over bed {db(x[i:j])-db(b):5.1f} dB  bed {db(b):6.1f}  wrong words {wer(nm(s),nm(t_))}/{len(nm(s))}  {t_}')
