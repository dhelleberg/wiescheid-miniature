from pathlib import Path
import bpy,sys
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p))
from install_motion import migrate
s=migrate()
D=bpy.data
exec(D.texts['Wiescheid Film.py'].as_string(),{'__name__':'__main__'})
w=bpy.context.window
w.scene=s
op=bpy.ops.wiescheid
print('CONFIG',s.name,s.frame_start,s.frame_end,s.render.filepath,s.render.image_settings.color_mode,bpy.path.abspath(s.render.filepath))
print('START',op.film_render(),flush=True)
proc,job=bpy.app.driver_namespace['wiescheid.cinema.process']
print(job,flush=True)
assert proc.wait()==0,(job/'job.log').read_text()[-1400:]
print('DONE',flush=True)
