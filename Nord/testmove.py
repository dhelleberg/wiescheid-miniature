import bpy,numpy as np
from pathlib import Path
root=Path(__file__).parent
sc=bpy.context.scene
exec((root/'update.py').read_text())
exec((root/'measure.py').read_text())
