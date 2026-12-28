import sys; sys.path.insert(0,'.')
import v_mine; from v_kit import *
v_mine.build('m9',4,(480,200)); S=common.S; S.frame_set(50); w=[o for o in bpy.data.objects if o.name.startswith('wick')][0]
print('WICK',w.matrix_world.translation[:],w.scale[:],w.dimensions[:],w.hide_render,len(w.data.vertices),w.data.materials[0].name)
t=w.data.materials[0].node_tree; print('ST',t.nodes['st'].outputs[0].default_value,[ (l.from_node.name,l.to_node.name,l.to_socket.name) for l in t.links])
S.render.resolution_x=1440; S.render.resolution_y=604; S.render.use_border=True; S.render.use_crop_to_border=True; S.render.border_min_x=.82; S.render.border_max_x=1.; S.render.border_min_y=.1; S.render.border_max_y=.75; S.cycles.samples=32
G=[o for o in bpy.data.objects if 'glass' in o.name.lower()]; print('GL',[g.name for g in G],[p.name for p in w.parent.children])
for i,(g,vw) in enumerate(((False,True),(True,True))):
    for o in G: o.hide_render=g
    if i==1:
        for o in bpy.data.objects:
            if o.type=='VOLUME' or 'vol' in o.name.lower(): print('VOL',o.name); o.hide_render=True
    S.render.filepath=f'/tmp/w{i}.png'; bpy.ops.render.render(write_still=True)
