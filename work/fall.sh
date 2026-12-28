#!/bin/zsh
# fall.sh 1,12,24 : flat previews of the falling figure in one sheet
cd ${0:h}; app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P t_fall.py -- $1 2>&1 | grep -E "LOW|NOTE|Error|line [0-9]" | cut -c1-420
./venv/bin/python - $1 <<'P'
import sys
from PIL import Image,ImageDraw
F=[int(v) for v in sys.argv[1].split(',')]; W=480; H=240; C=4; R=(len(F)+C-1)//C
for k in 'ab':
    s=Image.new('RGB',(W*C,H*R))
    for i,f in enumerate(F):
        im=Image.open(f'cache/fall/{k}_{f:03d}.png').convert('RGB').resize((W,H)); ImageDraw.Draw(im).text((6,4),str(f),fill=(255,0,0)); s.paste(im,(i%C*W,i//C*H))
    s.save(f'cache/fall/sheet_{k}.png')
P
