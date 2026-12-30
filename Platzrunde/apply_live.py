import bpy,runpy
from pathlib import Path
root=Path(__file__).resolve().parent
s=bpy.context.scene
assert Path(bpy.data.filepath)==root.parent/'Wiescheid-Weihnachtshaus.blend'
assert (root/'tests'/'before.blend').exists()
assert not bpy.context.screen.is_animation_playing
assert s.objects['D-7158 • Platzrunde'].animation_data.drivers[0].driver.expression.startswith('-484')
assert not (root.parent/'Wiescheid-Platzrunde.blend').exists()
info=runpy.run_path(str(root/'circuit.py'))
s.frame_set(58)
s.camera=info['camera']
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  space.camera=s.camera
  space.region_3d.view_perspective='CAMERA'
  area.tag_redraw()
doc=bpy.data.texts['Wiescheid • START']
text=doc.as_string()
doc.clear()
doc.write("""# Wiescheid • Platzrunde

Camera 07 tracks D-7158 over Wiescheid. With Gliders set to 1 the Weihnachtshaus
appears around frame 58, the glider crosses Turmstraße at 77 and the camera looks
into Haus Graven around 465. The runway pass is at 718. The miniature circuit is
time-compressed to one 48-second village cycle. Use Day for daylight throughout.
Camera 20 shows both landmarks together. The other glider keeps its thermal circle.

"""+text)
print(bpy.ops.wm.save_as_mainfile(filepath=str(root.parent/'Wiescheid-Platzrunde.blend'),compress=True))
