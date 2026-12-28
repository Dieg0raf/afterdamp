#!/bin/zsh
# STAGE 2: full-quality render of every shot. Start ONLY after Diego approves the stills.
#   caffeinate -i ./render_all.sh            all shots
#   caffeinate -i ./render_all.sh f1 m2      only these
# Resumable: finished frames are skipped, so run it again after any stop.
# Battery: at LOW% it stops after the current frame, waits until HIGH% on the charger, then goes on by itself.
cd ${0:h}; LOW=${LOW:-15}; HIGH=${HIGH:-45}; BL=app/Blender.app/Contents/MacOS/Blender
mkdir -p logs frames; [ -e logs/render_all.pid ] && kill -0 $(cat logs/render_all.pid) 2>/dev/null && { echo "already running"; exit 1; }; echo $$ > logs/render_all.pid
J=("ad_syc2 s1" "ad_syc2 s2" "ad_syc s3" "ad_syc2 s4" "ad_syc2 s5" "ad_syc2 s6" "ad_syc2 k4" "ad_syc2 f0" "ad_fall f1" "ad_mine m1" "ad_mine m2" "ad_mine m3" "ad_mine m4" "ad_china c1" "ad_china c3" "ad_china c4" "ad_now a1" "ad_now b1" "ad_now h1" "ad_now h2" "ad_now p1" "ad_school k1" "ad_school k2" "ad_school k3" "ad_school k5" "ad_river d1" "ad_river d2" "ad_river r1" "ad_syc2 y1" "ad_syc2 y2")
bat(){ pmset -g batt | grep -oE '[0-9]+%' | head -1 | tr -d %; }
note(){ echo "$(date '+%d %b %H:%M') $*" >> logs/progress.txt; ./progress.sh; }
want(){ ./venv/bin/python -c "import ad_edl as E;print(E.NEED['$1'])"; }
for j in $J; do a=(${=j}); s=$a[2]; [ $# -gt 0 ] && [[ ! " $* " == *" $s "* ]] && continue
  n=$(want $s); tries=0; mkdir -p frames/$s
  while [ $(ls frames/$s | grep -c png) -lt $n ] && [ $tries -lt 4 ]; do
    if [ $(bat) -le $LOW ]; then note "paused: battery $(bat)%"; until [ $(bat) -ge $HIGH ]; do sleep 60; done; note "resumed: battery $(bat)%"; fi
    before=$(ls frames/$s | grep -c png); t=$(date +%s); L=logs/$s.log
    $BL -b --factory-startup -P ad_run.py -- $a[1] $s all >> $L 2>&1 & p=$!; paused=0
    while kill -0 $p 2>/dev/null; do sleep 8
      if [ $(bat) -le $LOW ]; then k=$(grep -c Saved $L); for i in {1..600}; do [ $(grep -c Saved $L) -gt $k ] && break; kill -0 $p 2>/dev/null || break; sleep .1; done; kill $p 2>/dev/null; paused=1; fi
    done; wait $p 2>/dev/null; after=$(ls frames/$s | grep -c png)
    note "$s $after/$n frames, $(( after>before ? ($(date +%s)-t)/(after-before) : 0 )) s each, battery $(bat)%"
    [ $paused -eq 0 ] && [ $after -eq $before ] && tries=$((tries+1))
  done
  [ $(ls frames/$s | grep -c png) -lt $n ] && note "PROBLEM: $s stopped short, see $L"
done; note "ALL SHOTS FINISHED"; rm -f logs/render_all.pid
