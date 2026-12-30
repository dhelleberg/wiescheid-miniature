from pathlib import Path
src=Path('../workshop')
s=(src/'atelier.py').read_text()
s=s.replace("sc.name='Wiescheid  •  Spätsommer'","sc.name='Wiescheid • Haus Graven'").replace("pal=dict(hedge", """pal=dict(castleTile='655450',masonry='b28261',hangar='d2cbbb',lawn0='89934e',lawn1='858f4c',moat='254244',reed='737d3c',lamp='fce0a7',coach='344351',locofront='fffcf2',locoback='d12116',hedge""")
s=s.replace("C,D,trees=pickle","C,D,trees,lamps,parked,paths=pickle")
s=s.replace('Y,X=np.mgrid[360:-361:-1,-490:491]', 'Y,X=np.mgrid[1600:-361:-1,-1080:491]').replace('a+981,a+982','a+1571,a+1572').replace('(v[loops,:2]/[980,720])+.5','(v[loops,:2]+[1080,360])/[1570,1960]').replace('1.56,40','1.56,99').replace('max(-17.4','max(-27.4')
s=s.replace("m,0,0,z,w,w-260,h,b)","m,-295,620,z-10,w+590,w+980,h,b)").replace("0,0,-68,15000","0,0,-78,15000").replace("print('Landscape ready'", """for piece in collections['Manufaktur'].objects:
 if piece.location.y < -365:
  piece.location.x-=295;piece.location.z-=10
print('Landscape ready'""")
s=s.replace('for j in range(13):','for j in range(12):').replace('for k in range(3):\n    off','for k in range(2):\n    off').replace('w*.114,w*.121,h*.14','w*.118,w*.14,h*.157')
s=s.replace(" ng.links.new(info.outputs['Geometry'],inst.inputs['Instance']);", """ # Lightweight silhouette for interactive playback
 bm=bmesh.new()
 bmesh.ops.create_icosphere(bm,subdivisions=1 if i>=32 else 2,radius=1)
 for p in bm.verts:
  p.co.x*=.98;p.co.y*=.98
  p.co.z=p.co.z*(.5 if i>=32 else .39)+(.5 if i>=32 else .60)
 pm=bpy.data.meshes.new('Distant crown');bm.to_mesh(pm);bm.free();pm.materials.append(M['Laub %02d'%i])
 for poly in pm.polygons:poly.use_smooth=True
 proxy=obj('Proxy %02d'%i,pm,'Baumschule');proxy.hide_render=True;proxy.hide_set(True)
 low=nd('GeometryNodeObjectInfo',-720,-50);low.inputs['Object'].default_value=proxy
 choose=nd('GeometryNodeSwitch',-45,500);choose.input_type='GEOMETRY'
 vp=nd('GeometryNodeIsViewport',-420,540)
 ng.links.new(vp.outputs[0],choose.inputs[0]);ng.links.new(info.outputs['Geometry'],choose.inputs[1]);ng.links.new(low.outputs['Geometry'],choose.inputs[2])
 ng.links.new(choose.outputs[0],inst.inputs['Instance']);""")
s=s.replace("(-180,225,970),3450000","(-520,540,1840),10400000").replace('(0,0,-78),25,39,3690,1390,.009','(-295,620,-140),58,34,7400,2920,.0055').replace('45.5,13,5.1),-13,19,122,54,.034','44,9,5.6),6,32,122,54,.055')
s=s.replace("sign(41.8,.18,float(D[360,532]),.146)","sign(40,7.33,float(D[1593,1120]),.146)").replace("float(D[371,406])","float(D[1611,996])")
s=s.replace("cu.size=.405","cu.size=.455").replace('2.45,.11,.52','2.94,.11,.64').replace('2.38,.13,.45','2.85,.13,.56')
s=s.replace("view_distance=1310","view_distance=2770").replace("view_camera_zoom=4","view_camera_zoom=20").replace('s.shading.cavity_type=\'WORLD\'','s.shading.cavity_type="SCREEN";s.shading.color_type="TEXTURE";s.shading.studio_light="paint.sl"')
s=s.replace('3200;sc.render.resolution_y=2240','2800;sc.render.resolution_y=1960').replace('//Wiescheid.png','//renders/Wiescheid-Nord-')
s=s.replace("exec((root/'views.py').read_text())","""exec((root/'lighting.py').read_text())
exec((root/'vehicles.py').read_text())
exec((root/'aviation.py').read_text())
exec((root/'finish.py').read_text())""").replace("root/'Wiescheid.blend'","root.parent/'Wiescheid-Nord.blend'")
s=s.replace('del C\n',"del C\n# Filter duplicated trim on shared sloping edges, including cached Turmstraße meshes.\nimport runpy\nrunpy.run_path(str(root/'roof_trim.py'))['clean']()\n")
s=s.replace("print('Town ready',flush=True)","runpy.run_path(str(root/'install_streets.py'))['install']()\nprint('Town ready',flush=True)")
Path('atelier.py').write_text(s)
