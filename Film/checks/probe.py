import bpy
s=bpy.context.scene
def props(o,match=''):
 print(type(o).__name__,[(p.identifier, (','.join(x.identifier for x in p.enum_items)) if p.type=='ENUM' else '') for p in o.bl_rna.properties if match in p.identifier and (match or not p.is_readonly)])
def show(n):
 print(n.bl_idname,[(i.name,str(i.default_value)[:35] if hasattr(i,'default_value') else '-',i.enabled) for i in n.inputs],[(i.name,i.enabled) for i in n.outputs])
print('screens',[(a.name,[b.type for b in a.areas]) for a in bpy.data.screens if 'Compos' in a.name or 'Video' in a.name or 'Layout' in a.name])
print('scene', [x for x in dir(s) if 'composit' in x or 'node' in x])
props(s.render.image_settings,'media_type');props(s.render.image_settings,'exr')
props(s.render,'frame_map');props(s.view_layers[0],'pass_')
print('view',dir(s.view_layers[0].cycles))
ng=bpy.data.node_groups.new('test','CompositorNodeTree');s.compositing_node_group=ng
for name in 'Image Denoise Glare Exposure EllipseMask Blur MixRGB ColorBalance CryptomatteV2 Texture Math MapRange Mix HueSat RGB'.split():
 try:n=ng.nodes.new('CompositorNode'+name)
 except:continue
 show(n)
 if name in ['Image','Denoise','CryptomatteV2','Texture','EllipseMask','ColorBalance']:props(n)
ed=s.sequence_editor_create()
print('strips',dir(ed.strips))
q=ed.strips.new_effect(name='Title',type='TEXT',channel=2,frame_start=1,frame_end=96)
props(q)
props(s.render.ffmpeg,'constant_rate')
print('workspaces',bpy.data.workspaces.keys())
