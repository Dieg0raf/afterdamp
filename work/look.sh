#!/bin/zsh
# look.sh out.jpg shot:frame ... : grade frames from $PREV (default prev3) and put them on one sheet
cd ${0:h}; o=$1; shift; mkdir -p cache/look; L=()
for x in $@; do s=${x%:*}; f=$(printf %04d ${x#*:}); k=$(./venv/bin/python -c "import v_edl as E;print(next(e[6] for e in E.EDL if e[1]=='$s'))"); ./venv/bin/python ad_grade.py $k ${PREV:-prev3}/$s/f_$f.png cache/look/${s}_$f.png >/dev/null; L+=(cache/look/${s}_$f.png); done
./venv/bin/python cs.py $o $L
