import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from edit import *
s=edit('Master',True)
s.render.filepath=str(root/'Movies/Wiescheid-Reference-')
bpy.context.window.scene=s
bpy.ops.render.render(animation=True,scene=s.name)
