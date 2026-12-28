#!/bin/zsh
# same frame at rising quality: how long, and does it show
cd ${0:h}; BL=app/Blender.app/Contents/MacOS/Blender; : > logs/qtest.txt
for j in "v_syc s7 80" "v_old c6 80"; do a=(${=j})
  for q in "26 1440x604" "90 1440x604" "50 1920x804" "200 1920x804"; do b=(${=q}); $BL -b --factory-startup -P ad_run.py -- $a[1] $a[2] $a[3] spp$b[1] $b[2] tagq$b[1]_${b[2]%x*} 2>&1 | grep FRAME | sed "s/^/$b[1] $b[2] /" >> logs/qtest.txt; done
done; echo done >> logs/qtest.txt
