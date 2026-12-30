import bpy,sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
s=bpy.context.scene
img=bpy.data.images.load(str(base/'Preview/EXR/Plate-0001.exr'))
print(img.type,img.size[:],img.source)
img.source='SEQUENCE'
g=bpy.data.node_groups.new('Films','CompositorNodeTree');s.compositing_node_group=g
n=g.nodes.new('CompositorNodeImage');n.image=img
n.frame_start=1;n.frame_duration=1152;n.use_auto_refresh=True
print('OUT',n.layer,[(i.name,i.enabled) for i in n.outputs])
m=g.nodes.new('CompositorNodeCryptomatteV2');m.source='IMAGE';m.image=img
m.frame_start=1;m.frame_duration=1152;m.use_auto_refresh=True
print('matte',m.layer_name,m.layer)
for name in ['CompositorNodeImageCoordinates','ShaderNodeVectorMath','CompositorNodeBlankImage','ShaderNodeValue','ShaderNodeVectorRotate','ShaderNodeVectorTransform','ShaderNodeVectorCurve']:
 try:k=g.nodes.new(name)
 except:continue
 print(name,[(i.name,str(i.default_value)[:35]) for i in k.inputs if hasattr(i,'default_value')],[(i.name,i.enabled) for i in k.outputs])
print('Grade',s.view_settings.look,s.view_settings.view_transform)
print('exr',img.colorspace_settings.name)
print([(e.identifier,e.name) for e in s.view_settings.bl_rna.properties['view_transform'].enum_items])
print('workspaces',bpy.data.screens.keys())
