# how much three neighbouring frames shimmer: tnoise.py img1 img2 img3
import sys,subprocess,numpy as np,imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
def L(f):
    from PIL import Image; w,h=Image.open(f).size; r=subprocess.run([FF,'-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb48le','-'],capture_output=True).stdout; return np.frombuffer(r,np.uint16).reshape(h,w,3).astype(np.float32)/65535
if __name__=='__main__':
    A=[L(f).mean(-1) for f in sys.argv[1:4]]; d=(2*A[1]-A[0]-A[2])*255/6**.5; H,W=d.shape; print('shimmer /255  all %.3f  top-mid %.3f  low-left %.3f'%(d.std(),d[H//8:H//3,W//2:W*2//3].std(),d[H*3//4:,W//6:W//2].std()))
