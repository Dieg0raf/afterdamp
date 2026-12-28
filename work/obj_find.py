# obj_find.py : build slim index of CC-BY / CC0 Objaverse models, then search. usage: obj_find.py "regex" [minfaces]
import json,gzip,glob,sys,os,re
from concurrent.futures import ProcessPoolExecutor
I='dl/obj/index.jsonl'
def one(f):
    o=[]
    for u,m in json.load(gzip.open(f)).items():
        if m.get('license') not in('by','cc0'): continue
        o.append((u,m.get('name','')[:80],m['license'],(m.get('user') or {}).get('displayName') or (m.get('user') or {}).get('username'),m.get('faceCount') or 0,m.get('likeCount') or 0,m.get('viewCount') or 0,[t.get('name') for t in m.get('tags',[])][:12],m.get('animationCount') or 0,((m.get('thumbnails') or {}).get('images') or [{}])[0].get('url')))
    return o
if __name__=='__main__':
    if not os.path.exists(I):
        with ProcessPoolExecutor(6) as ex, open(I+'.p','w') as w:
            for l in ex.map(one,sorted(glob.glob('dl/obj/meta/*.gz'))):
                for x in l: w.write(json.dumps(x)+'\n')
        os.rename(I+'.p',I)
    q=re.compile(sys.argv[1],re.I); mn=int(sys.argv[2]) if len(sys.argv)>2 else 0; L=[]
    for s in open(I):
        x=json.loads(s)
        if q.search(x[1]) and x[4]>=mn: L.append(x)
    L.sort(key=lambda x:-x[5]); 
    for x in L[:int(sys.argv[3]) if len(sys.argv)>3 else 25]: print(x[0],x[2],x[1][:50],'|',x[3],x[4],'likes',x[5])
