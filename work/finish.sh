#!/bin/zsh
# finish.sh : from finished frames to the files to hand over. picture at top quality once, then copies of it
cd ${0:h}; FF=$(./venv/bin/python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"); O=..
CRF=${CRF:-14} ./cut_v2.sh final v_mix.wav $O/afterdamp-master.mp4 | tail -2 || exit 1
[ -e $O/afterdamp-master.mp4 ] || exit 1
sh=(-map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -maxrate 9M -bufsize 18M -tune film -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -map_metadata -1)
$FF -y -loglevel error -i $O/afterdamp-master.mp4 -i v_mix.wav $sh $O/afterdamp-share.mp4
$FF -y -loglevel error -i $O/afterdamp-share.mp4 -i v_mix_novoice.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -map_metadata -1 $O/afterdamp-share-no-voice.mp4
for f in master share share-no-voice; do echo "== $f"; ./venv/bin/python v_check.py $O/afterdamp-$f.mp4 | head -3; $FF -hide_banner -i $O/afterdamp-$f.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|LRA|Peak):'; done; ls -la $O/afterdamp-*; echo FINISHED
