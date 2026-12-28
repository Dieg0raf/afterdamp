# lists every outside asset the film's scripts really use, with its licence -> ../CREDITS.md. Also flags anything without a record
import re,glob,json,os
src=''.join(open(f).read() for f in glob.glob('ad_*.py')); obj=json.load(open('docs/credits_obj.json')); used_ph=set(); used_obj=set()
for n in os.listdir('assets/models'): 
    if f"'{n}'" in src: used_ph.add(n)
tx={n for n in os.listdir('assets/tex') if f"'{n}'" in src}; hd={n[:-4] for n in os.listdir('assets/hdri') if n[:-4]+"'" in src}
glbs={os.path.basename(p)[:-4] for p in glob.glob('dl/obj/glb/*.glb')}
for g in glbs:
    if re.search(rf"['(]{g}['),=]",src): used_obj.add(g)
sn=sorted(set(re.findall(r"(?:rec|bed|raw)\('(\d{4})'",src))|set(re.findall(r"\('(\d{4})',[\d.]+,-\d+\)",src)))
import subprocess
names=json.load(open('docs/snd_names.json')) if os.path.exists('docs/snd_names.json') else {}
av=sorted(set(re.findall(r"'((?:Fem|M)ale_Adult_\d\d|Wood_Male_01|Business_(?:Fem|M)ale_\d\d|Gardener_Male_01)'",src)))
miss=[g for g in used_obj if g not in obj]
L=['# AFTERDAMP: credits and licences','','Checked 26 December 2026. Every outside file the film uses is listed here with its licence.','','## Models that need a credit (CC BY 4.0, from Sketchfab via Objaverse)','','CC BY means free to use, also commercially, if the artist is named. Changes made: resized, recoloured, badges and number plates removed.','','| Used as | Title | Artist | Licence | Link |','| --- | --- | --- | --- | --- |']
for g in sorted(used_obj): o=obj.get(g,{}); L.append(f"| {g} | {o.get('title','?')} | {o.get('author','?')} | {o.get('licence','?')} | {o.get('url','?')} |")
L+=['','## Map','','Streets and buildings in the aerial shot: © OpenStreetMap contributors, Open Database License (ODbL). https://www.openstreetmap.org/copyright','','## Butterfly','',"Lange's metalmark: US Fish & Wildlife Service, Pacific Southwest Region. Public domain.",'','## People','',f'Microsoft Rocketbox avatars and motion clips, MIT licence. https://github.com/microsoft/Microsoft-Rocketbox','Avatars used: '+', '.join(av)+'.','','## Free of any condition (CC0), credited anyway','','- **Fire:** JangaFX EmberGen sample volumes (CC0).','- **Poly Haven (CC0), models:** '+', '.join(sorted(used_ph))+'.','- **Poly Haven (CC0), surfaces:** '+', '.join(sorted(tx))+'.','- **Poly Haven (CC0), skies:** '+', '.join(sorted(hd))+'.','- **Recorded sounds, BigSoundBank by Joseph Sardin (CC0):** '+', '.join(f"{i} {names.get(i,'')}".strip() for i in sn)+'. https://bigsoundbank.com','','## Made for this film','','All music, the low hits, drums and heartbeat are synthesised in `work/ad_audio.py`. The phone messages are blank bars. All signs, buildings, clothes, the mine, the river houses and the boat are built in code.','','## Software','','Blender (GPL), Python, NumPy, SciPy, OpenCV, FFmpeg. Text uses fonts that come with macOS (DIN Condensed, Avenir Next, Baskerville, Arial).','']
open('../CREDITS.md','w').write('\n'.join(L)); print('objects',sorted(used_obj),'\nMISSING RECORD',miss,'\nsounds',len(sn),sn,'\nmodels',len(used_ph),'tex',len(tx),'hdri',hd,'\nlicences',{obj[g]['licence'] for g in used_obj if g in obj})
