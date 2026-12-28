# chosen take per line -> close, warm, dry with a trace of room. writes tts/vo/n*.wav (48 kHz mono, about -20 LUFS) and a sample with room tone
import sys,os,json,numpy as np,soundfile as sf; sys.path.insert(0,'.')
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
P=dict(n1=0,n2=0,n3=4,n4=3,n5=0,n6=0,n7=4,n8=1,n9=2,n10=0,n11=3,n12=1,n13=0,n14=0,n15=0,n16=0,n17=4,n18=1,n19=0); SR=48000; os.makedirs('tts/vo',exist_ok=True); R=np.random.default_rng(4)
db=lambda d:10**(d/20)
def bp(x,a,b,n=2): return sosfiltfilt(butter(n,[a,b],'band',fs=SR,output='sos'),x)
n=int(.16*SR); t=np.arange(n)/SR; ir=R.normal(0,1,n)*np.exp(-t*38); ir=sosfilt(butter(2,[220,5200],'band',fs=SR,output='sos'),ir); ir[:int(.004*SR)]=0; ir/=np.sqrt((ir**2).sum())
def rms(x): return np.sqrt((x*x).mean()+1e-12)
def fin(x):
    x=sosfiltfilt(butter(2,58,'high',fs=SR,output='sos'),x); x=x+bp(x,85,210)*(db(3.2)-1)+bp(x,2200,4600)*(db(1.6)-1)-bp(x,350,620)*(1-db(-1.8))
    e=np.sqrt(sosfilt(butter(1,9,fs=SR,output='sos'),bp(x,5200,10500)**2).clip(0)); th=np.percentile(e,96); g=np.minimum(1,(th/(e+1e-9)))**.6; hi=bp(x,5200,10500); x=x-hi*(1-g)
    e=np.sqrt(sosfilt(butter(1,14,fs=SR,output='sos'),x*x).clip(1e-12)); th=rms(x)*1.05; g=np.where(e>th,(e/th)**(-.62),1.); g=sosfiltfilt(butter(1,18,fs=SR,output='sos'),g); x=x*g
    x=x+fftconvolve(x,ir)[:len(x)]*.055; x=np.tanh(x*1.4/np.abs(x).max()*.8)/1.4; return x
def room(n): 
    r=R.normal(0,1,n); r=sosfilt(butter(1,420,fs=SR,output='sos'),r)+.05*sosfilt(butter(1,[900,5000],'band',fs=SR,output='sos'),R.normal(0,1,n)); return r/rms(r)
from ad_master import measure
D={}
def lufs(x): sf.write('tts/vo/_t.wav',np.tile(np.pad(x,(0,max(0,SR//2-len(x)))),3 if len(x)<4*SR else 1),SR,'PCM_24'); return measure('tts/vo/_t.wav')[0]
for k,v in P.items():
    x,sr=sf.read(f'tts/n1/{k}_{v}.wav'); x=resample_poly(x,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr)); a=np.convolve(np.abs(x),np.ones(960)/960,'same'); q=np.where(a>a.max()*.012)[0]; x=x[max(0,q[0]-1500):q[-1]+7000]; x=np.pad(x,(0,4000)); x=fin(x); x[:400]*=np.linspace(0,1,400); x[-5000:]*=np.linspace(1,0,5000)
    x*=db(-19-lufs(x)); from ad_master import limit; x=limit(x[:,None],db(-2.5))[:,0]; sf.write(f'tts/vo/{k}.wav',x,SR,'PCM_24'); D[k]=round(len(x)/SR,2)
os.remove('tts/vo/_t.wav'); json.dump(D,open('tts/vo/len.json','w')); print(D)
if __name__=='__main__':
    L=[('n1',.8),('n6',2.4),('n7',.9),('n8',1.),('n9',1.2),('n18',2.6),('n19',1.4)]; o=[]
    for k,g in L: o+= [np.zeros(int(g*SR)),sf.read(f'tts/vo/{k}.wav')[0]]
    o=np.concatenate(o+[np.zeros(SR)]); o=o+room(len(o))*db(-56); from ad_master import limit; o=limit((o*db(1.5))[:,None],db(-3))[:,0]; print('peak',np.abs(o).max(),len(o)/SR); sf.write('tts/sample.wav',o,SR)
