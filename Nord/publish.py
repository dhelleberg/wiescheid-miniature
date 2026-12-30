t=bpy.data.texts.get('Wiescheid • START') or bpy.data.texts.new('Wiescheid • START')
t.clear();t.write((root/'GUIDE.md').read_text())
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  s=a.spaces.active;s.shading.type='SOLID';s.region_3d.view_camera_zoom=10
sc.camera=wide;sc.frame_set(1)
bpy.context.view_layer.update()
if bpy.data.filepath==str(root.parent/'Wiescheid-Nord.blend'):
 print(bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True))
