#!/bin/zsh
# f2_still.sh file.py "shot f f" ... : one GPU job at a time
cd ${0:h}; p=$1; shift; for j in "$@"; do app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $p -- ${=j} 2>&1 | grep -E 'BUILT|FRAME|NOTE|Error|error|Traceback|line [0-9]+' | grep -v Draco | cut -c1-400; done
