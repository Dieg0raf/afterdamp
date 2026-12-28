#!/bin/zsh
# a1_make.sh : the opening. 1) Blender draws the fence and dry grass into frames_fg/a1  2) v_city.py puts the real city lights behind it, into frames2/a1. resumable
cd ${0:h}; P=$(pgrep -f "Blender.*all spp" | tail -1); [ -n "$P" ] && kill -STOP $P; trap '[ -n "$P" ] && kill -CONT $P' EXIT; mkdir -p frames_fg/a1
FRAMES=frames_fg app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- v_now a1 all spp64 1920x804 > logs/v2_a1fg.log 2>&1; ls frames_fg/a1 | wc -l
nice -n 5 ./venv/bin/python v_city.py frames2/a1 frames_fg/a1 1 186
