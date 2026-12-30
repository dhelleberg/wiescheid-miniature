"""Optional Wiescheid film controls. Run in Blender's Text Editor for this session."""
import bpy
import os
from pathlib import Path
from bpy.props import StringProperty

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
        # A pinned workspace restores its own scene after Blender changes tabs.
        # Apply the requested preset after that switch, leaving the old tab intact.
        def activate():
            win.scene=scene
            if scene.sequence_editor:
                win.workspace.sequencer_scene=scene
            scene.frame_set(min(scene.frame_end,1+round(sec*scene.render.fps)))
            for area in win.screen.areas:
                area.tag_redraw()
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

class WIESCHEID_OT_film_render(bpy.types.Operator):
    bl_idname='wiescheid.film_render'
    bl_label='Render this stage'
    bl_description='Check the selected range and start Render Animation'
    def execute(self,context):
        s=context.scene
        step=s.name[:2]
        profile=s['Profile']
        folder=Path(bpy.path.abspath('//Film'))/profile
        a,b=(s.frame_preview_start,s.frame_preview_end) if s.use_preview_range else (s.frame_start,s.frame_end)
        if step in ('02','03'):
            fmt='EXR/Plate-{:04d}.exr' if step=='02' else 'Grade/Shot-{:04d}.png'
            for i in range(a,b+1):
                file=folder/fmt.format(i)
                if not file.exists() or file.stat().st_size==0:
                    self.report({'ERROR'},'Run the preceding stage first. Missing '+file.name)
                    return {'CANCELLED'}
        if step=='01' and not s.camera:
            self.report({'ERROR'},'The camera is missing.')
            return {'CANCELLED'}
        bpy.ops.render.render('INVOKE_DEFAULT',animation=True)
        return {'FINISHED'}

class WIESCHEID_PT_film(bpy.types.Panel):
    bl_label='Wiescheid  /  Film'
    bl_space_type='PROPERTIES'
    bl_region_type='WINDOW'
    bl_context='output'
    bl_order=0
    @classmethod
    def poll(cls,context):
        return 'Profile' in context.scene and '00  Watch  |  Reference' in bpy.data.scenes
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
        ui.prop(s,'frame_start',text='Start');ui.prop(s,'frame_end',text='End')
        ui.operator('wiescheid.film_render',icon='RENDER_ANIMATION')
for cls in (WIESCHEID_OT_film_scene,WIESCHEID_OT_film_render,WIESCHEID_PT_film):
    old=getattr(bpy.types,cls.__name__,None)
    if old:bpy.utils.unregister_class(old)
    bpy.utils.register_class(cls)
