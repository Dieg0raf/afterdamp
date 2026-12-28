# loudness and true-peak limiting. measures itself with ffmpeg's ebur128
import numpy as np,soundfile as sf,subprocess,re,imageio_ffmpeg
from scipy.ndimage import minimum_filter1d,uniform_filter1d
from scipy.signal import resample_poly
FF=imageio_ffmpeg.get_ffmpeg_exe(); SR=48000
def measure(p):
    o=subprocess.run([FF,'-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; o=o[o.rindex('Summary'):]; g=lambda k:float(re.search(k+r':\s+(-?[\d.]+)',o).group(1)); return g('I'),g('LRA'),g('Peak')
def limit(x,ceil):
    os_=resample_poly(x,4,1,axis=0); pk=np.abs(os_).max(1); pk=np.pad(pk,(0,(-len(pk))%4)).reshape(-1,4).max(1)[:len(x)]; g=np.minimum(1,ceil/np.maximum(pk,1e-9)); w=int(.005*SR); g=minimum_filter1d(g,2*w+1); r=int(.060*SR); h=g.copy(); return x*np.minimum(uniform_filter1d(h,2*w+1),g+0*r)[:,None] if False else x*uniform_filter1d(minimum_filter1d(g,2*w+1),2*w+1)[:,None]
def go(mix,target=-16.0,ceil=10**(-3.0/20)):
    g=.5
    for k in range(5):
        y=limit(np.tanh(mix*g*.8)/.8*1.0,ceil); sf.write('ad_mix.wav',y,SR,subtype='PCM_24'); i,l,p=measure('ad_mix.wav'); print(f'pass {k}: {i} LUFS, range {l}, true peak {p} dB')
        if abs(i-target)<.25: break
        g*=10**((target-i)/20)
if __name__=='__main__': go(np.load('cache/mix_raw.npy'))
