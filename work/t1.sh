#!/bin/zsh
# t1.sh module shot frame... : test frames into tst/ at the sample size, graded
cd ${0:h}; m=$1; s=$2; shift 2; rm -f tst/$s/*.png(N); mkdir -p tst/$s; for f in $@; do rm -f stills/${s}_$(printf %04d $f).png; done
app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $m $s $@ spp28 1440x604 2>&1 | grep -E "FRAME|Error|line [0-9]" | cut -c1-200
for f in $@; do cp stills/${s}_$(printf %04d $f).png tst/$s/f_$(printf %04d $f).png; done
