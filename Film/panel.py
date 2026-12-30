"""Film controls for Wiescheid-Film.blend."""
import bpy
import json
import os
import signal
import subprocess
import tempfile
from pathlib import Path
from bpy.props import StringProperty, BoolProperty

CINEMA = ('01  Cycles  |  Cinema','02  Grade  |  Cinema','03  Edit  |  Cinema')
KEYS = ('Temporal Stabilization', 'Radius', 'Strength', 'Protect moving objects')
JOB_KEY='wiescheid.cinema.process'


def project():
    return Path(bpy.data.filepath).parent


def running():
    entry=bpy.app.driver_namespace.get(JOB_KEY)
    return entry if entry and entry[0].poll() is None else None


def message(job):
    try:
        return (job/'progress').read_text()[:160]
    except OSError:
        return 'Preparing Cinema grade'


def redraw():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type in ('PROPERTIES','SEQUENCE_EDITOR','IMAGE_EDITOR'):
                area.tag_redraw()


def refresh_sequence():
    cut=bpy.data.scenes.get(CINEMA[2])
    if cut and cut.sequence_editor:
        for strip in cut.sequence_editor.strips:
            if strip.type=='IMAGE':
                strip.directory=strip.directory
    still=bpy.data.images.get('Cinema • stabilized still 311')
    if still:still.reload()
    redraw()


def monitor():
    entry=bpy.app.driver_namespace.get(JOB_KEY)
    if not entry:
        return None
    proc,job=entry
    if proc.poll() is None:
        redraw()
        return .6
    if not (job/'done').exists() and not (job/'cancelled').exists():
        (job/'failed').touch()
    if (job/'done').exists():
        cut=bpy.data.scenes.get(CINEMA[2])
        if cut:
            config=json.loads((job/'job.json').read_text())
            cut.use_preview_range=False
            cut.frame_start=config['start']
            cut.frame_end=config['end']
            cut.frame_set(cut.frame_start)
        refresh_sequence()
    bpy.app.driver_namespace.pop(JOB_KEY,None)
    redraw()
    return None


def latest(folder):
    pointer=folder/'Jobs'/'latest'
    if pointer.exists():
        return pointer.parent/Path(pointer.read_text().strip()).name


def start_grade(s,a,b):
    folder=project()/'Film'/'Cinema'
    python=project()/'.venv/bin/python'
    worker=folder.parent/'stabilize.py'
    if not python.is_file() or not worker.is_file():
        raise ValueError('Missing project Python or Film/stabilize.py')
    if not 1<=a<=b<=1152 or s.frame_step!=1:
        raise ValueError('Use Cinema frames 1–1152 with step 1')
    if s.use_preview_range:
        raise ValueError('Disable Preview Range and use Start / End')
    r=s.render
    if (r.resolution_percentage!=100 or r.use_border or not r.use_compositing
            or r.image_settings.file_format!='PNG' or r.image_settings.color_depth!='16'
            or r.image_settings.color_mode!='RGB' or not r.use_file_extension):
        raise ValueError('Use full-frame 100% compositing with 16-bit RGB PNG')
    if s[KEYS[0]] and a==b:
        raise ValueError('Temporal stabilization needs at least two frames')
    for i in range(a,b+1):
        f=folder/'EXR-motion'/f'Plate-{i:04d}.exr'
        if not f.is_file() or not f.stat().st_size:
            raise ValueError('Missing EXR-motion/'+f.name)
    for n in s.compositing_node_group.nodes:
        if n.type in ('IMAGE','CRYPTOMATTE_V2') and n.image and n.image.name.startswith('Cinema • Motion'):
            if (Path(bpy.path.abspath(n.image.filepath)).parent!=folder/'EXR-motion'
                or n.frame_start!=n.frame_offset+1 or n.frame_start>a or n.frame_start+n.frame_duration<=b):
                raise ValueError('Check Cinema EXR sequence mapping')
    jobs=folder/'Jobs'
    jobs.mkdir(exist_ok=True)
    job=Path(tempfile.mkdtemp(prefix=f'{a:04d}-{b:04d}-',dir=jobs))
    config=dict(blender=bpy.app.binary_path,scene=s.name,start=a,end=b,
                width=r.resolution_x,height=r.resolution_y,enabled=bool(s[KEYS[0]]),
                radius=int(s[KEYS[1]]),strength=float(s[KEYS[2]]),protect=bool(s[KEYS[3]]))
    (job/'job.json').write_text(json.dumps(config,indent=2))
    bpy.data.libraries.write(str(job/'graph.blend'),{s},path_remap='ABSOLUTE',fake_user=True,compress=True)
    env=os.environ.copy()
    for key in ('PYTHONHOME','PYTHONPATH','VIRTUAL_ENV'):
        env.pop(key,None)
    with (job/'job.log').open('w') as stream:
        proc=subprocess.Popen([str(python),'-I',str(worker),str(job)],env=env,
                              stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
                              cwd=folder,start_new_session=True)
    (jobs/'latest').write_text(job.name)
    bpy.app.driver_namespace[JOB_KEY]=(proc,job)
    bpy.app.timers.register(monitor,first_interval=.5)
    redraw()
    return job


class WIESCHEID_OT_film_scene(bpy.types.Operator):
    bl_idname='wiescheid.film_scene'
    bl_label='Open film scene'
    target:StringProperty()
    def execute(self,context):
        scene=bpy.data.scenes.get(self.target)
        if not scene:return {'CANCELLED'}
        sec=(context.scene.frame_current-1)/context.scene.render.fps
        win=context.window
        space='Film • Camera' if scene.name.startswith('01') else 'Film • Grade' if scene.name.startswith('02') else 'Film • Edit'
        workspace=bpy.data.workspaces.get(space)
        def activate():
            win.scene=scene
            if scene.sequence_editor:
                win.workspace.sequencer_scene=scene
            scene.frame_set(max(scene.frame_start,min(scene.frame_end,1+round(sec*scene.render.fps))))
            redraw()
        if workspace and win.workspace!=workspace:
            win.workspace=workspace
            attempts=0
            def after_switch():
                nonlocal attempts
                attempts+=1
                if win.workspace==workspace:
                    activate()
                elif attempts<20:
                    return .05
            bpy.app.timers.register(after_switch,first_interval=.05)
        else:
            activate()
        return {'FINISHED'}


class WIESCHEID_OT_film_range(bpy.types.Operator):
    bl_idname='wiescheid.film_range'
    bl_label='Set all three Cinema ranges'
    bl_options={'UNDO'}
    full:BoolProperty(default=False)
    def execute(self,context):
        if running() or bpy.app.is_job_running('RENDER'):return {'CANCELLED'}
        for name in CINEMA:
            s=bpy.data.scenes[name]
            s.use_preview_range=False
            s.frame_start,s.frame_end=(1,1152) if self.full else (300,323)
            s.frame_step=1
            if not s.frame_start<=s.frame_current<=s.frame_end:s.frame_set(s.frame_start)
        return {'FINISHED'}


class WIESCHEID_OT_film_stop(bpy.types.Operator):
    bl_idname='wiescheid.film_stop'
    bl_label='Cancel Cinema grade'
    def execute(self,context):
        entry=running()
        if entry:
            proc,job=entry
            if message(job)=='Publishing':return {'CANCELLED'}
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:return {'CANCELLED'}
            (job/'cancelled').touch()
            (job/'progress').write_text('Cancelled • run Grade again')
        return {'FINISHED'}


class WIESCHEID_OT_film_render(bpy.types.Operator):
    bl_idname='wiescheid.film_render'
    bl_label='Render this stage'
    bl_description='Check the selected frames and run the complete stage'
    def execute(self,context):
        s=context.scene
        step=s.name[:2]
        profile=s['Profile']
        folder=project()/'Film'/profile
        a,b=(s.frame_preview_start,s.frame_preview_end) if s.use_preview_range else (s.frame_start,s.frame_end)
        try:
            if running() or bpy.app.is_job_running('RENDER'):
                raise ValueError('A render is already running')
            if s.name==CINEMA[1]:
                start_grade(s,a,b)
                self.report({'INFO'},'Cinema grade started • progress in Wiescheid / Film')
                return {'FINISHED'}
            if step=='01' and not s.camera:
                raise ValueError('The camera is missing.')
            if s.name==CINEMA[0]:
                v=s.view_layers[0]
                if s.render.use_motion_blur or not v.use_pass_vector or not v.use_pass_z:
                    raise ValueError('Cinema needs Vector and Z with Motion Blur off')
                if Path(s.render.frame_path(frame=a))!=folder/'EXR-motion'/f'Plate-{a:04d}.exr':
                    raise ValueError('Use //Film/Cinema/EXR-motion/Plate-####')
            if step in ('02','03'):
                if s.name==CINEMA[2]:
                    job=latest(folder)
                    if job and not (job/'done').is_file():
                        raise ValueError('Last grade incomplete. Run Grade again.')
                    fmt='Grade-stable/Shot-{:04d}.png'
                else:
                    fmt='EXR/Plate-{:04d}.exr' if step=='02' else 'Grade/Shot-{:04d}.png'
                for i in range(a,b+1):
                    file=folder/fmt.format(i)
                    if not file.is_file() or not file.stat().st_size:
                        raise ValueError('Run the preceding stage first. Missing '+file.name)
            if step in ('00','03'):
                context.window.workspace.sequencer_scene=s
                if step=='03':refresh_sequence()
            result=bpy.ops.render.render('INVOKE_DEFAULT',animation=True,scene=s.name)
            return {'CANCELLED'} if 'CANCELLED' in result else {'FINISHED'}
        except Exception as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}


class WIESCHEID_PT_film(bpy.types.Panel):
    bl_label='Wiescheid  /  Film'
    bl_space_type='PROPERTIES'
    bl_region_type='WINDOW'
    bl_context='output'
    bl_order=0
    @classmethod
    def poll(cls,context):
        return ('Profile' in context.scene and '00  Watch  |  Reference' in bpy.data.scenes
                and CINEMA[1] in bpy.data.scenes and KEYS[0] in bpy.data.scenes[CINEMA[1]])
    def draw(self,context):
        s=context.scene;ui=self.layout
        def button(row,scene,label):
            op=row.operator('wiescheid.film_scene',text=label,depress=scene==s.name)
            op.target=scene
        button(ui,'00  Watch  |  Reference','Watch reference')
        for profile in ['Preview','Cinema','Master']:
            row=ui.row(align=True);row.label(text=profile)
            for tag in ['01  Cycles','02  Grade','03  Edit']:
                button(row,tag+'  |  '+profile,tag[4:])
        ui.separator()
        ui.label(text=s.name)
        active=running()
        form=ui.column()
        form.enabled=not active
        if s.name in CINEMA:
            row=form.row(align=True)
            row.operator('wiescheid.film_range',text='Test 300–323').full=False
            row.operator('wiescheid.film_range',text='Full film').full=True
        row=form.row(align=True)
        row.prop(s,'frame_start',text='Start');row.prop(s,'frame_end',text='End')
        if s.name==CINEMA[1]:
            box=form.box()
            box.prop(s,'["Temporal Stabilization"]',text=KEYS[0])
            group=box.column()
            group.enabled=bool(s[KEYS[0]])
            group.prop(s,'["Radius"]',text='Radius (frames)',slider=True)
            group.prop(s,'["Strength"]',text='Strength (%)',slider=True)
            group.prop(s,'["Protect moving objects"]',text=KEYS[3])
            box.label(text='EXR-motion → Grade-stable')
        form.operator('wiescheid.film_render',icon='RENDER_ANIMATION')
        if active:
            ui.label(text=message(active[1]),icon='TIME')
            ui.operator('wiescheid.film_stop',icon='CANCEL')
        elif s.name in CINEMA:
            job=latest(project()/'Film/Cinema')
            if job:
                ui.label(text=message(job),icon='CHECKMARK' if (job/'done').exists() else 'INFO')
                if (job/'failed').exists():
                    ui.operator('wm.path_open',text='Open job log').filepath=str(job/'job.log')


classes=(WIESCHEID_OT_film_scene,WIESCHEID_OT_film_range,WIESCHEID_OT_film_stop,
         WIESCHEID_OT_film_render,WIESCHEID_PT_film)

def register():
    for cls in classes:
        old=getattr(bpy.types,cls.__name__,None)
        if old:bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        if getattr(bpy.types,cls.__name__,None)==cls:bpy.utils.unregister_class(cls)

if __name__=='__main__':register()
