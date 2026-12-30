from pathlib import Path
import sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from grade import grade
from edit import edit
from config import *

s=bpy.context.scene
assert s.camera.name.startswith('21') and s.frame_end==2304
out=root.parent/'Wiescheid-Film.blend'
assert not out.exists(),str(out)
# All three source scenes share the same village and animated camera.
sources={'Master':s,'Preview':s.copy(),'Cinema':s.copy()}
for profile,scene in sources.items():
    source(scene,profile)
    scene.use_fake_user=True
    assert scene.camera==s.camera
    scene['Stage']='Render the 3D village to linear multilayer OpenEXR.'
    scene.frame_set(1)
for profile in PROFILES:
    assert (root/profile/'EXR/Plate-0001.exr').exists()
    post=grade(profile)
    post['Stage']='Adjust the compositor and render finished PNG frames.'
    cut=edit(profile)
    cut['Stage']='Cut the graded PNGs, title and music. Render an MP4.'
    for strip in cut.sequence_editor.strips:
        if strip.type=='IMAGE':strip.directory='//Film/'+profile+'/Grade/'
        if strip.type=='SOUND':strip.sound.filepath='//Film/Media/Abendrunde.wav'
    bpy.data.images['Plates • '+profile].filepath_raw='//Film/'+profile+'/EXR/Plate-0001.exr'
watch=edit('Master',True)
watch['Stage']='Timing reference from the Three.js flight. Press Space to watch.'
for strip in watch.sequence_editor.strips:
    if strip.type=='MOVIE':strip.filepath='//Film/Media/Flight-reference.mp4'
    if strip.type=='SOUND':strip.sound.filepath='//Film/Media/Abendrunde.wav'
watch.frame_set(1)
win=bpy.context.window;win.scene=watch
bpy.data.workspaces['Layout'].name='Film • Edit'
bpy.data.workspaces['Modeling'].name='Film • Camera'
bpy.data.workspaces['Compositing'].name='Film • Grade'
win.workspace.sequencer_scene=watch
win.workspace.use_pin_scene=True
guide=bpy.data.texts['Wiescheid • START']
guide.clear();guide.write((root/'README.md').read_text())
panel=bpy.data.texts.new('Wiescheid Film.py');panel.write((root/'panel.py').read_text())
panel.use_module=False
for area in win.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        v=area.spaces.active;v.view_type='SEQUENCER_PREVIEW'
        v.show_region_toolbar=False;v.show_region_ui=False;v.show_region_channels=True
        v.show_markers=True;v.show_seconds=True
    elif area.type=='PROPERTIES':area.spaces.active.context='OUTPUT'
for area in bpy.data.screens['Scripting'].areas:
    if area.type=='TEXT_EDITOR':
        area.spaces.active.text=panel;area.spaces.active.show_line_numbers=True
for area in bpy.data.screens['Compositing'].areas:
    if area.type=='NODE_EDITOR':
        area.ui_type='CompositorNodeTree'
        n=area.spaces.active;n.pin=False;n.show_region_ui=False;n.show_backdrop=False
for area in bpy.data.screens['Modeling'].areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.use_local_camera=False;v.region_3d.view_perspective='CAMERA'
        v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
for name in ['Layout','Modeling','Compositing']:
    for a in bpy.data.screens[name].areas:
        if a.type=='PROPERTIES':a.spaces.active.context='OUTPUT'
if bpy.app.background:
    # Pinning each scene requires activating its tab in the foreground.
    print('Run Film/checks/layout_fit.py in the Blender UI and save before delivery.')
print('SCENES',[(x.name,x.frame_end,x.render.filepath) for x in bpy.data.scenes],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False,check_existing=False)
