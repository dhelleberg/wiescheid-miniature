from pathlib import Path
import bpy
root=Path(__file__).resolve().parent
if root.name=='checks':root=root.parent
PROFILES={'Preview':(1280,720,24,4),'Cinema':(1920,1080,24,32),'Master':(3840,2160,48,64)}
def format_scene(s,profile):
    w,h,fps,n=PROFILES[profile];r=s.render
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.fps=fps;r.fps_base=1
    s.frame_start=1;s.frame_end=fps*48;s.frame_step=1
    s.use_preview_range=False
    s.timeline_markers.clear()
    for t,name in [(0,'Regionalbahn'),(8,'Weihnachtshaus'),(21,'Haus Graven'),(37,'Platzrunde')]:
        s.timeline_markers.new(name,frame=1+t*fps)
    r.use_compositing=False;r.use_sequencer=False;r.use_file_extension=True
    r.use_placeholder=False;r.use_overwrite=True
    s.sync_mode='FRAME_DROP'
    s['Profile']=profile
    s.frame_set(1)
def source(s,profile):
    s.name='01  Cycles  |  '+profile
    format_scene(s,profile)
    w,h,fps,n=PROFILES[profile];r=s.render
    r.engine='CYCLES';s.cycles.samples=n
    r.frame_map_old=48;r.frame_map_new=fps
    r.motion_blur_shutter=.5
    s.cycles.use_denoising=profile!='Preview'
    s.cycles.adaptive_min_samples=min(n,6)
    s.cycles.use_adaptive_sampling=n>4
    s.cycles.device='GPU'
    s.compositing_node_group=None
    s.world.mist_settings.start=45
    s.world.mist_settings.depth=640
    s.world.mist_settings.falloff='LINEAR'
    vl=s.view_layers[0];vl.name='Village'
    vl.use_pass_mist=vl.use_pass_emit=vl.use_pass_cryptomatte_object=True
    vl.pass_cryptomatte_depth=2
    vl.cycles.denoising_store_passes=profile=='Preview'
    r.image_settings.media_type='MULTI_LAYER_IMAGE'
    r.image_settings.file_format='OPEN_EXR_MULTILAYER'
    r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP'
    r.use_overwrite=False
    r.filepath='//Film/'+profile+'/EXR/Plate-####'
    s.frame_set(1)
