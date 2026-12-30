import bpy,collections
s=bpy.context.scene
for name in ['Gravenberg / Landhotel','Sportpark / Kunstrasen','Regionalbahn / Wagen 1']:
 ob=s.objects[name];m=ob.data
 print(name,len(m.vertices),len(m.polygons),[k.name for k in m.materials])
 print(collections.Counter(m.materials[p.material_index].name for p in m.polygons))
 print([(p.index,m.materials[p.material_index].name,round(p.area),round(p.normal.z,2)) for p in m.polygons if p.area>102][:24])
for k in ['pitch0','pitch1','zinc','felt','concrete','chalk']:
 mat=bpy.data.materials[k]; print(k,mat.diffuse_color[:],[(n.name, [tuple(round(x,4) for x in e.color) for e in n.color_ramp.elements]) for n in mat.node_tree.nodes if n.type=='VALTORGB'])
print('drivers',[f.driver.expression for f in bpy.data.materials['locoback'].node_tree.animation_data.drivers])
