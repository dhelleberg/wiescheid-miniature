from pathlib import Path
import bpy
p=Path(__file__).parent
s=bpy.data.scenes['01  Cycles  |  Cinema']
bpy.context.window.scene=s
c=s.cycles
r=s.render
v=s.view_layers[0]
print('ON DISK',r.use_motion_blur,v.use_motion_blur,v.use_pass_vector,v.use_pass_z,v.cycles.denoising_store_passes, v.cycles.denoising_store_motion_passes, c.samples,c.use_denoising,c.denoiser,r.frame_map_old,r.frame_map_new,r.filepath,s.frame_start,s.frame_end,flush=True)
r.resolution_percentage=15
r.use_persistent_data=True
c.device='CPU'
c.samples=2
c.use_adaptive_sampling=False
v.use_pass_vector=True
v.use_pass_z=True
v.cycles.denoising_store_passes=True
v.cycles.denoising_store_motion_passes=True
for blur in (False,True):
 r.use_motion_blur=blur
 s.frame_set(351)
 r.filepath=str(p/f'probe-vector-{blur}.exr')
 bpy.ops.render.render(write_still=True,scene=s.name)
 print('TEST',blur,r.filepath,flush=True)
