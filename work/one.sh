#!/bin/zsh
# one.sh "module shot frame" ... : quick test frames into tst/, pausing my own render while they run
cd ${0:h}; P=$(pgrep -f "Blender.*all spp" | tail -1); [ -n "$P" ] && kill -STOP $P; trap '[ -n "$P" ] && kill -CONT $P' EXIT
for j in $@; do a=(${=j}); f=$(printf %04d $a[3]); mkdir -p tst/$a[2]; rm -f stills/$a[2]_$f.png; app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $a[1] $a[2] $a[3] spp28 1440x604 2>&1 | grep -E "FRAME|Error|line [0-9]" | cut -c1-300; cp stills/$a[2]_$f.png tst/$a[2]/f_$f.png; done
