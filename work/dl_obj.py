# fetch Objaverse models by id prefix and log the credit. dl_obj.py name:idprefix ...
import json,gzip,os,sys,subprocess
P=json.load(gzip.open('dl/obj/paths.json.gz')); want=dict(a.split(':')[::-1] for a in sys.argv[1:]); C=json.load(open('docs/credits_obj.json')) if os.path.exists('docs/credits_obj.json') else {}; cfg=''
for s in open('dl/obj/index.jsonl'):
    u=s[2:34]
    for w,n in want.items():
        if u.startswith(w):
            x=json.loads(s); C[n]=dict(id=x[0],title=x[1],licence={'by':'CC BY 4.0','cc0':'CC0'}[x[2]],author=x[3],url='https://sketchfab.com/3d-models/'+x[0]); o=f'dl/obj/glb/{n}.glb'
            if not os.path.exists(o): cfg+=f'url="https://huggingface.co/datasets/allenai/objaverse/resolve/main/{P[x[0]]}"\noutput="{o}"\n'
json.dump(C,open('docs/credits_obj.json','w'),indent=1)
if cfg: open('dl/obj/c.txt','w').write(cfg); subprocess.run(['curl','-sfLZ','--parallel-max','12','-A','blender-scene-builder/1.0','-K','dl/obj/c.txt'])
for n in want.values(): print(n,os.path.getsize(f'dl/obj/glb/{n}.glb')//1000 if os.path.exists(f'dl/obj/glb/{n}.glb') else 'MISSING',end=' | ')
