import bpy
s=bpy.context.scene
print(s.compositor_effects.new.__doc__)
print('sequencer')
e=s.sequence_editor_create()
print(e.strips.new_movie.__doc__,e.strips.new_sound.__doc__)
for t in ('COLOR','TEXT'):
 x=e.strips.new_effect(name=t,type=t,channel=2,frame_start=1,length=50)
 print(t,[(k,getattr(x,k)) for k in ['anchor_x','anchor_y','font_size','box_margin','location','blend_alpha','blend_type','color','use_bold'] if hasattr(x,k)])
print('world',s.world)
g=bpy.data.node_groups.new('Films','CompositorNodeTree');s.compositing_node_group=g
for typ in ('ShaderNodeTexWhiteNoise','ShaderNodeSeparateXYZ','ShaderNodeCombineXYZ','ShaderNodeMix','ShaderNodeVectorMath'):
 try:n=g.nodes.new(typ)
 except:continue
 if typ=='ShaderNodeTexWhiteNoise':n.noise_dimensions='4D'
 print(typ,[(i.name,i.enabled) for i in n.inputs],[(i.name,i.enabled) for i in n.outputs])
print('seq scene',dir(e.channels[0]) if len(e.channels) else 0)
print('fonts',bpy.data.fonts.keys())
