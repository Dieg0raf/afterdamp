#!/bin/zsh
# f2_final.sh "file shot spp" ... resumable, one GPU job at a time
cd ${0:h}
for j in "$@"; do a=(${=j}); t=$SECONDS
  app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $a[1].py -- $a[2] all $a[3] > logs/f2_$a[2].log 2>&1
  echo "$a[2] frames=$(ls frames/$a[2] | wc -l | tr -d ' ') secs=$((SECONDS-t)) err=$(grep -cE 'Error|Traceback' logs/f2_$a[2].log)" >> f2_progress.txt
done; echo DONE >> f2_progress.txt
