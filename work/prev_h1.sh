#!/bin/zsh
# waits for the main preview pass, then renders the new version of h1 over the old one
cd ${0:h}; while pgrep -f prevall.sh >/dev/null; do sleep 10; done
rm -f prev/h1/f_*.png
app/Blender.app/Contents/MacOS/Blender -b --factory-startup -P ad_run.py -- ad_now h1 every3 spp8 800x336 >> prev/log.txt 2>&1; echo "h1 $(ls prev/h1 | wc -l)"; echo H1DONE
