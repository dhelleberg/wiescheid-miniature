from pathlib import Path
root=Path(__file__).parent.resolve()
exec((root/'live.py').read_text().replace('wide,close,track,corner,burg,field=', 'wide,close,track,corner,burg,field,glide,follow,detail='))
assert len(sc.objects)==1254
exec((root/'update.py').read_text())
for car in moving:
 for mat in car.data.materials:M[mat.name.split('.')[0]]=mat
exec((root/'vehicles.py').read_text().split('def finishMat')[0])
exec((root/'roll.py').read_text())
t=bpy.data.texts['Wiescheid Remote.py'];t.clear();t.write((root/'remote.py').read_text());t.use_module=False
t=bpy.data.texts['Wiescheid • START'];t.clear();t.write((root/'GUIDE.md').read_text())
sc.camera=wide;ctrl['Night']=0.;ctrl['Auto cycle']=True;ctrl.update_tag()
sc.frame_set(1)
print('Final motion',len(moving),len(sc.objects),[m.name for m in moving[0].data.materials])
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_camera_offset=(.08,0)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tests'/'candidate.blend'),compress=True,relative_remap=False)
