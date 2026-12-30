# Octahedral lenses joined into small batches, one per circuit and colour.
print('LED count',sum(map(len,dots.values())),len(dots),flush=True)
item(wire,'Leitungen');item(motif,'Lichtskulpturen')
unit=np.array([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)],'f')
ix=np.array([(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)],'i')
for name,beads in dots.items():
 A=np.asarray(beads,'f');v=(A[:,None,:3]+A[:,None,3:]*unit).reshape(-1,3)
 ids=(ix[None,:,:]+np.arange(len(A),dtype='i')[:,None,None]*6).ravel()
 me=mesh(name,v,ids,np.arange(0,len(ids),3,dtype='i'),[name],None)
 me.polygons.foreach_set('use_smooth',np.ones(len(ids)//3,dtype=bool))
 o=obj(name,me,grp);o['LEDs']=len(A);o.location=world(0,0,0);o.rotation_euler.z=angle;o.visible_shadow=False
def lens(name,eye,aim,width,aperture):
 A=world(*eye);B=world(*aim);D=(A-B).length
 o=cam(name,B,0,45,D,width,aperture)
 point(o,A,B);o.data.clip_start=.12
 return o
wide=lens('16  •  Weihnachtshaus',(32,32,20.8),(-1.85,-1.97,3.61),38.5,.117)
close=lens('17  •  Lichtergarten',(14.9,4.87,3.15),(4,-2.14,3.84),21.6,.31)
herd=lens('18  •  Rentierschlitten',(13.71,2.19,2.57),(7.63,-1.47,1.03),10.2,.56)
hof=lens('19  •  Adventshof',(-8.66,-7.42,2.1),(-5.54,-13.81,1.98),9.2,.39)
sc.camera=wide
sc.render.compositor_device='CPU'
ctrl['Auto cycle']=True;ctrl.update_tag()
# A light fog glow mixes the individual LED points without hiding the window trim.
ng=bpy.data.node_groups.new('Advent • Objektiv','CompositorNodeTree');sc.compositing_node_group=ng
ng.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
out=ng.nodes.new('NodeGroupOutput');out.location=(440,0)
rl=ng.nodes.new('CompositorNodeRLayers');rl.location=(-340,0)
gl=ng.nodes.new('CompositorNodeGlare');gl.location=(50,0)
for k,v in [('Type','Fog Glow'),('Quality','High'),('Threshold',1.68),('Strength',.34),('Size',.42)]:gl.inputs[k].default_value=v
driveLED(gl.inputs['Strength'],'default_value','min(1,e)*.34',[('e','Festive level')])
ng.links.new(rl.outputs['Image'],gl.inputs['Image']);ng.links.new(gl.outputs['Image'],out.inputs['Image'])
for f in [1,289,577,339]:
 sc.frame_set(f);print('control sample',f,ctrl['Dusk'],ctrl['Festive level'],list(M[em[('red',roof)]].node_tree.nodes)[0].inputs.get('Emission Strength').default_value,flush=True)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  space=a.spaces.active;space.camera=wide;space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=11;space.region_3d.view_camera_offset=(.08,0)
exec((root/'overview.py').read_text(),{'__name__':'__main__'})
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tests'/'proof.blend'),compress=True,relative_remap=False)
