import bpy
from pathlib import Path
C=bpy.context;D=bpy.data
assert hasattr(bpy.types,'WIESCHEID_PT_film') and bpy.types.WIESCHEID_PT_film.poll(C)
assert len(D.scenes)==10 and C.scene.name=='01  Cycles  |  Cinema'
assert D.texts['Wiescheid Film.py'].as_string().strip()==(Path(D.filepath).parent/'Film/panel.py').read_text().strip()
assert C.scene.cycles.samples==64 and C.scene.cycles.adaptive_min_samples==16
print(C.scene.name,C.workspace.name,len(C.visible_objects))
for s in D.scenes:
 if not s.name.endswith('Cinema'):continue
 print(s.name,s.frame_start,s.frame_end,s.frame_current,s.render.filepath)
 if s.name.startswith('02'):
  print([(n.name,n.image.filepath,n.frame_offset,n.frame_start,n.frame_duration) for n in s.compositing_node_group.nodes if n.type in ('IMAGE','CRYPTOMATTE_V2')])
  assert not any('Grain' in n.label for n in s.compositing_node_group.nodes)
  assert len([n for n in s.compositing_node_group.nodes if n.type in ('IMAGE','CRYPTOMATTE_V2') and 'EXR-motion' in n.image.filepath])==2
print('PASS')
