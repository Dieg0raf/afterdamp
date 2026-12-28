#!/bin/zsh
# rough cut: preview frames + full soundtrack -> ../preview-rough.mp4
cd ${0:h}; mkdir -p cut; P=($(./venv/bin/python -c "import ad_edl as E;print(*[round(E.TOTAL*i/5) for i in range(6)])")); export DRAFT=1 CRF=19 SCALE=1280:536
J=(${=PARTS:-1 2 3 4 5}); for i in $J; do rm -f cut/r$i.ok; done
for i in $J; do (nice -n 8 ./venv/bin/python ad_edit.py range $P[$i] $P[$((i+1))] cut/r$i.mp4 && touch cut/r$i.ok) & done; wait
for i in 1 2 3 4 5; do [ -e cut/r$i.ok ] || { echo "PART $i FAILED"; exit 1; }; done
: > cut/r.txt; for i in 1 2 3 4 5; do echo "file 'r$i.mp4'" >> cut/r.txt; done
FF=$(./venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
$FF -y -loglevel error -f concat -safe 0 -i cut/r.txt -i ad_mix.wav -c:v copy -c:a aac -b:a 320k -movflags +faststart -map_metadata -1 ../preview-rough.mp4; ls -la ../preview-rough.mp4; echo ROUGHDONE
