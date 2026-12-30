from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from edit import *
for profile,review in [('Master',True),('Preview',False)]:
    s=edit(profile,review)
    bpy.context.window.scene=s
    s.render.filepath=str(root/'checks'/('reference-' if review else 'sample-'))
    s.frame_end=100 if review else 3
    bpy.ops.render.render(animation=True,scene=s.name)
