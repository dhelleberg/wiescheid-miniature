from pathlib import Path
import bpy,sys,os
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from config import PROFILES
from mathutils import Vector
D=bpy.data;sw=bpy.context.window
print('DEFAULT',sw.scene.name,sw.workspace.name,sw.screen.name,[(a.type,getattr(a.spaces.active,'view_type','')) for a in sw.screen.areas])
print('TEXTS',list(D.texts.keys()))
print('WORKSPACES',D.workspaces.keys())
print('missing',[(x.name,x.filepath) for x in D.images if x.source in ('FILE','SEQUENCE') and not x.packed_file and not os.path.exists(bpy.path.abspath(x.filepath))])
print('SCENES',D.scenes.keys());assert len(D.scenes)==10
cameras=[]
for name,(w,h,fps,n) in PROFILES.items():
    source,grade,edit=[D.scenes[stage+'  |  '+name] for stage in ['01  Cycles','02  Grade','03  Edit']]
    cameras.append(source.camera)
    for sc in [source,grade,edit]:
        r=sc.render
        print(sc.name,r.resolution_x,r.resolution_y,sc.frame_end,r.fps,r.filepath,r.image_settings.file_format)
        assert (r.resolution_x,r.resolution_y,sc.frame_end,r.fps)==(w,h,fps*48,fps)
    assert source.cycles.samples==n and not source.render.use_compositing and not source.render.use_sequencer
    assert len(grade.objects)==0 and grade.render.use_compositing
    g=grade.compositing_node_group
    img=next(x for x in g.nodes if x.type=='IMAGE')
    print('EXR',img.image.filepath,img.frame_duration,img.layer,[v.name for v in img.outputs])
    assert len(img.outputs)>4
    q=edit.sequence_editor
    pic=next(x for x in q.strips if x.type=='IMAGE')
    assert pic.frame_final_duration==fps*48 and len(pic.elements)==fps*48
    print('PICTURE',pic.directory,pic.elements[0].filename,pic.elements[-1].filename,pic.transform.scale_x,pic.transform.scale_y)
    assert Path(bpy.path.abspath(pic.directory),pic.elements[0].filename).exists()
    assert edit.render.use_sequencer and edit.render.is_movie_format
    for f in (1,round(fps*14),round(fps*31),round(fps*42)):
        sw.scene=source
        source.frame_set(f)
        print('POSE',f,source.frame_current_final,tuple(round(x,1) for x in source.camera.location))
        assert source.frame_current_final==48/fps*f
assert len(set(cameras))==1
exec(D.texts['Wiescheid Film.py'].as_string(),{'__name__':'__main__'})
print('PANEL REGISTERED')
def render(s,a,b,path=None):
    sw.scene=s
    s.frame_start=a;s.frame_end=b
    if path:s.render.filepath=str(root/'checks'/path)
    s.frame_set(a)
    bpy.ops.render.render(animation=True,scene=s.name)
    print('RENDERED',s.name,a,b,flush=True)
render(D.scenes['00  Watch  |  Reference'],71,73,'reference-reopen-')
for profile in ['Cinema','Master']:
    render(D.scenes['03  Edit  |  '+profile],1,1,'test-'+profile+'-')
p=D.scenes['01  Cycles  |  Preview']
p.cycles.device='CPU'
render(p,4,8)
render(D.scenes['02  Grade  |  Preview'],1,8)
render(D.scenes['03  Edit  |  Preview'],1,8,'test-Preview-')
print('PASS',flush=True)
