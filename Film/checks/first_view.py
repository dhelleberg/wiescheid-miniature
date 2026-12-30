"""Frame the edit in the newly opened Blender window for this session only."""
import bpy
from pathlib import Path
from traceback import format_exc
here=Path(__file__).parent
def fit():
    if Path(bpy.data.filepath).resolve()!=here.parents[1]/'Wiescheid-Film.blend':
        return None
    status=[]
    try:
        for cls in ('WIESCHEID_OT_film_scene','WIESCHEID_OT_film_render','WIESCHEID_PT_film'):
            status.append(str(getattr(bpy.types,cls,None)))
        for win in bpy.context.window_manager.windows:
            for a in win.screen.areas:
                if a.type!='SEQUENCE_EDITOR':continue
                for r in a.regions:
                    if r.type not in ('WINDOW','PREVIEW'):continue
                    with bpy.context.temp_override(window=win,area=a,region=r):
                        op=bpy.ops.sequencer.view_all if r.type=='WINDOW' else bpy.ops.sequencer.view_all_preview
                        status.append((win.scene.name,r.type,r.width,r.height,op() if op.poll() else 'poll failed'))
    except Exception:
        status.append(format_exc())
    (here/'first_view.log').write_text(str(status))
bpy.app.timers.register(fit,first_interval=1.2)
