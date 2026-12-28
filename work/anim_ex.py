# extract Rocketbox motion to numpy: world bone rotations + pelvis path, per frame
import sys; sys.path.insert(0,'.')
from f2_kit import *
import glob
common.init(1,64,64); S=common.S
for f in sorted(glob.glob('dl/rb/Animations/*/*.fbx')):
    n=f.split('/')[-1][:-8]; out=f'cache/anim/{n}.npz'
    if os.path.exists(out): continue
    b=set(bpy.data.objects); a=set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=f,use_anim=True); b=[o for o in bpy.data.objects if o not in b]; a=[x for x in bpy.data.actions if x not in a]
    ar=[x for x in b if x.type=='ARMATURE'][0]; f0=int(min(x.frame_range[0] for x in a)); f1=int(max(x.frame_range[1] for x in a)); N=[q.name for q in ar.data.bones]; Rw=[];P0=[];Hd=[]
    for k in range(f0,f1+1):
        S.frame_set(k); W=ar.matrix_world; Rw.append([(W@ar.pose.bones[q].matrix).to_3x3().normalized() for q in N]); Hd.append([(W@ar.pose.bones[q].matrix).translation for q in N])
    np.savez(out,names=N,R=np.array(Rw,np.float32),H=np.array(Hd,np.float32),fps=S.render.fps); h=np.array(Hd); i=N.index('Bip01 Pelvis'); print('ANIM',n,f1-f0+1,S.render.fps,'pelvis z',h[:,i,2].min().round(2),h[:,i,2].max().round(2),'travel',(h[-1,i]-h[0,i]).round(2),'path',np.abs(np.diff(h[:,i],axis=0)).sum(0).round(2),len(N))
    for x in b: bpy.data.objects.remove(x)
    for x in a: bpy.data.actions.remove(x)
