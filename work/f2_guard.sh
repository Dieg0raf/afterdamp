#!/bin/zsh
# waits for the render; pauses it between frames if the battery gets to 6%
cd ${0:h}; k=0
until [ $(grep -c DONE f2_progress.txt) -ge 2 ]; do sleep 5; k=$((k+1))
  p=$(pmset -g batt | grep -oE '[0-9]+%' | head -1 | tr -d %)
  [ $((k%24)) -eq 1 ] && echo "$(date +%T) battery $p% t1 $(ls frames/t1|wc -l) r2 $(ls frames/r2 2>/dev/null|wc -l) v1 $(ls frames/v1 2>/dev/null|wc -l) h1b $(ls frames/h1b 2>/dev/null|wc -l)" | tr -s ' '
  if [ "$p" -le 6 ]; then pkill -f 'f2_final.sh f2_b t1'; for s in t1 r2 v1 h1b; do pgrep -f -- "-- $s all" >/dev/null && L=logs/f2_$s.log && n=$(grep -c Saved $L) && { for i in {1..300}; do [ $(grep -c Saved $L) -gt $n ] && break; sleep .1; done; pkill -f -- "-- $s all"; }; done; echo "PAUSED_LOW_BATTERY $p%"; exit; fi
  if ! pgrep -f 'Blender.app/Contents/MacOS/Blender' >/dev/null; then sleep 6; pgrep -f 'Blender.app/Contents/MacOS/Blender' >/dev/null || { [ $(grep -c DONE f2_progress.txt) -ge 2 ] || { echo RENDER_STOPPED; exit; }; }; fi
done; echo ALL_DONE; tail -5 f2_progress.txt
