# the narrator: one designed voice (q1), kept the same across lines by giving the model its own first sample. several takes per line, best kept by measurement
import sys,os,re,time,glob,numpy as np,soundfile as sf; sys.path.insert(0,'.')
import v_edl as E
from mlx_audio.tts.utils import load_model
import mlx.core as mx
REF,RT=sys.argv[1],{'a':"Long before the town, there was the river. This is Bay Miwok land.",'b':"The blast took seconds. What killed some of them came after. Miners have a word for it."}[sys.argv[1][-5]]; OUT=sys.argv[2]; TK=int(sys.argv[3]); only=sys.argv[4:]
SAY={'In 1851,':'In eighteen fifty-one,','In 1980,':'In nineteen eighty,','in 1980,':'in nineteen eighty,','In 2008,':'In two thousand and eight,','In 2020,':'In twenty twenty,','In 2023,':'In twenty twenty-three,','in 2024,':'in twenty twenty-four,'}
os.makedirs(OUT,exist_ok=True); m=load_model('mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16')
for n,t,s in E.VO:
    if only and n not in only: continue
    for a,b in SAY.items(): s=s.replace(a,b)
    for k in range(TK if TK<9 else 0):
        f=f'{OUT}/{n}_{k}.wav'
        if os.path.exists(f): continue
        mx.random.seed(100+k*7); r=list(m.generate(text=s,ref_audio=REF,ref_text=RT,lang_code='english',temperature=.75 if k else .6)); x=np.concatenate([np.array(q.audio) for q in r]); sf.write(f,x,r[0].sample_rate); print(n,k,round(len(x)/r[0].sample_rate,2),flush=True)
