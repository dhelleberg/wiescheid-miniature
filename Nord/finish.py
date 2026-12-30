burg=cam('05  •  Haus Graven',(-396,784,1),-5,41,302,119,.017)
field=cam('06  •  Segelflugplatz',(-422,1200,22),-18,38,2430,1260,.008)
for c in [wide,close,track,corner,burg,field]:c.data.clip_start=6
sc.frame_start=1;sc.frame_end=1152;sc.render.fps=24
sc.sync_mode='FRAME_DROP'
sc.camera=wide
bpy.context.view_layer.objects.active=ctrl;ctrl.select_set(True)
for a in bpy.context.screen.areas:
 if a.type=='PROPERTIES':a.spaces.active.context='OBJECT'
sc.frame_set(1)
print('Ready',len(sc.objects),ctrl['Dusk'],flush=True)
