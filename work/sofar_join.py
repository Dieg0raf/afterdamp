# only the finished shots, joined in story order, from the whole-film video
import subprocess,imageio_ffmpeg,v_edl as E,v_sofar as S
F=imageio_ffmpeg.get_ffmpeg_exe(); W='../so-far-whole-film.mp4'; R=[]
for e in E.EDL:
    if e[0]!='shot' or not S.full(e[1]): continue
    a=E.F(e[1]); b=a+e[3]
    if R and R[-1][1]==a: R[-1][1]=b; R[-1][2].append(e[1])
    else: R.append([a,b,[e[1]]])
print('finished:',R,'seconds',sum(b-a for a,b,_ in R)/24); sel='+'.join(f'between(n,{a},{b-1})' for a,b,_ in R)
subprocess.run([F,'-y','-loglevel','error','-i',W,'-an','-vf',f"select='{sel}',setpts=N/24/TB",'-r','24','-c:v','libx264','-threads','4','-crf','17','-preset','fast','-tune','film','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','cut/fin_v.mp4'],check=True)
f=''.join(f"[0:a]atrim=start={a/24}:end={b/24},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={(b-a)/24-.35}:d=0.35[a{i}];" for i,(a,b,_) in enumerate(R))+''.join(f'[a{i}]' for i in range(len(R)))+f'concat=n={len(R)}:v=0:a=1[a]'
subprocess.run([F,'-y','-loglevel','error','-i','v_mix.wav','-filter_complex',f,'-map','[a]','cut/fin_a.wav'],check=True)
subprocess.run([F,'-y','-loglevel','error','-i','cut/fin_v.mp4','-i','cut/fin_a.wav','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-map_metadata','-1','../so-far-finished-shots.mp4'],check=True)
