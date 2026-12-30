from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import *
profile=sys.argv[-1] if sys.argv[-1] in PROFILES else 'Preview'
s=bpy.context.scene
source(s,profile)
s.cycles.device='CPU'
for f in ([1,2,3,351,756,1041] if profile=='Preview' else [1]):
    s.frame_set(f)
    print('PLATE',s.frame_current_final,s.render.frame_path(),s.camera.location[:],flush=True)
    s.render.filepath='//Film/'+profile+'/EXR/Plate-%04d.exr'%f
    bpy.ops.render.render(write_still=True)
    s.render.filepath='//Film/'+profile+'/EXR/Plate-####'
