import bpy
s=bpy.context.scene
def props(o):
 print(type(o).__name__,[p.identifier for p in o.bl_rna.properties if not p.is_readonly])
def show(n):
 print(n.bl_idname,[(i.name, i.identifier, str(i.default_value)[:26] if hasattr(i,'default_value') else '-',i.enabled) for i in n.inputs],[(i.name,i.enabled) for i in n.outputs])
ng=bpy.data.node_groups.new('test','CompositorNodeTree');s.compositing_node_group=ng
for name in 'ShaderNodeMix ShaderNodeMath ShaderNodeMapRange ShaderNodeTexNoise ShaderNodeTexCoord CompositorNodeCoordinates CompositorNodeRGBToBW CompositorNodeCurveRGB CompositorNodeTime'.split():
 try:n=ng.nodes.new(name)
 except:continue
 if name=='ShaderNodeMix': n.data_type='RGBA';n.blend_type='ADD'
 show(n)
print([t for t in dir(bpy.types) if t.startswith("CompositorNode")])
ed=s.sequence_editor_create()
q=ed.strips.new_effect(name='Title',type='TEXT',channel=2,frame_start=1,length=96)
props(q);print('TITLE',q.font_size,q.location[:])
print('seq',ed.strips.new_image.__doc__,ed.strips.new_scene.__doc__)
print('workspaces',bpy.data.workspaces.keys())
print('effects',dir(s.compositor_effects))
print('engine',[e.identifier for e in s.render.bl_rna.properties['engine'].enum_items])
print('enum',[(k,[x.identifier for x in s.render.ffmpeg.bl_rna.properties[k].enum_items]) for k in ('constant_rate_factor','ffmpeg_preset')])
print('img',s.render.image_settings.media_type)
s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
print('exr',s.render.image_settings.file_format,s.render.image_settings.color_depth)
print('clip',[(o.name,o.type) for o in s.objects if o.type=='CAMERA'][:2])
print('scene copy',s.copy.__doc__)
print('studios',s.view_settings.view_transform,s.sequencer_colorspace_settings.name)
print('RANGE',s.frame_current_final)
s.render.frame_map_old=2;s.render.frame_map_new=1;s.frame_set(1);print('RANGE',s.frame_current_final)
