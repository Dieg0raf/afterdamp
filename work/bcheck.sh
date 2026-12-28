#!/bin/zsh
# bcheck.sh file shot... : build only, no picture, to catch code errors
cd ${0:h}; f=$1; shift; for s in $@; do app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $f $s 2>&1 | grep -E "BUILT|NOTE wheel|NOTE ground|Error|line [0-9]|MISS" | cut -c1-240; done
