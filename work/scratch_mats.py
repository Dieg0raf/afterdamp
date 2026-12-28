import sys; sys.path.insert(0,'.')
from ad_kit import *
for n in ('car80','car80b','car86','car88','car83','car10','wagon80','suvg'):
    T=template(n,CAR[n],0,yaw=CARYAW[n],drop=('badge','BADGE','Numberplate')); seen=set(); out=[]
    for me,_,nm,ms in T[0]:
        for m in ms:
            if m and m.name not in seen:
                seen.add(m.name); p=P(m) if m.use_nodes else None
                try: out.append(f"{m.name}[{'tex' if p.inputs['Base Color'].links else ','.join(f'{v:.2f}' for v in p.inputs['Base Color'].default_value[:3])} a{p.inputs['Alpha'].default_value:.2f}{'L' if p.inputs['Alpha'].links else ''} t{p.inputs['Transmission Weight'].default_value:.1f} m{p.inputs['Metallic'].default_value:.1f}]")
                except Exception as e: out.append(m.name+'?')
    print('CARM',n,' | '.join(out))
