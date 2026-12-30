import bpy
from pathlib import Path
s=bpy.context.scene
img=bpy.data.images.load(str(Path(__file__).parent/'Compact-0001.exr'))
g=bpy.data.node_groups.new('Films','CompositorNodeTree');s.compositing_node_group=g
n=g.nodes.new('CompositorNodeImage');n.image=img
print(n.layer,[i.name for i in n.outputs],img.type)
q=g.nodes.new('CompositorNodeCryptomatte')
print('legacy',[(i.name,i.enabled) for i in q.inputs],[i.name for i in q.outputs],[p.identifier for p in q.bl_rna.properties if not p.is_readonly])
m=g.nodes.new('CompositorNodeCryptomatteV2');m.source='IMAGE';m.image=img
for source in ['FILE','SEQUENCE']:
 img.source=source
 print('matte',source,m.layer_name,m.layer)
 try:m.layer_name='Village.CryptoObject'
 except Exception as e:print(e)
print('Enums',s.render.image_settings.file_format)
