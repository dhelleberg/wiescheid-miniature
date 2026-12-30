import bpy
sc=bpy.context.scene
print(sc.name,sc.camera.name)
for o in sc.objects:
 if o.name.startswith(('Burg • Bruchstein','Burg • Hoflinde','Burglicht','05  •','13  •','Haus Graven /','Burg • Abendhimmel')):
  print(o.name,o.hide_render,o.visible_camera,o.visible_get(),[(g.name,g.hide_render) for g in o.users_collection],list(o.dimensions),list(o.matrix_world.translation))
print([(g.name,g.hide_render) for g in bpy.data.collections if 'Burg' in g.name or 'Graven' in g.name])
