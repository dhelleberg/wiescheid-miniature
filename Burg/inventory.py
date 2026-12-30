import bpy,math
sc=bpy.context.scene
for o in sc.objects:
 if 'Graven' in o.name or 'linde' in o.name or 'Burglicht' in o.name or 'Hoflicht' in o.name:
  print(o.name,tuple(round(q,1) for q in o.location), tuple(round(q,2) for q in o.dimensions))
print(sc.camera.name,sc.frame_current)
