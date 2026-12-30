import bpy,math,mathutils,sys
from pathlib import Path
from mathutils import Vector
from math import *
root=Path(__file__).resolve().parent
sc=bpy.context.scene
ctrl=sc.objects['00  |  WIESCHEID  •  Control']
def night(data,power):
 if data.animation_data:data.animation_data_clear()
 d=data.driver_add('energy').driver;d.type='SCRIPTED'
 for n,key in [('d','Dusk'),('v','Landmarks')]:
  var=d.variables.new();var.name=n;var.type='SINGLE_PROP';var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]'
 d.expression=str(power)+'*d*d*v'
angle=radians(-33);c,s=cos(angle),sin(angle)
def world(x,y,z):return Vector((-395+c*x-s*y,784+s*x+c*y,z))
terrain=sc.objects['Geobasis NRW • DGM1 & DOP'].data
for X in range(-421,-357):
 for Y in range(785,828):
  U=(X+395)*c+(Y-784)*s;W=-(X+395)*s+(Y-784)*c
  if -15.62<U<2.8 and 19.7<W<25:
   p=terrain.vertices[(1600-Y)*1801+1080+X]
   if abs(p.co.x-X)<.01 and abs(p.co.y-Y)<.01:p.co.z=min(-2.77,p.co.z)
terrain.update()
wash=bpy.data.lights['Burg • Strahler'].copy();wash.name='Graven • Sandstein'
wash.color=(1,.653,.41);wash.spot_size=radians(83);wash.spot_blend=.9;wash.shadow_soft_size=.59;night(wash,2550)
for i,o in enumerate(sorted((o for o in sc.objects if o.name.startswith('Burglicht')),key=lambda o:o.name)):
 a,b,X,Y=[(-23,-26.7,-23,-20),(-15,-25.1,-15,-18.5),(-6,-25.1,-6,-18.5),(4,-25.1,4,-18.5),(14,-25.1,14,-18.5),(22,-26.6,22,-20),(29,-7,23,-7),(29,7,23,7),(-30,-7,-24,-7),(-30,6,-24,6)][i]
 o.data=wash;o.location=world(a,b,-3.17);o.rotation_euler=(world(X,Y,.59)-o.location).to_track_quat('-Z','Y').to_euler()
ld=bpy.data.lights.new('Burg • Abendhimmel','AREA');ld.shape='DISK';ld.size=46;ld.color=(.41,.56,1);night(ld,6200)
o=bpy.data.objects.new('Burg • Abendhimmel',ld);bpy.data.collections['Licht / Burg'].objects.link(o);o.location=world(1,0,38)
sc.camera=sc.objects['13  •  Burghof']
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.camera=sc.camera;space.region_3d.view_camera_zoom=13
sc.frame_set(1004)
text=bpy.data.texts['Wiescheid • START']
old=text.as_string();text.clear()
text.write("""# Haus Graven   /   photographic study

Camera 05 frames the whole castle. Camera 13 looks into the courtyard, 14 shows the passage and 15 looks across the moat. Use Landmarks for the lighting on the stone walls. The earlier castle and courtyard objects remain hidden for reference.

The revised castle follows the local survey and aerial view. The window layout, roof intersections, ironwork, heraldic motifs, planting and café arrangement are miniature interpretations. Photographic and architectural references include the following.

https://www.kuladig.de/Objektansicht/KLD-245810
https://www.neanderland.de/gastro/burgcafe-wasserburg-haus-graven
https://www.ms-visucom.de/cgi-bin/ebidat.pl?id=4245

"""+old.replace('Wiescheid-Gravenberg.blend','Wiescheid-Haus-Graven.blend').replace('The file opens on camera 12 at frame 1004','Camera 12 shows the southern extension at frame 1004'))
for f in [1,577,1004]:
 sc.frame_set(f);print('frame',f,wash.energy,ld.energy)
 assert (wash.energy>2000)==(f==577)
assert len([o for o in sc.objects if o.type=='CAMERA'])==15
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
bpy.ops.wm.save_as_mainfile(filepath=str(root.parent/'Wiescheid-Haus-Graven.blend'),compress=True,relative_remap=False)
