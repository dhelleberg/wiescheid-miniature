import bpy,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
c=s.objects['00  |  WIESCHEID  •  Control']
cam=s.camera
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'camera.json').read_text())['rows']
assert cam.name.startswith('21') and s.frame_start==1 and s.frame_end==2304
assert s.render.fps==48 and s.render.resolution_percentage==100 and s.render.resolution_x==3840 and s.render.resolution_y==2160
assert all(m.packed_file for m in bpy.data.images if m.source=='FILE')
print('PATH',s.render.frame_path(frame=1),s.render.frame_path(frame=2304),s.cycles.device)
print('CAMERA',cam.name,cam.rotation_mode,cam.data.dof.use_dof)
print('MARKERS',[(m.frame,m.name) for m in s.timeline_markers])
objects=[*s.objects,*bpy.data.lights,*(m.node_tree for m in bpy.data.materials if m.node_tree)]
errs=[]
for f,a in enumerate(rows[:-1],1):
    s.frame_set(f)
    focus=cam.matrix_world.translation+cam.matrix_world.to_quaternion()@Vector((0,0,-cam.data.dof.focus_distance))
    err=[(cam.location-Vector(a['position'])).length,(focus-Vector(a['focus'])).length,abs(math.degrees(cam.data.angle_x)-a['width']),
        abs(c['Dusk']-a['dusk']),abs(c['Festive level']-a['led']),
        (s.objects['D-7158 • Platzrunde'].matrix_world.translation-Vector(a['glider'])).length,
        (s.objects['Bahn / Roter Regionalzug'].matrix_world.translation-Vector(a['train'])).length]
    errs.append(err)
    if f in (1,169,310,701,1511,2081,2304):print('FRAME',f,'dusk',c['Dusk'],'errors',np.round(err,5),flush=True)
d=np.array(errs)
bad=[(o.name,f.data_path,f.driver.expression) for o in objects if o.animation_data for f in o.animation_data.drivers if not f.driver.is_valid]
print('INVALID',len(bad),bad[:6])
print('MAX',d.max(axis=0),'at',d.argmax(axis=0)+1)
assert not bad and (d.max(axis=0)<[.001,.001,.001,.0001,.0001,.025,.04]).all()
print('PASS')
