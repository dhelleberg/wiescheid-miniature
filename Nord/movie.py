import os,bpy,sys,time
from pathlib import Path
from math import *
from mathutils import Vector
sc=bpy.context.scene
sc.render.resolution_x=832;sc.render.resolution_y=468;sc.render.resolution_percentage=100
sc.cycles.samples=3;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.cycles.use_denoising=True
sc.render.fps=24
sc.render.use_motion_blur=False
sc.cycles.use_animated_seed=False
sc.render.use_compositing=False
for o in sc.objects:
 if o.type=='CAMERA':o.data.dof.aperture_fstop*=1.24
seq=[('02',1,52),('07',21,60),('05',251,40),('08',546,64)]
stop=int(sys.argv[-1]);count=0
for camera,start,n in seq:
 sc.camera=next(ob for ob in sc.objects if ob.type=='CAMERA' and ob.name.startswith(camera))
 co=sc.camera.location.copy()
 for i in range(n):
  count+=1
  if count>stop:break
  path=Path('sequence/%04d.png'%count).absolute()
  if path.exists():continue
  t=time.monotonic()
  sc.frame_set(start+i)
  if camera=='05':
   a=radians(-8+i*.4);v=Vector((-396,784,1))
   sc.camera.location=v+Vector((sin(a)*.7547,-cos(a)*.7547,.656))*302
   sc.camera.rotation_euler=(v-sc.camera.location).to_track_quat('-Z','Y').to_euler()
  if camera=='02':sc.camera.location=co+Vector((i*.075,0,-.02*i))
  if camera=='07':sc.camera.data.lens=107+.19*i
  sc.render.filepath=str(path)
  bpy.ops.render.render(write_still=True)
  print('Exposure',count,time.monotonic()-t,flush=True)
