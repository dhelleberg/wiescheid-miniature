"""Build the stand-alone film from the synced master, leaving the authoring file untouched."""
from pathlib import Path
import bpy, math, json, re, sys
import numpy as np
from math import radians, tan
here=Path(__file__).resolve().parent
master=here.parent/'Wiescheid-Platzrunde.blend'
out=here.parent/'Wiescheid-Panoramaflug.blend'
assert Path(bpy.data.filepath).resolve()==master and not out.exists()
s=bpy.context.scene
c=s.objects['00  |  WIESCHEID  •  Control']
data=json.loads((here/'camera.json').read_text())
rows=data['rows']
assert len(rows)==2305 and data['fps']==48 and s.frame_end==1152
s.name='Wiescheid • Panoramaflug'
collection=bpy.data.collections.new('01  |  Panoramaflug')
s.collection.children.link(collection)
cd=bpy.data.cameras.new('Panoramaflug • 36 mm')
cam=bpy.data.objects.new('21  •  Panoramaflug',cd)
collection.objects.link(cam)
clock=bpy.data.objects.new('Panoramaflug • Zeit und Licht',None)
collection.objects.link(clock)
clock.hide_render=True
clock.empty_display_size=.01
clock['Web revision']=data['revision']
cd.type='PERSP'
cd.sensor_fit='HORIZONTAL';cd.sensor_width=36
cd.clip_start=.1;cd.clip_end=12000
cd.dof.use_dof=True
cd.dof.aperture_blades=9
cd.show_passepartout=True;cd.passepartout_alpha=1
s.camera=cam
s.use_preview_range=False
s.frame_start=1;s.frame_end=2304;s.frame_step=1
s.sync_mode='FRAME_DROP'
r=s.render
r.fps=48;r.fps_base=1
r.frame_map_old=r.frame_map_new=100
s.timeline_markers.clear()
for t,label in [(0,'01  Regionalbahn'),(8,'02  Weihnachtshaus'),(21,'03  Haus Graven'),(37,'04  Platzrunde')]:
    s.timeline_markers.new(label,frame=1+t*48)

def channel(owner,path,values,index=-1):
    owner.keyframe_insert(data_path=path,index=index,frame=1)
    ad=owner.animation_data
    curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    f=curves.find(path,index=max(index,0))
    assert f is not None
    f.keyframe_points.add(len(rows)-1)
    xy=np.column_stack((np.arange(1,len(rows)+1),values)).astype('f')
    f.keyframe_points.foreach_set('co',xy.ravel())
    for k in f.keyframe_points:k.interpolation='LINEAR'
    f.update()

# An unwrapped Euler bearing and pitch enforce zero bank even during sweeps.
for i in range(3):channel(cam,'location',[a['position'][i] for a in rows],i)
channel(cam,'rotation_euler',[radians(90-a['el']) for a in rows],0)
channel(cam,'rotation_euler',[radians(a['az']) for a in rows],2)
lenses=[18/tan(radians(a['width']/2)) for a in rows]
channel(cd,'lens',lenses)
channel(cd,'dof.focus_distance',[a['distance'] for a in rows])
# Match the 75% web aperture, measured in metres at the entrance pupil.
channel(cd,'dof.aperture_fstop',[max(.012,l*l/(182.25*a['distance'])) for l,a in zip(lenses,rows)])
for name in ['clock','dusk','led']:
    clock[name]=float(rows[0][name])
    channel(clock,'["'+name+'"]',[a[name] for a in rows])

def variable(driver,alias,key,target=clock):
    var=driver.variables.new()
    var.type='SINGLE_PROP';var.name=alias
    var.targets[0].id=target;var.targets[0].data_path='["'+key+'"]'
    assert var.name==alias

# Retime the existing paths, axle spin, headlights, train and aircraft. Signed
# time carries the cars smoothly through frame 1 of the original village loop.
count=0
for owner in [*s.objects,*bpy.data.lights,*(m.node_tree for m in bpy.data.materials if m.node_tree)]:
    ad=owner.animation_data
    if not ad:continue
    for f in ad.drivers:
        d=f.driver
        if owner==c and f.data_path=='["Dusk"]':
            variable(d,'fade','dusk');d.expression='fade if a else b'
        elif owner==c and f.data_path=='["Festive level"]':
            variable(d,'fade','led');variable(d,'auto','Auto cycle',c)
            d.expression='fade*v if auto else min(1,max(0,(d-0.18)/0.28))*v'
        elif re.search(r'\bframe\b',d.expression):
            assert '(frame-1)' in d.expression,d.expression
            variable(d,'phase','clock')
            phase='(phase+1152)' if owner.name.startswith('D-7158') else 'phase'
            expr=d.expression.replace('(frame-1)',phase)
            if '%' in expr:
                val,period=expr.replace('%1.0+','+').replace('%1.0-','-').rsplit('%',1)
                expr=f'{val}-{period}*floor({val}/{period})'
            d.expression=expr
            count+=1
        else:continue
        assert d.is_simple_expression,(owner.name,d.expression)
assert count==186,count
for name in ('Train','Gliders','Cars','Streets','Vehicles','Windows','Landmarks','Weihnachtshaus','Roof lights','Snowflakes','Garden lights','Courtyard lights'):c[name]=1.
c['Auto cycle']=True
c.update_tag();clock.update_tag()
print('Retimed drivers',count,flush=True)
r.engine='CYCLES'
cy=s.cycles
cy.device='GPU';cy.samples=64;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
cy.use_adaptive_sampling=True;cy.adaptive_threshold=.018;cy.adaptive_min_samples=6
cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=3
cy.use_animated_seed=False
r.use_persistent_data=True
r.use_compositing=True;r.compositor_device='CPU'
r.use_motion_blur=True;r.motion_blur_shutter=.5
r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1
r.use_border=False;r.use_crop_to_border=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.compression=20
r.use_file_extension=True;r.use_overwrite=False;r.use_placeholder=False
r.filepath='//Panoramaflug/frames/Wiescheid-####'
s.frame_set(1)
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.camera=cam;space.shading.type='SOLID';space.shading.color_type='MATERIAL'
            space.overlay.show_overlays=False
            if space.region_3d:
                region=space.region_3d
                region.view_perspective='CAMERA';region.view_camera_zoom=12
                region.view_camera_offset=(0,0)
                region.view_distance=100
            space.show_region_ui=False
        if area.type=='PROPERTIES':area.spaces.active.context='OUTPUT'
        if area.type=='DOPESHEET_EDITOR' and area.ui_type=='TIMELINE':
            area.spaces.active.show_markers=True
for obj in bpy.context.selected_objects:obj.select_set(False)
bpy.context.view_layer.objects.active=cam;cam.select_set(True)
doc=bpy.data.texts['Wiescheid • START']
doc.clear();doc.write((here/'README.md').read_text())
print('Camera',cam.name,tuple(cam.location),cam.data.lens,c['Dusk'],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,check_existing=False)
