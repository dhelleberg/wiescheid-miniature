import bpy
from pathlib import Path
root=Path(__file__).resolve().parent
assert bpy.data.filepath.endswith('Wiescheid-Weihnachtshaus.blend')
assert not bpy.context.scene.objects.get('20  •  Beide Orte')
exec((root/'overview.py').read_text(),{'__name__':'__main__'})
print(bpy.ops.wm.save_as_mainfile(filepath=str(root/'tests'/'combined.blend'),compress=True,relative_remap=False))
