# resumable download in parallel pieces: dl_par.py url out [pieces]
import sys,os,urllib.request,threading,time
u,o=sys.argv[1:3]; N=int(sys.argv[3]) if len(sys.argv)>3 else 8; H={'User-Agent':'Mozilla/5.0'}
def size():
    r=urllib.request.urlopen(urllib.request.Request(u,headers={**H,'Range':'bytes=0-0'}),timeout=60); return int(r.headers['Content-Range'].split('/')[1])
S=size(); B=64<<20; n=(S+B-1)//B; log=o+'.parts'; done=set(int(x) for x in open(log).read().split()) if os.path.exists(log) else set()
if not os.path.exists(o) or os.path.getsize(o)!=S: f=open(o,'wb'); f.truncate(S); f.close(); done=set()
todo=[i for i in range(n) if i not in done]; L=threading.Lock(); t0=time.time(); g=[0]
def work():
    while True:
        with L:
            if not todo: return
            i=todo.pop(0)
        a=i*B; b=min(S,a+B)-1
        for k in range(8):
            try:
                d=urllib.request.urlopen(urllib.request.Request(u,headers={**H,'Range':f'bytes={a}-{b}'}),timeout=60).read(); assert len(d)==b-a+1; break
            except Exception as e: time.sleep(2+k*2); d=None
        if d is None: print('FAILED piece',i,flush=True); return
        with L:
            with open(o,'r+b') as f: f.seek(a); f.write(d)
            with open(log,'a') as f: f.write(f'{i}\n')
            done.add(i); g[0]+=len(d)
            if len(done)%16==0: print(f'{len(done)}/{n} {g[0]/1e6/(time.time()-t0):.0f} MB/s',flush=True)
T=[threading.Thread(target=work) for _ in range(N)]; [t.start() for t in T]; [t.join() for t in T]
if len(done)==n: open(o+'.ok','w').close(); print('COMPLETE',S)
else: print('INCOMPLETE',len(done),n); sys.exit(1)
