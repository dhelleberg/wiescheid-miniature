import bpy
from pathlib import Path
here=Path(__file__).parent
for name in ['Cinema','Master']:
    scene=bpy.data.scenes['02  Grade  |  '+name]
    bpy.context.window.scene=scene
    scene.frame_set(1)
    scene.render.filepath=str(here/(name+'-reopen.png'))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=scene.name)
    print(name,Path(scene.render.filepath).stat().st_size)
