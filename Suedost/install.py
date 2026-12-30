import bpy,mathutils,bmesh,random,os,numpy as np,pickle,runpy
from pathlib import Path
from math import *
from mathutils import Vector
V=Vector
root=Path(__file__).parent.resolve()
nord=root.parent/'Nord'
sc=bpy.context.scene
assert sc.objects.get('Bahn / Roter Regionalzug') and not sc.objects.get('Regionalbahn / Wagen 1')
M={m.name:m for m in bpy.data.materials}
collections={c.name:c for c in bpy.data.collections}
ctrl=next(o for o in sc.objects if o.name.startswith('00  |'))
src=(nord/'atelier.py').read_text();lightcode=(nord/'lighting.py').read_text()
exec(src[src.index('def group('):src.index('pal=dict')])
exec(src[src.index('def newmat'):src.index('for k,h in pal.items()')])
exec(src[src.index('def mesh'):src.index('C,D,trees,')])
exec(src[src.index('def point'):src.index('wide=cam')])
exec(lightcode[lightcode.index('def drive'):lightcode.index("drive(ctrl,")])
exec(lightcode[lightcode.index('def night'):lightcode.index('sun=sc.')])
exec(lightcode[lightcode.index('def lampdata'):lightcode.index('street=lampdata')])
exec(lightcode[lightcode.index('def lit'):lightcode.index('for key,hexcol,power')])
C,D,trees,lamps,parked=pickle.load(open(root/'data/delta.bin','rb'))
decor,spots,patio,parking,sign=pickle.load(open(root/'data/details.bin','rb'))
C.update(decor)
exec(src[src.index('pal=dict'):src.index('M={}')])
for k in {m for entry in C.values() for m in entry[3]}-set(M):
 if k in pal:newmat(k,pal[k])
for k,h in [('pitch0','49794c'),('pitch1','508052'),('canopy','277870')]:
 m,bs=newmat(k,h,.87);noise(m,bs,h,2.4,.28,.056,(1,1.3,1))
lit('LED','ffeecb',21,'Landmarks')
added=[]
for g,entry in C.items():
 me=mesh(g,*entry)
 if g=='Bahn / Oberbau':sc.objects[g].data=me;continue
 if g.startswith('Wiescheid /'):g=g.replace('Wiescheid /','Südost /')
 o=obj(g,me,g.split(' / ')[0]);added.append(o)
del C,decor,entry
roof=runpy.run_path(str(nord/'roof_trim.py'))['clean']
roof.__globals__['buildings']=lambda: (o for o in added if o.name.startswith(('Südost /','Gravenberg / Landhotel','Sportpark / Vereinsheim')) and 'gutter' in o.data.materials)
print('Trim',roof(),flush=True)
runpy.run_path(str(root/'install_streets.py'))['install']()
# The original regional train becomes the reference point for the tracking camera.
zug=sc.objects['Bahn / Roter Regionalzug']
zug.animation_data_clear();zug.location=(0,0,0);zug.data=bpy.data.meshes.new('Zugmitte')
route=np.load(root/'data/route.npy')
length=np.linalg.norm(np.diff(route,axis=0),axis=1).sum()
cu=bpy.data.curves.new('Gleis 2 • Streckenkilometer','CURVE');cu.dimensions='3D';cu.twist_mode='Z_UP';cu.use_path=True;cu.path_duration=1152
sp=cu.splines.new('POLY');sp.points.add(len(route)-1);sp.points.foreach_set('co',np.asarray(np.column_stack([route,np.ones(len(route))]),'f').ravel())
guide=obj('Strecke • 2,459 km',cu,'Bahn');guide.hide_render=True;guide.display_type='WIRE'
cars=[sc.objects['Regionalbahn / Wagen %d'%i] for i in range(1,5)]
phase='((frame-1)*s*.005454153912-.322)'
for i,o in enumerate([*cars,zug]):
 c=o.constraints.new(type='FOLLOW_PATH');c.target=guide;c.forward_axis='FORWARD_X';c.up_axis='UP_Z';c.use_fixed_location=True;c.use_curve_follow=True
 offset=(i-1.5)*24.32 if i<4 else 0
 drive(c,'offset_factor','%.9f+%.9f*sin('%(.5+offset/length,.5-65/length)+phase+')',[('s','Train')])
for o in sc.objects:
 if o.name.startswith('Zuglicht'):
  q=1 if o.location.y>0 else -1
  o.parent=cars[-1 if q>0 else 0];o.location=(q*12.98,0,1.89)
  o.rotation_euler=V((q,0,-.139)).to_track_quat('-Z','Y').to_euler()
  for f in o.data.animation_data.drivers:f.driver.expression='d*d*v*1400*(%d*cos(%s)>0)'%(q,phase)
for k in ['locofront','locoback']:
 for f in M[k].node_tree.animation_data.drivers:
  if 'cos(' in f.driver.expression:f.driver.expression=f.driver.expression.replace('cos((frame-1)*s*.005454153912)','cos('+phase+')')
for i,pos in enumerate(lamps):obj('Laterne Südost %03d'%i,bpy.data.lights['Laterne • 2700 K'],'Licht / Straßen').location=pos
stadium=lampdata('Flutlicht • GSV','SPOT','fff1db',34500,'Landmarks',1.33,91)
stadium.cutoff_distance=100
for pos,aim in spots:point(obj('Flutlicht',stadium,'Sportpark'),pos,aim)
terrace=lampdata('Gartenlicht','POINT','ffbe75',186,'Landmarks',.4)
for pos in patio:obj('Biergarten',terrace,'Gravenberg').location=pos
for x,y in [(86,-519),(88,-510),(91,-498),(97,-526),(102,-556)]:
 point(obj('Fassadenlicht',bpy.data.lights['Burg • Strahler'],'Gravenberg'),(x,y,7.67),(x+2.7,y,12))
cu=bpy.data.curves.new('Hotelschild','FONT');cu.body='H O T E L    G R A V E N B E R G';cu.font=bpy.data.fonts['Georgia Regular'];cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.01;cu.materials.append(M['cream'])
o=obj('Gravenberg • Schriftzug',cu,'Gravenberg');o.location=sign;o.rotation_euler=(pi/2,0,atan2(28.42,6.69)+pi);bpy.context.view_layer.update();cu.size*=5.85/o.dimensions.x
vehicle_code=(nord/'vehicles.py').read_text()
exec(vehicle_code[vehicle_code.index('def floorZ'):vehicle_code.index('for i,(x,y,a) in enumerate(parked)')])
models=sorted([o for o in sc.objects if o.name.startswith('Parken ')],key=lambda o:o.name)[:15]
for i,(x,y,a) in enumerate(parked+parking):
 o=obj('Parkplatz %03d'%i,models[(7*i+2)%15].data,'Verkehr / Parken')
 o.location=(x,y,floorZ(x,y)+(.165 if i<len(parked) else .055));o.rotation_euler=(0,-atan((floorZ(x+cos(a),y+sin(a))-floorZ(x-cos(a),y-sin(a)))/2),a)
for i in range(42):
 data=np.array([a[1:] for a in trees if a[0]==i],dtype='f')
 if not len(data):continue
 me=bpy.data.meshes.new('Standorte • Südost');me.vertices.add(len(data));me.vertices.foreach_set('co',data[:,:3].copy().ravel())
 sizes=data[:,[3,3,4]].copy();angles=np.zeros_like(sizes);angles[:,2]=data[:,5]
 for tag,vals in [('Dimensions',sizes),('Yaw',angles)]:
  attr=me.attributes.new(tag,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',vals.ravel())
 ob=obj('Wald • %02d'%i,me,'Grün • nDOM')
 ob.modifiers.new('Anpflanzung','NODES').node_group=bpy.data.node_groups['Pflanzung %02d'%i]
print('Rolling stock and planting ready',flush=True)
for piece in collections['Manufaktur'].objects:
 if piece.name.startswith('Nussbaum'):
  for v in piece.data.vertices:
   v.co.x+=copysign(115,v.co.x);v.co.y+=copysign(230,v.co.y)
  piece.data.update();piece.location.x+=115;piece.location.y-=230
 elif piece.location.y < -365:piece.location.x+=115;piece.location.y-=460
 elif piece.location.x>495:piece.location.x+=230;piece.location.y-=230
sc.objects['Reflex'].location+=V((230,-230,0))
for name in ['Geobasis NRW • DGM1 & DOP','Schnittkante']:
 sc.objects[name].name='previous '+name
code=src[src.index('Y,X=np.mgrid'):src.index('# Display case')].replace('-361:-1','-821:-1').replace('-1080:491','-1080:721').replace('1571','1801').replace('1572','1802').replace('1080,360','1080,820').replace('1570,1960','1800,2420')
exec(code)
del v,loops,ids,X,Y,a
for name in ['Geobasis NRW • DGM1 & DOP','Schnittkante']:
 bpy.data.objects.remove(sc.objects['previous '+name],do_unlink=True)
tex=next(n for n in M['turf'].node_tree.nodes if n.type=='TEX_IMAGE')
tex.image=bpy.data.images.load(str(root/'data/pasture.jpg'));tex.image.pack()
wide=sc.objects['01  •  Wiescheid']
point(wide,V((-180,390,-168))+(wide.location-V((-295,620,-140)))*1.208,(-180,390,-168))
wide.data.dof.focus_distance=8950
hotel=cam('10  •  Gravenberg',(113,-514,11),-63,32,226,116,.022)
sport=cam('11  •  Sportplatz',(242,-642,10),33,44,327,165,.022)
bend=cam('12  •  Südkurve',(207,-586,9),-19,47,675,384,.012)
for c in [hotel,sport,bend]:c.data.clip_start=1.5
sc['Gebiet']='358420–360220 E  •  5665380–5667800 N  |  ETRS89 / UTM 32N'
sc['Edition']='Wiescheid • Gravenberg'
sc.camera=bend
ctrl['Night']=0.;ctrl['Auto cycle']=True;ctrl.update_tag()
sc.frame_set(1004)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  s=a.spaces.active;s.camera=bend;s.shading.type='SOLID';s.shading.color_type='TEXTURE';s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=10;s.region_3d.view_camera_offset=(.08,0)
for frame in [1,289,577,1004]:
 sc.frame_set(frame)
 print(frame,round(stadium.energy),[tuple(round(q,1) for q in o.matrix_world.translation) for o in cars],flush=True)
assert all((a.matrix_world.translation-b.matrix_world.translation).length>24 for a,b in zip(cars,cars[1:]))
print('Ready',len(sc.objects),flush=True)
if (root/'GUIDE.md').exists():
 t=bpy.data.texts['Wiescheid • START'];t.clear();t.write((root/'GUIDE.md').read_text())
bpy.ops.wm.save_as_mainfile(filepath=str(root.parent/'Wiescheid-Gravenberg.blend'),compress=True,relative_remap=False)
