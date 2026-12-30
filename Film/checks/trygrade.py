from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from grade import *
s=grade('Preview')
bpy.context.window.scene=s
for f in [1,2,3,351,756,1041]:
    s.frame_set(f)
    s.render.filepath=str(root/'Preview/Grade'/f'Shot-{f:04d}.png')
    bpy.ops.render.render(write_still=True,scene=s.name)
    print(f,'done',flush=True)
