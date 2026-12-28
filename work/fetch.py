import json,sys,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'blender-scene-builder/1.0'}
def get(u):
    import time
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as e: err=e; time.sleep(1+k)
    raise err
def save(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u); open(p+'.part','wb').write(b); os.rename(p+'.part',p)
jobs=[]
def model(n,res='2k'):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    r=res if res in f['blend'] else sorted(f['blend'])[0]
    b=f['blend'][r]['blend']; d=f'assets/models/{n}/'
    out=[(b['url'],d+n+'.blend')]
    for rel,i in b.get('include',{}).items():
        assert '..' not in rel and not rel.startswith('/')
        out.append((i['url'],d+rel))
    return out
def hdri(n,res='4k'):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); return [(f['hdri'][res]['hdr']['url'],f'assets/hdri/{n}.hdr')]
def tex(n,res='2k'):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); o=[]
    for m in ('Diffuse','Rough','nor_gl','Displacement','AO','Metal'):
        if m in f and res in f[m]:
            k='jpg' if 'jpg' in f[m][res] else 'png'; o.append((f[m][res][k]['url'],f'assets/tex/{n}/{m}.{k}'))
    return o
kinds={'m':model,'h':hdri,'t':tex}
def plan(a):
    k,n=a.split(':'); 
    try: return kinds[k](n)
    except Exception as e: print('FAIL',a,e); return []
with ThreadPoolExecutor(12) as ex:
    fl=[x for l in ex.map(plan,sys.argv[1:]) for x in l]
    list(ex.map(lambda x:save(*x),fl))
print('ok',len(fl))
