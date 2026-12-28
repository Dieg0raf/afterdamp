#!/bin/zsh
# sofar.sh : two films of where the work stands. ../so-far-whole-film.mp4 (stills where a shot isn't rendered) and ../so-far-finished-shots.mp4 (only shots with every frame rendered)
cd ${0:h}; export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; mkdir -p cut; P=(0 700 1420 2150 2820 3230 4216)
for i in 1 2 3 4 5 6; do (nice -n 15 ./venv/bin/python v_sofar.py $P[$i] $P[$((i+1))] cut/s$i.mp4 && echo ok > cut/s$i.state || echo bad > cut/s$i.state) & [ $((i%3)) -eq 0 ] && wait; done; wait
for i in 1 2 3 4 5 6; do [ "$(cat cut/s$i.state)" = ok ] || { echo "PART $i FAILED"; exit 1; }; done
printf "file 's%d.mp4'\n" 1 2 3 4 5 6 > cut/s.txt
nice -n 15 ./venv/bin/python - <<'P'
import subprocess,imageio_ffmpeg,v_edl as E,v_sofar as S
F=imageio_ffmpeg.get_ffmpeg_exe(); W='../so-far-whole-film.mp4'
subprocess.run([F,'-y','-loglevel','error','-f','concat','-safe','0','-i','cut/s.txt','-i','v_mix.wav','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-map_metadata','-1',W],check=True)
P
nice -n 15 ./venv/bin/python sofar_join.py
/bin/ls -l ../so-far-*.mp4 | awk '{print $5,$9}'; echo SOFARDONE
