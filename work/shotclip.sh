#!/bin/zsh
# shotclip.sh shot out.mp4 : one finished shot (from frames2) with its words, narration and sound
cd ${0:h}; s=$1; o=$2; R=($(./venv/bin/python -c "import v_edl as E;a=E.at('$s')*24;n=next(e[3]-e[2]+1 for e in E.EDL if e[1]=='$s');print(round(a),round(a)+n)" 2>/dev/null)); echo range $R
CRF=16 ./venv/bin/python v_edit.py range $R[1] $R[2] cut/clip_$s.mp4 || exit 1
FF=$(./venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"); d=$(( ($R[2]-$R[1])/24. ))
$FF -y -loglevel error -i cut/clip_$s.mp4 -ss $(( $R[1]/24. )) -t $d -i v_mix.wav -af "afade=t=out:st=$((d-.6)):d=0.6" -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart -map_metadata -1 $o; ls -la $o
