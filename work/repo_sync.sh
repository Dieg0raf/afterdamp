#!/bin/zsh
# repo_sync.sh : copies what the next run needs (code, notes, small data, narration takes, a few stills) into ~/Movies/github/afterdamp, the public repo Dieg0raf/afterdamp.
# it only copies. commit and push from that folder, and only when Diego asks. too big for the repo, stays on the Mac: frames, downloads, Blender, venvs
cd ${0:h}/..; R=~/Movies/github/afterdamp; mkdir -p $R/work/{tts/vo,docs,cache/used} $R/stills
c(){ rsync -a "$@"; }
c BRIEF.md STORY.md NARRATION.md RESUME.md HANDOFF.md CREDITS.md $R/
c work/*.py work/*.sh $R/work/; c work/tts/*.py $R/work/tts/; c work/tts/vo/ $R/work/tts/vo/
c work/docs/{FACTS.md,credits_obj.json,snd_names.json,ph_models.json,ph_tex.json,ph_hdri.json,src_1882.txt} $R/work/docs/
c work/cache/{drop_0.npz,drop_1.npz,a1_cam.json,roads.npy,bld.npy,sign0.png,sign1.png,cc_names.txt} work/cache/round* work/cache/set6_key.json $R/work/cache/; c work/cache/used/ $R/work/cache/used/
c stills/{set4_fixed,new_shots}.jpg $R/stills/
du -sh $R; find $R -type f -not -path '*/.git/*' -size +20M
