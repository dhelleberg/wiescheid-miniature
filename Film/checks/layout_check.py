import bpy
from pathlib import Path
C=bpy.context
D=bpy.data
s=C.scene
print('DEFAULT',C.workspace.name,s.name,len(s.objects),s.camera)
assert C.workspace.name=='Film • Camera' and s.name=='01  Cycles  |  Cinema'
v=next(a.spaces.active for a in C.screen.areas if a.type=='VIEW_3D')
assert v.camera==s.camera and v.region_3d.view_perspective=='CAMERA'
assert all(D.workspaces['Film • '+x].use_pin_scene for x in ('Camera','Edit','Grade'))
ref=D.workspaces['Film • Edit'].sequencer_scene
assert ref==D.scenes['00  Watch  |  Reference']
ed=next(a for a in D.workspaces['Film • Edit'].screens[0].areas if a.type=='SEQUENCE_EDITOR')
print('VSE',ed.spaces.active.view_type,[(r.type,r.width,r.height) for r in ed.regions if r.type in ['PREVIEW','WINDOW']])
assert len(ref.sequence_editor.strips)==5
for st in ref.sequence_editor.strips:
 if st.type=='MOVIE':assert Path(bpy.path.abspath(st.filepath)).exists() and len(st.elements)>0 if hasattr(st,'elements') else Path(bpy.path.abspath(st.filepath)).exists()
print('visible',len(C.visible_objects))
print('nodes',len(D.scenes['02  Grade  |  Cinema'].compositing_node_group.nodes))
print('grade still',D.images['Cinema • saved frame 1'].size[:])
print('camera',s.camera.matrix_world.translation[:])
print('PASS')
