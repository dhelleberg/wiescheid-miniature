import bpy
s=bpy.context.scene
print('SETTINGS',s.camera.name, s.render.engine,s.cycles.device,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.frame_current,s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,s.render.filepath,s.render.image_settings.file_format,s.render.image_settings.color_depth, s.render.use_overwrite,s.cycles.samples,s.render.use_motion_blur)
print('CLOCK',[(k,v) for k,v in s.objects['00  |  WIESCHEID  •  Control'].items() if k in ['Train','Gliders','Cars','Auto cycle']])
