#!/bin/zsh
# after the boom cards and the simulation are both done, pre-render the big fire
cd ${0:h}; until grep -q PREALL logs/pre_all.log 2>/dev/null && grep -q SIMDONE logs/sim.log; do sleep 3; done
app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P pre_fire.py -- big 30 150 > logs/pre_big.log 2>&1; echo BIGDONE
