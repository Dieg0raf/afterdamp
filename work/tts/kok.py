import sys,soundfile as sf; sys.path.insert(0,'tts')
from audition import L
from kokoro_onnx import Kokoro
D='../../after-you/work/dl/kokoro/'; k=Kokoro(D+'kokoro-v1.0.onnx',D+'voices-v1.0.bin')
import os; os.makedirs('tts/aud',exist_ok=True)
for v,sp in(('af_heart',.84),('am_michael',.82),('am_onyx',.86),('bm_george',.84),('af_nicole',.9)):
    for n,t in L: a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); sf.write(f'tts/aud/{v}_{n}.wav',a,sr); print(v,n,round(len(a)/sr,2))
