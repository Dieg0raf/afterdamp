#!/bin/zsh
# st.sh file shot look frames [spp12 1080x452] : test render(s) plus graded copy, one GPU job at a time
cd ${0:h}; f=$1; s=$2; k=$3; shift 3; app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $f $s "$@" 2>&1 | grep -E "BUILT|FRAME|NOTE|LOW|Error|line [0-9]|MISS" | grep -v Draco | cut -c1-300
for a in "$@"; do [[ $a == <-> ]] && ./venv/bin/python ad_grade.py $k stills/${s}_$(printf %04d $a).png stills/${s}_$(printf %04d $a)_g.png; done
