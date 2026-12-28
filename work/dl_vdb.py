import re,sys,os,urllib.request
UA={'User-Agent':'Mozilla/5.0 (Macintosh) blender-scene-builder/1.0'}
s=open('docs/janga.html',errors='ignore').read()
for n in sys.argv[1:]:
    u=[x for x in re.findall(r'https://www\.mediafire\.com/file/[^"\s]+?\.(?:zip|rar)',s) if n in x][0]; o='dl/vdb/'+u.split('/')[-1]
    if os.path.exists(o): continue
    h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode(errors='ignore'); m=re.findall(r'https://download[^"\']+',h)
    if not m:
        import base64
        q=re.findall(r'data-scrambled-url="([^"]+)"',h); m=[base64.b64decode(q[0]).decode()] if q else []
    if not m: print('NOLINK',n,len(h)); continue
    r=urllib.request.urlopen(urllib.request.Request(m[0],headers=UA),timeout=120); print(n,r.headers.get('Content-Length'),r.headers.get('Content-Type'),flush=True)
    with open(o+'.p','wb') as f:
        while b:=r.read(1<<20): f.write(b)
    os.rename(o+'.p',o)
print('VDBDONE')
