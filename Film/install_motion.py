"""Migrate the existing Wiescheid film in memory. The caller chooses when to save."""
from pathlib import Path
import bpy

def migrate():
    d=bpy.data
    root=Path(d.filepath).parent
    film=root/'Film'
    source,grade,edit=[d.scenes[k+'  |  Cinema'] for k in ('01  Cycles','02  Grade','03  Edit')]
    assert not bpy.app.is_job_running('RENDER')
    assert all((film/f'Cinema/EXR-motion/Plate-{i:04d}.exr').is_file() for i in range(300,324))
    source.render.use_motion_blur=False
    source.view_layers[0].use_pass_vector=True
    source.view_layers[0].use_pass_z=True
    source.view_layers[0].cycles.denoising_store_passes=True
    source.render.filepath='//Film/Cinema/EXR-motion/Plate-####'
    source.render.use_overwrite=False
    t=grade.compositing_node_group
    plate=next(n for n in t.nodes if n.type=='IMAGE')
    matte=next(n for n in t.nodes if n.type=='CRYPTOMATTE_V2')
    path='//Film/Cinema/EXR-motion/Plate-0300.exr'
    img=d.images.load(bpy.path.abspath(path),check_existing=False)
    img.name='Cinema • Motion plates'
    links=[(l.from_socket.name,l.to_socket) for l in t.links if l.from_node==plate]
    for l in list(t.links):
        if l.from_node==plate:t.links.remove(l)
    plate.image=img
    assert plate.layer=='Village'
    assert all(k in plate.outputs for k in ['Depth','Vector','Combined','Emission','Mist'])
    matte.image=img
    matte.layer_name='Village.CryptoObject'
    img.source='SEQUENCE'
    img.filepath_raw=path
    for n in [plate,matte]:
        n.frame_start=1;n.frame_offset=0;n.frame_duration=1152;n.use_auto_refresh=True;n.use_cyclic=False
    for name,socket in links:t.links.new(plate.outputs[name],socket)
    plate.label='Cinema • EXR-motion'
    output=next(n for n in t.nodes if n.type=='GROUP_OUTPUT')
    vign=next(n for n in t.nodes if 'Soft vignette' in n.label)
    t.links.new(vign.outputs[0],output.inputs[0])
    for n in list(t.nodes):
        if any(tag in n.label for tag in ('Fine silver grain','Zero-centred grain','Grain strength','09   |   Grain')):
            npath=n.path_from_id()
            if t.animation_data:
                for f in list(t.animation_data.drivers):
                    if f.data_path.startswith(npath+'.'):t.driver_remove(f.data_path)
            t.nodes.remove(n)
    output.label='AgX • temporal pass follows'
    grade['Temporal Stabilization']=True
    grade['Radius']=8
    grade.id_properties_ui('Radius').update(min=1,max=12,default=8,description='Neighbouring frames on either side')
    grade['Strength']=100.
    grade.id_properties_ui('Strength').update(min=0.,max=100.,default=100.,description='Percentage of temporally filtered image')
    grade['Protect moving objects']=True
    grade.id_properties_ui('Protect moving objects').update(default=True,description='Reject colour changes at moving edges')
    grade.id_properties_ui('Temporal Stabilization').update(default=True,description='Run the motion-guided filter after compositing')
    grade.render.filepath='//Film/Cinema/Grade-base/Shot-####'
    grade.render.image_settings.compression=8
    grade.render.use_overwrite=True
    edit.render.filepath='//Film/Movies/Wiescheid-Cinema-Stable-'
    still=d.images.get('Cinema • saved frame 1')
    if still and (film/'Cinema/Grade-stable/Shot-0311.png').is_file():
        still.name='Cinema • stabilized still 311'
        still.filepath='//Film/Cinema/Grade-stable/Shot-0311.png'
        still.reload()
    for strip in edit.sequence_editor.strips:
        if strip.type=='IMAGE':
            strip.directory='//Film/Cinema/Grade-stable/'
            strip.name='Cinema • stabilized frames'
    for scene in [source,grade,edit]:
        scene.use_preview_range=False
        scene.frame_start=300;scene.frame_end=323;scene.frame_step=1
        scene.frame_set(311)
    for name,file in [('Wiescheid Film.py','panel.py'),('Wiescheid • START','README.md')]:
        t=d.texts[name]
        t.clear();t.write((film/file).read_text());t.cursor_set(0)
    d.texts['Wiescheid Film.py'].use_module=False
    return grade

if __name__=='__main__':migrate()
