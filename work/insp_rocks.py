import bpy,sys
for n in ('namaqualand_rocks_01','coast_rocks_01','rock_07'):
    with bpy.data.libraries.load(f'assets/models/{n}/{n}.blend') as (a,b): b.objects=a.objects
    for o in b.objects:
        if o and o.type=='MESH': print('ROCK',n,o.name,len(o.data.polygons),[round(v,2) for v in o.dimensions],[m.name for m in o.data.materials if m])
