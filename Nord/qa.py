import bpy
sc=bpy.context.scene
assert len(sc.objects)==1354
assert all(x.packed_file for x in bpy.data.images if x.type=='IMAGE')
assert len(sc.timeline_markers)==0
ctrl=sc.objects['00  |  WIESCHEID  •  Control']
for f in [1,289,577,865,1152]:
 sc.frame_set(f)
 print('Frame',f,'dusk',ctrl['Dusk'],'street W',bpy.data.lights['Laterne • 2700 K'].energy,'train',sc.objects['Bahn / Roter Regionalzug'].location[:],'axle',sc.objects['Antrieb Fahrt 00.00'].rotation_euler.y)
 invalid=[(o.name,fc.data_path) for o in [*sc.objects,*bpy.data.lights,*(m.node_tree for m in bpy.data.materials if m.node_tree)] if o.animation_data for fc in o.animation_data.drivers if not fc.driver.is_valid]
 assert not invalid,invalid[:10]
exec(open('measure.py').read())
