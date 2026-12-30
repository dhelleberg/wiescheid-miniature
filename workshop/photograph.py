import bpy,sys,os
s=bpy.context.scene
shot,filename,width,height,samples=sys.argv[sys.argv.index('--')+1:]
if s.timeline_markers:s.frame_set([1,50,100,150][int(shot)-1])
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(shot))
s.render.resolution_x=int(width);s.render.resolution_y=int(height);s.cycles.samples=int(samples)
s.render.filepath=os.path.abspath(filename+'.png')
prefs=bpy.context.preferences.addons['cycles'].preferences
devices=prefs.get_devices_for_type('METAL')
if any(d.type=='METAL' for d in devices):
 prefs.compute_device_type='METAL'
 for d in devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
print('Device',s.cycles.device,flush=True)
bpy.ops.render.render(write_still=True)
