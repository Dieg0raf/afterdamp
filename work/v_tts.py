import sys,os,soundfile as sf; sys.path.insert(0,'.')
from kokoro_onnx import Kokoro
import v_edl as E
D='../../after-you/work/dl/kokoro/'; k=Kokoro(D+'kokoro-v1.0.onnx',D+'voices-v1.0.bin'); v=sys.argv[1] if len(sys.argv)>1 else 'af_heart'; sp=float(sys.argv[2]) if len(sys.argv)>2 else .84; o=f'vo_{v}'; os.makedirs(o,exist_ok=True)
for n,t,s in E.VO: a,sr=k.create(s,voice=v,speed=sp,lang='en-us'); sf.write(f'{o}/{n}.wav',a,sr); print(n,round(t,2),round(len(a)/sr,2),s)
