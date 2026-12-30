import bpy,re,collections
s=bpy.context.scene
print('SETTINGS',s.render.engine,s.cycles.device,s.render.resolution_percentage,s.frame_start,s.frame_end,s.render.use_compositing,s.render.compositor_device,s.render.use_motion_blur,s.cycles.samples,s.cycles.max_bounces,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure, s.cycles.sample_clamp_direct, s.compositing_node_group,s.render.fps,s.render.fps_base,s.render.filepath)
print('OUTPUT',[(el.name,el.frame,el.camera and el.camera.name) for el in s.timeline_markers],s.use_preview_range,s.sync_mode)
for o in s.objects:
 if o.type=='CAMERA':print('CAM',o.name,o.data.lens,o.data.dof.use_dof,o.data.dof.aperture_fstop,o.data.dof.focus_distance)
print('ACTIONS',len(bpy.data.actions),len(bpy.data.scenes))
print('CTRL',dict(s.objects['00  |  WIESCHEID  •  Control'].items()))
seen=set();count=collections.Counter()
for typ in ['objects','lights','materials','cameras','worlds','scenes','node_groups','curves','meshes']:
 for ob in getattr(bpy.data,typ):
  for o in (ob,getattr(ob,'node_tree',None)):
   ad=getattr(o,'animation_data',None)
   if not ad:continue
   if ad.action:print('ACTION',typ,ob.name,ad.action.name)
   for f in ad.drivers:
    e=f.driver.expression
    if 'frame' in e:
     k=typ,f.data_path.split('.')[-1],len(f.keyframe_points)>0
     count[k]+=1
     if k not in seen or ob.name.startswith(('Regionalbahn / Wagen 1','D-7158')):
      print('DRIVER',typ,ob.name,f.data_path,e,len(f.keyframe_points),[(v.name,v.targets[0].data_path) for v in f.driver.variables]);seen.add(k)
print('COUNTS',count)
pref=bpy.context.preferences.addons['cycles'].preferences
print('DEVICES',pref.compute_device_type,[(d.name,d.type,d.use) for d in pref.devices])
print('METAL',[(d.name,d.use) for d in pref.get_devices_for_type('METAL')])
print('COMPOSITING',[(n.name,n.type) for n in s.compositing_node_group.nodes] if s.compositing_node_group else None)
print('SAMPLES',s.cycles.use_denoising,s.cycles.denoiser,s.cycles.use_adaptive_sampling,s.cycles.adaptive_threshold,s.cycles.use_light_tree,s.cycles.use_animated_seed)
