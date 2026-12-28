import json,re,glob,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
ids=[os.path.basename(p)[:4] for p in glob.glob('dl/snd/*.*')]; UA={'User-Agent':'Mozilla/5.0 (sound-library-search)'}
def f(i): t=urllib.request.urlopen(urllib.request.Request(f'https://bigsoundbank.com/sound-s{i}.html',headers=UA),timeout=40).read().decode('utf8','ignore'); n=re.search(r'<title>(.*?)</title>',t,re.S); return i,(n.group(1).split('|')[0].split(' - ')[0].strip() if n else ''),'CC0 (public domain)' in t
with ThreadPoolExecutor(4) as ex: r=list(ex.map(f,ids))
json.dump({i:n for i,n,_ in r},open('docs/snd_names.json','w'),indent=0); print([x for x in r if not x[2]],r[:60])
