#!/bin/zsh
# three full-quality frames in a row from every shot: real seconds per frame, and a full-quality look at each shot
cd ${0:h}; while pgrep -f 'prevall.sh|prev_h1.sh' >/dev/null; do sleep 5; done; : > logs/timing.txt; pmset -g batt | tail -1 | tee -a logs/timing.txt; T0=$(date +%s)
J=("ad_now a1 80" "ad_syc2 s1 70" "ad_syc2 s2 40" "ad_syc s3 40" "ad_syc2 s4 24" "ad_syc2 s5 60" "ad_syc2 s6 80" "ad_school k1 70" "ad_school k2 40" "ad_school k3 80" "ad_syc2 k4 36" "ad_school k5 80" "ad_syc2 f0 30" "ad_fall f1 50" "ad_now p1 70" "ad_now h1 50" "ad_now h2 70" "ad_now b1 100" "ad_mine m1 40" "ad_mine m2 60" "ad_mine m3 80" "ad_mine m4 40" "ad_china c1 60" "ad_china c3 60" "ad_china c4 30" "ad_river d1 60" "ad_river d2 40" "ad_river r1 110" "ad_syc2 y1 100" "ad_syc2 y2 50")
for j in $J; do a=(${=j}); f=$a[3]; app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- $a[1] $a[2] tagT $f $((f+1)) $((f+2)) 2>&1 | grep -E '^(BUILT|FRAME)|Error' | tee -a logs/timing.txt; done
echo "elapsed $(( $(date +%s)-T0 ))"; pmset -g batt | tail -1 | tee -a logs/timing.txt; echo TIMINGDONE
