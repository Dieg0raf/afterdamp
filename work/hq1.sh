#!/bin/zsh
# hq1.sh "module shot frame spp" ... : one full-quality frame of each shot, saved into frames2/ (the big render skips it later). pauses my own render while it runs
cd ${0:h}; P=$(pgrep -f "Blender.*all spp" | tail -1); [ -n "$P" ] && kill -STOP $P; trap '[ -n "$P" ] && kill -CONT $P' EXIT; export FRAMES=frames2
for j in $@; do a=(${=j}); f=$(printf %04d $a[3]); mkdir -p frames2/$a[2]; [ -e frames2/$a[2]/f_$f.png ] && continue
 app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $a[1] $a[2] $a[3] spp$a[4] 1920x804 taghq 2>&1 | grep -E "FRAME|Error|line [0-9]" | cut -c1-300; mv -n stills/$a[2]hq_$f.png frames2/$a[2]/f_$f.png; done
