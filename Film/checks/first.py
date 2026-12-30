from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import *
s=bpy.context.scene
for name in ['Cinema','Master']:
    source(s,name)
    s.frame_set(1)
    target=Path(s.render.frame_path(frame=1))
    print('RENDER',name,target,flush=True)
    if not target.is_file():
        s.render.filepath=str(target)
        bpy.ops.render.render(write_still=True)
    print('DONE',name,target.stat().st_size,flush=True)
