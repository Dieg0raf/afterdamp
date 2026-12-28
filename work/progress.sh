#!/bin/zsh
# writes the render table into ../RESUME.md between the two markers
cd ${0:h}; ./venv/bin/python - <<'P'
import os,ad_edl as E,re
n=E.NEED
d={s:len([p for p in os.listdir(f'frames/{s}') if p.endswith('png')]) if os.path.isdir(f'frames/{s}') else 0 for s in n}
last=open('logs/progress.txt').read().splitlines()[-6:] if os.path.exists('logs/progress.txt') else []
t=f"Finished frames: **{sum(min(d[s],n[s]) for s in n)} of {sum(n.values())}**\n\n"+' · '.join(f'{s} {d[s]}/{n[s]}' for s in n)+('\n\nLast lines:\n\n'+'\n'.join('    '+l for l in last) if last else '')
p='../RESUME.md'; s=open(p).read(); a,b='<!--render-->','<!--/render-->'
s=re.sub(re.escape(a)+'.*?'+re.escape(b),lambda m:a+'\n'+t+'\n'+b,s,flags=re.S) if a in s else s.rstrip()+f'\n\n## Full render\n\n{a}\n{t}\n{b}\n'
open(p,'w').write(s)
P
