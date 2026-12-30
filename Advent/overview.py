import bpy,math,sys
from mathutils import Vector
s=bpy.context.scene
assert len(bpy.data.scenes)==1
for key in ('Burg • Bruchstein','Advent • Adventshof','Advent • Turmstraße 8'):
 ob=s.objects[key]
 assert not ob.hide_render and ob.visible_get()
name='20  •  Beide Orte'
a=math.radians(-82)
e=math.radians(38)
aim=Vector((-167,441,4))
dat=bpy.data.cameras.new(name)
cam=bpy.data.objects.new(name,dat)
bpy.data.collections['Atelier'].objects.link(cam)
cam.location=aim+1680*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
dat.lens=36*1680/1040
dat.clip_start=1
dat.clip_end=16000
dat.dof.use_dof=False
s.camera=cam
s.frame_set(302)
from bpy_extras.object_utils import world_to_camera_view
for pt in [(-395,784,5),(132,2,7)]:print('UV',list(world_to_camera_view(s,cam,Vector(pt))),flush=True)
s.name='Wiescheid • Haus Graven & Weihnachtshaus'
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  space=a.spaces.active;space.camera=cam;space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=11;space.region_3d.view_camera_offset=(.08,0)
t=bpy.data.texts['Wiescheid • START']
old=t.as_string().replace('The scene opens on camera 16 in automatic evening light.', 'Camera 16 shows the Weihnachtshaus in close-up.')
t.clear();t.write("""# Wiescheid • Haus Graven & Weihnachtshaus

Camera 20 (Beide Orte) shows both locations at dusk in this single scene.
Haus Graven is at lower left. The Weihnachtshaus is at upper right.
Use 05 for the castle, 13 for its courtyard and 19 for the Christmas courtyard.
All views share the same timeline and lighting controls.

"""+old)
