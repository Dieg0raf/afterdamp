#!/bin/zsh
# quick low-quality frames for the rough cut. Resumable. Waits below 12% battery.
cd ${0:h}; BL=app/Blender.app/Contents/MacOS/Blender
low(){ p=$(pmset -g batt | grep -o '[0-9]*%' | tr -d %); pmset -g batt | grep -q "AC Power" && [ $p -gt 8 ] && return 1; [ $p -lt 12 ]; }
J=("ad_now a1" "ad_syc2 s1" "ad_syc2 s2" "ad_syc s3 1" "ad_syc2 s4" "ad_syc2 s5" "ad_syc2 s6" "ad_school k1" "ad_school k2" "ad_school k3" "ad_syc2 k4 2" "ad_school k5 2" "ad_syc2 f0 2" "ad_fall f1" "ad_now p1" "ad_now h1" "ad_now h2" "ad_now b1" "ad_mine m1" "ad_mine m2" "ad_mine m3" "ad_mine m4" "ad_china c1" "ad_china c3" "ad_china c4" "ad_river d1" "ad_river d2" "ad_river r1" "ad_syc2 y1" "ad_syc2 y2")
for j in $J; do a=(${=j}); while low; do sleep 120; done; t=$(date +%s); mkdir -p prev/$a[2]; $BL -b --factory-startup -P ad_run.py -- $a[1] $a[2] every${a[3]:-3} spp8 800x336 >> prev/log.txt 2>&1; echo "$a[2] $(ls prev/$a[2] | wc -l) $(( $(date +%s)-t ))s"; done; echo ALLDONE
