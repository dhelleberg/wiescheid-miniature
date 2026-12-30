import bpy,traceback
from pathlib import Path
C=bpy.context
D=bpy.data
w=C.window_manager.windows[0]
root=Path(D.filepath).parent
assert Path(D.filepath).name=='Wiescheid-Film.blend'
log=root/'Film/checks/layout_fit.log'
log.write_text('')
def note(*data):
    with log.open('a') as f:print(*data,file=f)
camera='Film • Camera'
edit='Film • Edit'
grade='Film • Grade'
names={camera:'01  Cycles  |  Cinema',edit:'00  Watch  |  Reference',grade:'02  Grade  |  Cinema','Animation':'01  Cycles  |  Cinema'}
for ws in names:
    D.workspaces[ws].use_pin_scene=True
D.workspaces[edit].sequencer_scene=D.scenes[names[edit]]
def stages():
    for ws in [camera,'Animation',grade,edit,camera]:
        w.workspace=D.workspaces[ws]
        yield .35
        assert w.workspace.name==ws,(ws,w.workspace.name)
        s=D.scenes[names[ws]]
        w.scene=s
        for a in w.screen.areas:
            v=a.spaces.active
            if a.type=='VIEW_3D':
                v.use_local_camera=False
                v.camera=s.camera
                v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_camera_zoom=22 if ws==camera else 10
                v.region_3d.view_camera_offset=(0,0)
                v.overlay.show_overlays=False
                v.shading.type='SOLID'
                v.shading.color_type='MATERIAL'
            if a.type=='SEQUENCE_EDITOR':
                w.workspace.sequencer_scene=s
                v.view_type='SEQUENCER'
                v.display_mode='IMAGE'
                v.display_channel=0
            if a.type=='NODE_EDITOR':
                a.ui_type='CompositorNodeTree'
                v.pin=False
            if a.type=='IMAGE_EDITOR':
                img=D.images.get('Cinema • saved frame 1')
                if not img:
                    img=D.images.load(str(root/'Film/Cinema/Grade/Shot-0001.png'))
                    img.name='Cinema • saved frame 1'
                    img.filepath_raw='//Film/Cinema/Grade/Shot-0001.png'
                v.image=img
            a.tag_redraw()
        yield .35
        for a in w.screen.areas:
            if a.type=='SEQUENCE_EDITOR':
                a.spaces.active.view_type='SEQUENCER_PREVIEW'
                a.tag_redraw()
                yield .4
            ops={'SEQUENCE_EDITOR':bpy.ops.sequencer.view_all, 'IMAGE_EDITOR':bpy.ops.image.view_all, 'NODE_EDITOR':bpy.ops.node.view_all,'DOPESHEET_EDITOR':bpy.ops.action.view_all}
            if a.type not in ops:continue
            for r in a.regions:
                if r.type not in ('WINDOW','PREVIEW'):continue
                with C.temp_override(window=w,area=a,region=r):
                    op=bpy.ops.sequencer.view_all_preview if r.type=='PREVIEW' else ops[a.type]
                    note(ws,a.type,r.type,r.width,r.height,op() if op.poll() else 'poll failed',getattr(a.spaces.active,'node_tree',None))
        yield .25
    for ws in [edit,grade,'Animation',camera]:
        w.workspace=D.workspaces[ws]
        yield .4
        note('check',ws,w.workspace.name,w.scene.name,w.workspace.sequencer_scene,len(w.scene.objects),w.scene.name==names[ws])
    note('DONE',w.workspace.name,D.is_dirty)
it=stages()
def step():
    try:return next(it,None)
    except Exception:
        note(traceback.format_exc())
bpy.app.timers.register(step,first_interval=.1)
