# Rim on the sailplane canopy and thin identification strip on the outer wings
for m in sail:
 kit=Kit()
 for q in (-1,1):
  kit.bar('dash',(.13,.229*q,.328),(1.2,q*.328,.225),.015,6)
  kit.bar('dash',(1.2,.328*q,.225),(1.99,q*.121,.136),.015,6)
  kit.bar('dash',(-.332,4.2*q,.344),(-.39,7.53*q,.441),.01,6)
 bm=bmesh.new();bm.from_mesh(m);b=kit.make('Spanten')
 for mat in b.materials:
  if mat.name not in m.materials:m.materials.append(mat)
 for f in b.polygons:f.material_index=m.materials.find('dash')
 bm.from_mesh(b);bm.to_mesh(m);bm.free()
# Second nameplate on the long edge of the carved base.
def plinth(name,mat,x,y,z,depth,width,height,b):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for v in bm.verts:v.co.x*=depth;v.co.y*=width;v.co.z*=height
 me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(M[mat])
 o=obj(name,me,'Manufaktur');o.location=(x,y,z)
 mod=o.modifiers.new('Rundung','BEVEL');mod.width=b;mod.segments=4
plinth('Intarsie','ebony',500,620,-44,5,424,37,1.56)
plinth('Messingtafel','brass',502.8,620,-44,2.4,419,34,.76)
for y in [422,818]:
 for h in [-54,-34]:plinth('Stift','engraved',504.2,y,h,1,2.25,2.25,.42)
for text,width,H,font in [('WIESCHEID',186,-38.7,'Georgia Regular'),('HAUS GRAVEN     •     SEGELFLUGPLATZ     •     TURMSTRASSE',298,-53.7,'Gill Sans Regular')]:
 cu=bpy.data.curves.new(text,'FONT');cu.body=text;cu.font=bpy.data.fonts[font];cu.size=15;cu.space_character=1.31;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.18;cu.materials.append(M['engraved'])
 o=obj(text,cu,'Manufaktur');o.location=(504.2,620,H);o.rotation_euler=(pi/2,0,pi/2);bpy.context.view_layer.update();cu.size*=width/o.dimensions.x
wash=bpy.data.lights.new('Galerie','AREA');wash.shape='RECTANGLE';wash.size=515;wash.size_y=42;wash.color=(1,.76,.53)
night(wash,'energy','118000*(1-d)+12000')
point(obj('Reflex',wash,'Atelier'),(624,662,-12),(500,620,-45))
# Keep the head of the train visible as it reverses.
for ob in collections['Licht / Verkehr'].objects:
 if ob.name.startswith('Zuglicht'):
  direction=1 if ob.location.y>0 else -1
  ob.location.x=direction*9.58;ob.location.y=direction*49.45
  ob.rotation_euler=V((direction*.192,direction,-.13)).to_track_quat('-Z','Y').to_euler()
for o in sc.objects:
 if o.type=='CAMERA':o.data.clip_start=2.5
sc.cycles.preview_samples=6;sc.cycles.use_preview_denoising=True
sc.cycles.preview_denoising_start_sample=1
sc.render.use_persistent_data=True
sc.frame_set(1);sc.camera=wide
