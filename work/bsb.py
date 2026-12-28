# BigSoundBank (CC0): python3 bsb.py find TERM...   |   get ID...
import sys,re,html,urllib.request,urllib.parse,os,json
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'Mozilla/5.0 (sound-library-search)'}
def rd(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def find(q):
    t=rd('https://bigsoundbank.com/search?q='+urllib.parse.quote(q)).decode('utf8','ignore'); o={}
    for m in re.finditer(r"href='/([^']*?)-s(\d{4})\.html'",t): o[m.group(2)]=m.group(1)
    return q,o
def get(i):
    p=[u for u in(f'https://bigsoundbank.com/UPLOAD/ogg/{i}.ogg',f'https://bigsoundbank.com/UPLOAD/mp3/{i}.mp3')]
    for u in p:
        f=f'dl/snd/{i}.{u[-3:]}'
        if os.path.exists(f): return i,f
        try: b=rd(u); open(f,'wb').write(b); return i,f,len(b)
        except Exception as e: er=e
    return i,'FAIL',er
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex:
        if sys.argv[1]=='find':
            for q,o in ex.map(find,sys.argv[2:]): print('##',q); print('  ',', '.join(f'{k} {v}' for k,v in list(o.items())[:22]))
        else: [print(*r) for r in ex.map(get,sys.argv[2:])]
