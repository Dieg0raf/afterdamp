# fetch Rocketbox files (MIT licence): python3 dl_rb.py png | anim | av NAME...
import json,sys,os,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
t=json.load(open('docs/rb_tree.json'))['tree']; UA={'User-Agent':'blender-scene-builder/1.0'}
def get(p):
    o='dl/rb/'+p.replace('Assets/','')
    if os.path.exists(o): return 0
    os.makedirs(os.path.dirname(o),exist_ok=True)
    for k in range(4):
        try: b=urllib.request.urlopen(urllib.request.Request('https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'+urllib.parse.quote(p),headers=UA),timeout=120).read(); break
        except Exception as e: err=e
    else: print('FAIL',p,err); return 0
    open(o+'.p','wb').write(b); os.rename(o+'.p',o); return len(b)
k=sys.argv[1]; P=[x['path'] for x in t if x['type']=='blob' and x['path'].startswith('Assets/')]
if k=='png': L=[p for p in P if '/Avatars/' in p and 'Children' not in p and p.endswith('.png')]
elif k=='anim': L=[p for p in P if '/Animations/' in p and any(p.endswith(f'/{a}.max.fbx') for a in sys.argv[2:])]; L=[p for p in L if 'motextr_xyz' not in p]
else: L=[p for p in P if any(f'/{a}/' in p for a in sys.argv[2:]) and not p.endswith('_facial.fbx')]
with ThreadPoolExecutor(12) as ex: print(len(L),sum(ex.map(get,L))//1000000,'MB')
