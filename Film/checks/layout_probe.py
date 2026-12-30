import bpy
C=bpy.context
print('window', C.workspace.name, C.scene.name, C.screen.name)
for w in bpy.data.workspaces:
 print(w.name,[s.name for s in w.screens],getattr(w,'use_pin_scene',None),getattr(w,'pin_scene',None))
for s in bpy.data.scenes:
 print(s.name,len(s.objects),s.frame_current,s.camera and s.camera.name,'strips',len(s.sequence_editor.strips) if s.sequence_editor else '-', 'grade',s.compositing_node_group and s.compositing_node_group.name)
for scr in bpy.data.screens:
 print(scr.name,[(a.type,a.width,a.height) for a in scr.areas])
 for a in scr.areas:
  v=a.spaces.active
  if a.type=='VIEW_3D':print('3D',v.region_3d.view_perspective,v.region_3d.view_camera_zoom,v.region_3d.view_camera_offset[:],v.camera,v.clip_end,v.shading.type,v.region_3d.view_distance,v.region_3d.view_location[:],v.use_local_camera)
  if a.type=='SEQUENCE_EDITOR':print(v.view_type,[(r.type,r.width,r.height) for r in a.regions])
print('pin',[(p.identifier,p.description,p.is_readonly) for p in C.workspace.bl_rna.properties if 'scene' in p.identifier or 'pin' in p.identifier])
print('prefs',C.preferences.filepaths.use_load_ui)
