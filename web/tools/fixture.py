"""One reproducible change on a disposable copy. Refuse to save to the authoring file."""
import bpy
from pathlib import Path
src=Path(bpy.data.filepath).resolve()
assert src==Path(__file__).resolve().parents[1]/'.work'/'sandbox'/'copy.blend'
import sys
if sys.argv[-1]=='roof':
    roof=bpy.context.scene.objects['Advent • Turmstraße 8'].data
    for v in roof.vertices:
        if v.co.z>8:v.co.z+=.35
    roof.update()
else:
    o=bpy.context.scene.objects['D-7158 • Platzrunde']
    f=next(f for f in o.animation_data.drivers if f.data_path=='location' and f.array_index==0)
    assert len(f.keyframe_points)>1100
    # Move the glider by 16 m in the east direction over the first quarter of its circuit.
    import math
    for key in f.keyframe_points:
        x,y=key.co
        if 0<x<288:key.co.y=y+16*math.sin(math.pi*x/288)**2
    f.update()
    o.update_tag()
    bpy.context.scene.frame_set(58)
    print('Test glider position',o.matrix_world.translation,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)
