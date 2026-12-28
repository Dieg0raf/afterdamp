import sys,glob,json,os,torch,soundfile as sf
D=sys.argv[1]; p=torch.hub.load('tarepan/SpeechMOS:v1.2.0','utmos22_strong',trust_repo=True); O=json.load(open(D+'/mos.json')) if os.path.exists(D+'/mos.json') else {}
for f in sorted(glob.glob(D+'/n*_*.wav')):
    k=os.path.basename(f)[:-4]
    if k in O: continue
    x,sr=sf.read(f,dtype='float32'); O[k]=round(float(p(torch.from_numpy(x)[None],sr)),2)
json.dump(O,open(D+'/mos.json','w'))
for i in range(1,20): print(f'n{i}',[O[k] for k in sorted(O) if k.startswith(f'n{i}_')])
