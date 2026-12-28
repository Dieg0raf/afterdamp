# v_sofar.py a b out.mp4 : the film as it stands today. finished shots play from frames2; a shot that isn't rendered shows its newest test picture, standing still, with a label
import os,sys,glob,cv2,subprocess
import v_edl as E,v_edit as V
def have(s): return len(glob.glob(f'frames2/{s}/f_*.png'))
def full(s): return have(E.ALIAS[s][0] if s in E.ALIAS else s)>=E.NEED[E.ALIAS[s][0] if s in E.ALIAS else s]
ST={}
def still(s):
    if s not in ST: q=sorted(glob.glob(f'tst/{s}/f_*.png')+glob.glob(f'frames_old/singles/{s}/f_*.png'),key=os.path.getmtime)[-1]; print(s,'still',q); ST[s]=cv2.imread(q,-1)[...,:3]
    return ST[s]
raw0=V.raw
def raw(s,k):
    if full(s): return raw0(s,k)
    r=E.ALIAS[s][0] if s in E.ALIAS else s; p=f'frames2/{r}/f_{k:04d}.png'
    return cv2.imread(p,-1) if s not in E.ALIAS and os.path.exists(p) else still(r)
V.raw=raw; words0=V.words
def words(x,i):
    x=words0(x,i); s=[b for a,b in E.T if a<=i][-1][1]
    return x if full(s) else V.lay(x,'STILL PICTURE, NOT RENDERED YET','note',V.W-60,44,.55,'r')
V.words=words
# light on the computer: a still is graded once, without moving fog, and each process keeps to one core
cv2.setNumThreads(1); FC={}; fin0=V.finish
def fin(c,look,i):
    k=id(c)
    if not any(c is q for q in ST.values()): return fin0(c,look,i)
    if k not in FC: FC[k]=fin0(c,look,i)
    return FC[k].copy()
V.finish=fin
for s_ in [e[1] for e in E.EDL if e[0]=='shot']:
    if not full(s_): V.TWEAK.pop(s_,None)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    pr=subprocess.Popen([V.FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{V.W}x{V.H}','-r','24','-i','-','-c:v','libx264','-threads','1','-preset','medium','-crf','17','-tune','film','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',out],stdin=subprocess.PIPE); V.title(0,132); V.endim('E1'); V.endim('E2')
    with ThreadPoolExecutor(1) as ex:
        for q in range(a,b,8):
            for y in ex.map(V.frame,range(q,min(b,q+8))): pr.stdin.write(y.tobytes())
    pr.stdin.close(); sys.exit(pr.wait())
