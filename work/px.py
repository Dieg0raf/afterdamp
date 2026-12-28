s=open('ad_kit.py').read()
a=s.index("    if n>1: im.source='SEQUENCE'; u=i.image_user; u.frame_duration=b-a+1"); b=s.index("    s=nd(t,'SeparateXYZ',[uv]); x=q.sub(1.,s.outputs[0]) if flip")
s=s[:a]+"""    if n>1: # show card frame a + (f0-a + f*slow) mod length: never runs past the last card on disk
        im.source='SEQUENCE'; u=i.image_user; u.frame_duration=100000; u.frame_start=1; u.use_cyclic=False; u.use_auto_refresh=True; L_=b-a+1
        for f in range(1,n+1): u.frame_offset=int(a+int(f0-a+(f-1)*slow)%L_-f); u.keyframe_insert('frame_offset',frame=f)
        an=t.animation_data.action if t.animation_data else None
        if an:
            for l in an.layers:
                for st_ in l.strips:
                    for cb in st_.channelbags:
                        for fc in cb.fcurves: [setattr(k,'interpolation','CONSTANT') for k in fc.keyframe_points]
"""+s[b:]
s=s.replace("sx=1.,flip=False,lean=0.):","sx=1.,flip=False,lean=0.,slow=None):").replace("slow=min(1.,max(.4,(2.4/h)**.5)))]","slow=slow or min(1.,max(.4,(2.4/h)**.5)))]")
open('ad_kit.py','w').write(s)
s=open('ad_river.py').read()
s=s.replace(".50,40,n,C,st=3.6,hot=.62,sx=.8)",".50,22,n,C,st=3.6,hot=.62,sx=.8,slow=.76)").replace(".36,90,n,C,st=3.,hot=.6,sx=.8,flip=True)",".36,60,n,C,st=3.,hot=.6,sx=.8,flip=True,slow=.6)")
open('ad_river.py','w').write(s)
