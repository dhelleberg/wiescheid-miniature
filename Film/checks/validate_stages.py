from pathlib import Path
import sys,bpy
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'Film'))
D=bpy.data
if 'Temporal Stabilization' not in D.scenes['02  Grade  |  Cinema']:
 from install_motion import migrate
 migrate()
exec(D.texts['Wiescheid Film.py'].as_string(),{'__name__':'__main__'})
C=bpy.context
w=C.window
s,g,e=[D.scenes[k+'  |  Cinema'] for k in ('01  Cycles','02  Grade','03  Edit')]
assert all((q.frame_start,q.frame_end)==(300,323) for q in (s,g,e))
assert not s.render.use_motion_blur and s.view_layers[0].use_pass_vector and s.view_layers[0].use_pass_z
assert Path(s.render.frame_path(frame=300))==root/'Film/Cinema/EXR-motion/Plate-0300.exr',s.render.frame_path(frame=300)
print('SOURCES',s.render.frame_path(frame=300),g.render.filepath,e.render.filepath,flush=True)
print('MISSING', [(im.name,im.filepath) for im in D.images if im.source in ('SEQUENCE','FILE') and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()])
assert list(g[k] for k in ('Temporal Stabilization','Radius','Strength','Protect moving objects'))==[True,8,100,True]
w.scene=g
op=bpy.ops.wiescheid
assert 'FINISHED' in op.film_range(full=True)
assert all((q.frame_start,q.frame_end)==(1,1152) for q in (s,g,e))
try: op.film_render()
except RuntimeError as err:assert 'Missing EXR-motion/Plate-0001' in str(err),err
else:raise AssertionError
assert 'FINISHED' in op.film_range(full=False)
w.scene=e
pic=next(q for q in e.sequence_editor.strips if q.type=='IMAGE')
assert pic.directory=='//Film/Cinema/Grade-stable/'
assert len(pic.elements)==1152
e.render.filepath=str(root/'Film/checks/Stable-')
if '--movie' in sys.argv:
 print(op.film_render(),flush=True)
print('PASS',flush=True)
