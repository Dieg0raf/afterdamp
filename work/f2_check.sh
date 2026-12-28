#!/bin/zsh
cd ${0:h}; FF=$(./venv/bin/python -c "import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())")
$FF -hide_banner -i f2_mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|LRA|Peak):' &
./venv/bin/python - <<'P' &
import soundfile as sf,numpy as np
x,sr=sf.read('f2_mix.wav'); print('  '.join(f'{a}s {20*np.log10(np.sqrt((x[a*sr:(a+3)*sr]**2).mean())+1e-9):.0f}' for a in range(0,120,3)))
P
wait
