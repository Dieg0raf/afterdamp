#!/bin/zsh
# full-quality render of version 2 (the opening, a1, has its own script: a1_make.sh). resumable: finished frames are skipped, so just run it again after any stop.
#   caffeinate -i ./render_v2.sh            all shots
#   caffeinate -i ./render_v2.sh a1 m9      only these
# battery: at LOW% it stops after the current frame, waits for HIGH% on the charger, then goes on by itself.
# graphics chip: before each shot it waits until no other program is using the chip heavily.
cd ${0:h}; LOW=${LOW:-15}; HIGH=${HIGH:-40}; BL=app/Blender.app/Contents/MacOS/Blender; export FRAMES=frames2; SZ=1920x804
mkdir -p logs frames2; [ -e logs/render_v2.pid ] && kill -0 $(cat logs/render_v2.pid) 2>/dev/null && { echo "already running"; exit 1; }; echo $$ > logs/render_v2.pid
J=("v_mine m8 64" "v_mine m9 64" "v_mine m5 64" "v_mine m6 64" "v_syc y1 64" "v_syc s7 64" "v_syc s8 64" "v_syc s9 64" "v_syc s10 64" "v_syc s11 64" "v_syc s12 64" "v_old r2 64" "v_old d3 64" "v_old d4 64" "v_old c5 64" "v_old c6 64" "v_old c8 64" "v_old c7 48" "v_now b2 64" "v_now b3 64" "v_now h3 64" "v_now h2 64" "v_now k6 64" "v_now k3 64" "v_now p2 64" "v_now k7 64" "v_syc k8 64")
bat(){ pmset -g batt | grep -oE '[0-9]+%' | head -1 | tr -d %; }
gpu(){ ioreg -rc IOAccelerator | grep -oE '"Device Utilization %"=[0-9]+' | head -1 | grep -oE '[0-9]+$'; }
busy(){ local t=0; for i in 1 2 3 4 5; do t=$((t+$(gpu))); sleep 2; done; [ $((t/5)) -gt 55 ]; }
note(){ echo "$(date '+%d %b %H:%M') $*" >> logs/progress2.txt; }
want(){ ./venv/bin/python -c "import v_edl as E;print(E.NEED['$1'])"; }
have(){ ls frames2/$1 2>/dev/null | grep -c png; }
rest(){ if [ $(bat) -le $LOW ]; then note "paused: battery $(bat)%"; until [ $(bat) -ge $HIGH ]; do sleep 60; done; note "resumed: battery $(bat)%"; fi; if busy; then note "waiting: another program is using the graphics chip"; while busy; do sleep 60; done; note "chip free"; fi; }
for j in $J; do a=(${=j}); s=$a[2]; [ $# -gt 0 ] && [[ ! " $* " == *" $s "* ]] && continue
  n=$(want $s); tries=0; mkdir -p frames2/$s
  while [ $(have $s) -lt $n ] && [ $tries -lt 4 ]; do rest
    before=$(have $s); t=$(date +%s); L=logs/v2_$s.log
    $BL -b --factory-startup -P ad_run.py -- $a[1] $s all spp$a[3] $SZ >> $L 2>&1 & p=$!; paused=0
    while kill -0 $p 2>/dev/null; do sleep 8
      if [ $(bat) -le $LOW ]; then k=$(grep -c Saved $L); for i in {1..1200}; do [ $(grep -c Saved $L) -gt $k ] && break; kill -0 $p 2>/dev/null || break; sleep .1; done; kill $p 2>/dev/null; paused=1; fi
    done; wait $p 2>/dev/null; after=$(have $s)
    note "$s $after/$n frames, $(( after>before ? ($(date +%s)-t)/(after-before) : 0 )) s each, battery $(bat)%"
    [ $paused -eq 0 ] && [ $after -eq $before ] && tries=$((tries+1))
  done
  [ $(have $s) -lt $n ] && note "PROBLEM: $s stopped short, see $L"
done; note "LIST FINISHED: $*"; echo LISTDONE
