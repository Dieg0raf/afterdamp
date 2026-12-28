#!/bin/zsh
# picture + sound: cut_v2.sh rough|final [mix.wav] [out name]
cd ${0:h}; mkdir -p cut; M=${1:-rough}; X=${2:-v_mix.wav}; O=${3:-../preview-v2.mp4}
[ $M = rough ] && export DRAFT=1 CRF=19 SCALE=1280:536
P=($(./venv/bin/python -c "import v_edl as E;print(*[round(E.TOTAL*i/5) for i in range(6)])"))
for i in 1 2 3 4 5; do (nice -n 8 ./venv/bin/python v_edit.py range $P[$i] $P[$((i+1))] cut/v$i.mp4 && echo ok > cut/v$i.state || echo bad > cut/v$i.state) & done; wait
for i in 1 2 3 4 5; do [ "$(cat cut/v$i.state)" = ok ] || { echo "PART $i FAILED"; exit 1; }; done
printf "file 'v%d.mp4'\n" 1 2 3 4 5 > cut/v.txt; FF=$(./venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
$FF -y -loglevel error -f concat -safe 0 -i cut/v.txt -i $X -c:v copy -c:a aac -b:a 320k -movflags +faststart -map_metadata -1 $O; ls -la $O; echo CUTDONE
