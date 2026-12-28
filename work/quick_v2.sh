#!/bin/zsh
# a few frames of every shot into prev2/ for the quick cut: quick_v2.sh STEP SPP WxH [shots]. waits for battery and a free graphics chip, like render_v2.sh
cd ${0:h}; K=$1; Q=$2; SZ=$3; shift 3; LOW=${LOW:-15}; HIGH=${HIGH:-25}; export PREV=${PREV:-prev3}; mkdir -p $PREV logs
eval "$(grep -E '^(bat|gpu|busy|note|rest)\(\)' render_v2.sh)"; eval "$(grep '^J=' render_v2.sh)"
for j in $J; do a=(${=j}); s=$a[2]; [ $# -gt 0 ] && [[ ! " $* " == *" $s "* ]] && continue; rest; mkdir -p $PREV/$s; t=$(date +%s); app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $a[1] $s every$K spp$Q $SZ >> logs/quick.log 2>&1; note "quick $s: $(ls $PREV/$s | grep -c png) frames in $(( $(date +%s)-t )) s, battery $(bat)%"; done; echo QUICKDONE
