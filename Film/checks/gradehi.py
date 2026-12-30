from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from grade import *
for profile in ['Cinema','Master']:
    path=root/profile/'EXR/Plate-0001.exr'
    if not path.exists():continue
    dest=root/profile/'Grade/Shot-0001.png'
    if dest.exists():continue
    s=grade(profile)
    bpy.context.window.scene=s
    s.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True,scene=s.name)
    print(profile,dest.stat().st_size,flush=True)
