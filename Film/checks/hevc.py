import bpy
from pathlib import Path
s=bpy.context.scene
r=s.render;r.engine='CYCLES';s.cycles.samples=1
r.resolution_percentage=10;s.frame_end=2;r.filepath=str(Path(__file__).parent/'hevc-')
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG';r.ffmpeg.format='MPEG4'
r.ffmpeg.codec='H265'
print('depth',r.image_settings.color_depth,[p.identifier for p in r.ffmpeg.bl_rna.properties])
r.image_settings.color_depth='10'
r.ffmpeg.constant_rate_factor='HIGH'
bpy.ops.render.render(animation=True)
