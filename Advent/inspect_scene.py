import bpy,math,numpy as np
from math import *
s=bpy.context.scene
print('name',[(o.name,len(o.data.vertices)) for o in s.objects if o.name.startswith('Turmstraße /')])
print('camera',s.camera.name, s.view_settings.view_transform, s.view_settings.look,s.view_settings.exposure, s.cycles.sample_clamp_direct, s.compositing_node_group)
print('clip',s.render.use_compositing)
for o in s.objects:
 x,y,z=o.matrix_world.translation;X=.9892*x+.1464*y-140.15;Y=-.1464*x+.9892*y+10.2
 if abs(X)<20 and abs(Y)<20:print(o.name,round(X,2),round(Y,2),round(z,2))
print(bpy.data.texts.keys())
ng=bpy.data.node_groups.new('test','CompositorNodeTree');g=ng.nodes.new('CompositorNodeGlare')
print([(n.name,str(n.default_value)[:30]) for n in g.inputs if hasattr(n,'default_value')])
