from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import *
s=bpy.context.scene
source(s,'Preview')
s.cycles.device='CPU'
s.cycles.use_denoising=True
s.view_layers[0].cycles.denoising_store_passes=False
s.render.filepath='//Film/checks/Compact-0001.exr'
bpy.ops.render.render(write_still=True)
