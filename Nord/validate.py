for cmd in ['Day','Night','Auto']:
 print(bpy.ops.wiescheid.stage(command=cmd),ctrl['Dusk'],head.energy,sc.world.node_tree.nodes.get('Background').inputs[1].default_value)
print(bpy.ops.wiescheid.stage(command=glide.name))
for i in [1,180,359,576,907,1152]:
 sc.frame_set(i);print(i,round(ctrl['Dusk'],2),[tuple(round(j) for j in c.matrix_world.translation) for c in [cars[0],zug,air[0],air[1]]])
sc.frame_set(1)
print('invalid',[(o.name,fc.data_path) for o in sc.objects if o.animation_data for fc in o.animation_data.drivers if not fc.driver.is_valid][:5])
