from faster_whisper import WhisperModel
import soundfile as sf,re
from scipy.signal import resample_poly
from f2_edl import at,blk,MEND
src=open('f2_tts.py').read(); T=dict(re.findall(r"\('(\w+)',\"(.*?)\"",src)); A=open('f2_audio.py').read(); e1,r1,r2,t1,t2,t3,t4,h1,h3,gal,w1,d1=[at(n) for n in('e1','r1','r2','t1','t2','t3','t4','h1','h3','gal','w1','d1')]; B3=blk(2); CUT=MEND
x,_=sf.read('f2_mix.wav'); x=resample_poly(x.mean(1),1,3).astype('float32'); m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
for f,n,e in re.findall(r"(ai|wet_w)\('(\w+)',([\w\+\.]+)",A):
    a=eval(e); d=len(sf.read(f'vo2/{n}.wav')[0])/24000; s,_=m.transcribe(x[int((a-.35)*16000):int((a+d+.45)*16000)],beam_size=5,condition_on_previous_text=False,language='en'); print(f'{n:4s}{a:7.2f}  {T[n]}  ->  ',' '.join(q.text.strip() for q in s))
