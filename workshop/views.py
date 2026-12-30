import bpy
sc=bpy.context.scene
print(sc.name,bpy.data.is_dirty)
if sc.name.startswith('Wiescheid'):
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   s=a.spaces.active
   s.shading.show_shadows=False
   s.shading.color_type='TEXTURE'
   s.shading.studio_light='paint.sl'
   s.shading.cavity_type='SCREEN'
   s.shading.curvature_valley_factor=.45
   s.shading.curvature_ridge_factor=.35
   s.region_3d.view_camera_zoom=24
   s.clip_start=1.5
   s.clip_end=8500
   a.tag_redraw()
 cams=sorted((o for o in sc.objects if o.type=='CAMERA'),key=lambda o:o.name)
 for frame,cam in zip([1,50,100,150],cams):
  cam.data.clip_start=12
  if not sc.timeline_markers.get(cam.name):
   m=sc.timeline_markers.new(cam.name,frame=frame);m.camera=cam
 sc.frame_end=190
 sc.frame_set(1)
 print(sc.camera.name,len(sc.timeline_markers))
import bpy,math,mathutils
sc=bpy.context.scene
if sc.name.startswith('Wiescheid'):
 o=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith('04'))
 aim=mathutils.Vector((44,9,5.6));a,b=math.radians(6),math.radians(32)
 o.location=aim+mathutils.Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*122
 o.rotation_euler=(aim-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.dof.aperture_fstop=.055
 sc.frame_set(100)
 print(sc.camera.name,sc.frame_current)

import bpy,mathutils
sc=bpy.context.scene
if sc.name.startswith('Wiescheid') and abs(sc.objects['Pfosten'].location.x-41.8)<.01:
 ground=sc.objects['Geobasis NRW • DGM1 & DOP'].data.vertices[353*981+530].co.z
 for k in ['Pfosten','Rahmen','Emaille','Turmstraße • Straßenschild']:
  o=sc.objects[k]
  o.location+=mathutils.Vector((-1.8,7.15,ground-3.47))
  if k!='Pfosten':
   o.scale*=1.24
   if k.startswith('Turmstraße'):o.location.y-=.03
 sc.frame_set(150)
 print('Street blade relocated',ground)

sc.frame_set(1)
bpy.data.texts.new('Wiescheid • README').write((root.parent/'README.md').read_text())

