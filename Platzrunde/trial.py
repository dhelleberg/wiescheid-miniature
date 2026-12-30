from pathlib import Path
import bpy,runpy
root=Path(__file__).resolve().parent
info=runpy.run_path(str(root/'circuit.py'))
s=bpy.context.scene
for f in [1,77,230,577,910,1152,1153]:
 s.frame_set(f)
 a=info['o']
 print(f,list(a.location),list(a.rotation_euler),flush=True)
 assert (a.location-info['Vector'](info['xyz'][(f-1)%1152])).length<.001
s.frame_set(77)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tests'/'trial.blend'),compress=True,relative_remap=False)
