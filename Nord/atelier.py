import bpy,mathutils, bmesh, pickle, random, os, sys, numpy as np
from math import *
from mathutils import Vector
from pathlib import Path
root=Path(__file__).parent.resolve()
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Wiescheid • Haus Graven'
random.seed(521);r=random.uniform
rng=np.random.default_rng(42)
V=Vector
collections={}
def group(k):
 if k not in collections:
  c=collections[k]=bpy.data.collections.new(k);sc.collection.children.link(c)
 return collections[k]
def obj(name,data,g):
 ob=bpy.data.objects.new(name,data);group(g).objects.link(ob);return ob
def color(h):
 return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(h))+(1.,)
pal=dict(castleTile='655450',masonry='b28261',hangar='d2cbbb',lawn0='89934e',lawn1='858f4c',moat='254244',reed='737d3c',lamp='fce0a7',coach='344351',locofront='fffcf2',locoback='d12116',hedge='475c28',chaff='c49251',stubble='aa783f',lavender='935db1',skin='db9b74',zinc='999896',amber='d8aa64',asphalt='777777',ballast='81776d',bark='554233',blush='f58991',chalk='f6f1e4',clay='cc875f',clinker='a3533e',concrete='bcb6a6',cream='ffeccf',curb='c9c4b8',felt='746d66',forest='255948',glass='314857',graphite='403e40',grit='c0ab83',gutter='554e47',hay='d9a04e',honey='efc281',ivory='f0e2c6',leaf='598039',mustard='eda52f',navy='254563',ochre='cc5a32',oxblood='873636',paint='faf5ec',paving='b7aca0',pewter='716e71',poppy='db3234',rubber='211c1c',rust='ac4531',sheen='73858b',signal='ef141b',silver='d3cfc6',slate='55545b',solar='213345',steel='a19e94',stone='847465',straw='a47834',taupe='d7b79a',tile='b45032',trim='fcf5e8',umber='6f554b',wild='ffdf70',wire='312e2b',wood='ac8961',walnut='7e472b',ebony='3f2019',brass='e7b662',black='242522',table='303939',earth='65432a',soil='443121',engraved='34271c',turf='789452')
M={}
def newmat(k,h,rough=.75,metal=0):
 m=M[k]=bpy.data.materials.new(k);m.use_nodes=True;m.diffuse_color=color(h)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 return m,bs
def add(m,t,x,y):
 n=m.node_tree.nodes.new('ShaderNode'+t);n.location=(x,y);return n
def join(m,s,i):m.node_tree.links.new(s,i)
def noise(m,bs,h,scale,strength=.35,bump=.04,stretch=None):
 co=add(m,'TexCoord',-1150,80).outputs['Object']
 if stretch:
  v=add(m,'VectorMath',-935,80);v.operation='MULTIPLY';v.inputs[1].default_value=stretch;join(m,co,v.inputs[0]);co=v.outputs[0]
 n=add(m,'TexNoise',-695,50);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.69;join(m,co,n.inputs[0])
 if h:
  cr=add(m,'ValToRGB',-425,180);c=np.array(color(h))
  for q,power,pos in zip(cr.color_ramp.elements,[1-strength,1+strength],[.28,.72]):
   q.color=tuple(np.minimum(c[:3]*power,1))+(1,);q.position=pos
  join(m,n.outputs[0],cr.inputs[0]);join(m,cr.outputs[0],bs.inputs['Base Color'])
 if bump:
  b=add(m,'Bump',-365,-180);b.inputs['Strength'].default_value=.48;b.inputs['Distance'].default_value=bump;join(m,n.outputs[0],b.inputs['Height']);join(m,b.outputs[0],bs.inputs['Normal'])
 return n
for k,h in pal.items():
 metal={'brass':.76,'zinc':.29,'gutter':.32,'silver':.38,'steel':.64}.get(k,0)
 m,bs=newmat(k,h,.29 if k in ['solar','glass','sheen','brass','signal','steel'] else .46 if k in ['ebony','walnut'] else .79,metal)
 if k in ('graphite','slate','pewter','umber','ochre','tile','rust','clinker','felt','zinc'):
  noise(m,bs,h,2,.37,.09,(1,1,2.4))
 if k in ('ballast','asphalt','grit','earth','soil','table','paving'):noise(m,bs,h,2.6 if k!='table' else .032,.52 if k!='table' else .16,.16)
 if k in ('walnut','ebony'):noise(m,bs,h,1,.76,.14,(.022,.019,.48))
 if k=='brass':noise(m,bs,h,2,.23,.012,(.08,.1,3))
 if k=='turf':
  p=add(m,'TexImage',-625,420);p.image=bpy.data.images.load(str(root/'data/pasture.jpg'));p.image.pack();join(m,p.outputs[0],bs.inputs['Base Color'])
  noise(m,bs,None,3,.44,.28)
def mesh(name,verts,loops,start,keys,indices):
 me=bpy.data.meshes.new(name)
 for key in keys:me.materials.append(M[key])
 me.vertices.add(len(verts));me.vertices.foreach_set('co',np.asarray(verts,'f').ravel())
 me.loops.add(len(loops));me.loops.foreach_set('vertex_index',np.asarray(loops,'i').ravel())
 me.polygons.add(len(start));me.polygons.foreach_set('loop_start',np.asarray(start,'i'))
 if indices is not None:me.polygons.foreach_set('material_index',np.asarray(indices,'i'))
 me.update(calc_edges=True);return me
def simple(name,v,f,keys,indices=None):
 return mesh(name,v,[i for a in f for i in a],np.cumsum([0]+[len(a) for a in f[:-1]]),keys,indices)
C,D,trees,lamps,parked,paths=pickle.load(open('data/model.bin','rb'))
for g,entry in C.items():
 me=mesh(g,*entry);ob=obj(g,me,g.split(' / ')[0])
 if 'Regionalzug' in g or 'Kraftwagen' in g:
  mod=ob.modifiers.new('Lack','BEVEL');mod.width=.093;mod.segments=3
del C
# Filter duplicated trim on shared sloping edges, including cached Turmstraße meshes.
import runpy
runpy.run_path(str(root/'roof_trim.py'))['clean']()
runpy.run_path(str(root/'install_streets.py'))['install']()
print('Town ready',flush=True)
Y,X=np.mgrid[1600:-361:-1,-1080:491]
v=np.stack((X,Y,D),axis=-1).reshape(-1,3)
ids=np.arange(len(v)).reshape(D.shape);a=ids[:-1,:-1].ravel()
loops=np.stack((a,a+1571,a+1572,a+1),axis=1).ravel()
me=mesh('DGM1 • 1 m',v,loops,np.arange(0,len(loops),4),['turf'],None)
me.polygons.foreach_set('use_smooth',np.ones(len(a),dtype=bool))
uv=me.uv_layers.new();uv.data.foreach_set('uv',np.asarray((v[loops,:2]+[1080,360])/[1570,1960],'f').ravel())
obj('Geobasis NRW • DGM1 & DOP',me,'Landschaft')
boundary=v[np.concatenate((ids[0,:-1],ids[:-1,-1],ids[-1,::-1],ids[-2:0:-1,0]))]
ps=[];fs=[];mi=[]
for A,B in zip(boundary,np.roll(boundary,-1,axis=0)):
 for i,(p,q) in enumerate([(0,.85),(.85,1.56),(1.56,99)]):
  a=len(ps);ps.extend([(x,y,max(-27.4,h-u)) for (x,y,h),u in [(A,p),(B,p),(B,q),(A,q)]]);fs.append((a,a+1,a+2,a+3));mi.append(i)
obj('Schnittkante',simple('Bodenprofil',ps,fs,['leaf','soil','earth'],mi),'Landschaft')
# Display case
def block(name,mat,x,y,z,w,d,h,b=.0):
 bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
 for p in bm.verts:p.co.x*=w;p.co.y*=d;p.co.z*=h
 me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(M[mat])
 o=obj(name,me,'Manufaktur');o.location=(x,y,z)
 if b:
  mod=o.modifiers.new('Kanten','BEVEL');mod.width=b;mod.segments=5;mod.harden_normals=True
 return o
block('Ateliertisch','table',0,0,-78,15000,15000,8)
for k,(z,w,h,b,m) in enumerate([(-59,994,10,3.8,'ebony'),(-52,1005,7,2.6,'walnut'),(-48,1001,1.4,.38,'brass'),(-34,997,28,2.7,'walnut'),(-21,1000,1.6,.38,'brass'),(-18.5,1004,4.4,1.7,'ebony'),(-16.9,987,2.7,1,'walnut')]):
 block('Nussbaum • %02d'%k,m,-295,620,z-10,w+590,w+980,h,b)
block('Schild • Fassung','ebony',0,-370.2,-34,275,4,36,1.4)
block('Schild • Messing','brass',0,-372.3,-34,270,2,33,.88)
for x in (-125,125):
 for z in (-42.5,-25.5):
  block('Schlitz','engraved',x,-373.85,z,2.4,.6,.37,.14)
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=8,radius=1.88);me=bpy.data.meshes.new('Stift');bm.to_mesh(me);bm.free();me.materials.append(M['brass']);o=obj('Messingstift',me,'Manufaktur');o.location=(x,-373.15,z);o.scale.y=.35
def label(name,width,z,spacing,font):
 cu=bpy.data.curves.new(name,'FONT');cu.body=name;cu.align_x='CENTER';cu.align_y='CENTER';cu.space_character=spacing;cu.size=16;cu.extrude=.12;cu.resolution_u=10
 cu.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/'+font);cu.font.pack();cu.materials.append(M['engraved'])
 o=obj(name,cu,'Manufaktur');o.location=(0,-373.4,z);o.rotation_euler.x=pi/2;bpy.context.view_layer.update();cu.size*=width/o.dimensions.x
label('WIESCHEID',166,-28.3,1.35,'Georgia.ttf')
label('LANGENFELD    •    TURMSTRASSE',156,-43.25,1.31,'GillSans.ttc')
for piece in collections['Manufaktur'].objects:
 if piece.location.y < -365:
  piece.location.x-=295;piece.location.z-=10
print('Landscape ready',flush=True)
# Procedural model trees in full 3D, repeated as linked instances on surveyed points
basegreens=['6d843b','688339','7a9137','536b30','456133','72813d','435e30','67833e','8a9137','506d3c','426635','8b963e','708533','677632','597136','54672e','597332','637736','8f963a','648536','536734','73923f','829238','647a2e','839934','94813b','395638','476036','405834','304d31','48623d','375c44','808b34','84943c','526e33','7f9436','717f31','425f2d','527737','657735','677930','62763b']
for i,h in enumerate(basegreens):
 m,bs=newmat('Laub %02d'%i,h,.86)
 noise(m,bs,h,9,.63,.08)
 # An extra tint on the tips of the crowns
 hi=tuple(min(1,a*b) for a,b in zip(color(h),(1.49,1.35,1.12,1)))
 mt,bt=newmat('Licht %02d'%i,h);mt.diffuse_color=hi;bt.inputs['Base Color'].default_value=hi
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
bm.verts.index_update();I=np.array([p.co[:] for p in bm.verts]);F=np.array([[p.index for p in f.verts] for f in bm.faces]);bm.free()
def tree(i):
 verts=[];faces=[];idx=[];shrub=i>=32;pine=26<=i<32
 def limb(A,B,r0,r1):
  n=len(verts)
  for p,rad in [(A,r0),(B,r1)]:
   for j in range(6):verts.append((p[0]+rad*cos(j*pi/3),p[1]+rad*sin(j*pi/3),p[2]))
  for j in range(6):faces.append((n+j,n+(j+1)%6,n+6+(j+1)%6,n+6+j));idx.append(0)
 def tuft(center,w,h,q,tip=False):
  P=I*rng.uniform(.78,1.19,(len(I),1))
  if pine:P[:,:2]*=(1-P[:,2:]*.44)
  P=P*[w,w,h]+center;n=len(verts)
  verts.extend(P);faces.extend(F+n);idx.extend([1+int(tip)]*len(F))
  # small sprays projected above the flocked core
  T=P[rng.integers(len(P),size=q)]
  flake=rng.normal(size=(q,3,3))*[w*.118,w*.14,h*.157]
  n=len(verts);verts.extend((T[:,None,:]+flake).reshape(-1,3));faces.extend(np.arange(n,n+q*3).reshape(q,3));idx.extend(rng.choice([1,1,1,2],q))
 limb((0,0,-.045),(.01,.02,.91),.063 if not shrub else .1,.011)
 if pine:
  for j in range(36):
   a=j*2.4;z=.18+j*.0218;w=(1-z)**.64
   tuft((.61*w*cos(a),.61*w*sin(a),z),.52*w,.12*w+.038,25)
  tuft((0,0,.92),.167,.14,30)
 elif shrub:
  for j in range(7):
   a=j*2.4
   tuft((.52*cos(a),.52*sin(a),r(.3,.55)),r(.42,.65),.37,16)
  tuft((0,0,.68),.61,.39,23)
 else:
  lo=r(.32,.54)
  for j in range(12):
   a=j*2.4;z=lo+(j/13)*(.89-lo);d=r(.46,.79)*(1-.32*j/13)
   p=V((d*cos(a),d*sin(a),z))
   limb((0,0,z*.45),p,.034,.009)
   tuft(p,r(.32,.48),r(.138,.205),78)
   for k in range(2):
    off=V((r(-.31,.31),r(-.31,.31),r(-.106,.151)))
    tuft(p+off,r(.137,.265),r(.078,.123),23,k==1 and j>6)
  tuft((0,0,.84),.55,.18,88)
 me=simple('Baumschule %02d'%i,verts,faces,['bark','Laub %02d'%i,'Licht %02d'%i],idx)
 me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));return me
def instance(i):
 data=np.array([a[1:] for a in trees if a[0]==i],dtype='f')
 if not len(data):return
 me=bpy.data.meshes.new('Standorte');me.vertices.add(len(data));me.vertices.foreach_set('co',data[:,:3].copy().ravel())
 sizes=data[:,[3,3,4]].copy();angles=np.zeros_like(sizes);angles[:,2]=data[:,5]
 for tag,vals in [('Dimensions',sizes),('Yaw',angles)]:
  attr=me.attributes.new(tag,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',vals.ravel())
 ob=obj(('Gebüsch' if i>=32 else 'Nadelbaum' if i>=26 else 'Laubbaum')+' %02d'%i,me,'Grün • nDOM')
 prototype=bpy.data.objects.new('Form %02d'%i,tree(i));prototype.use_fake_user=True
 group('Baumschule').objects.link(prototype);prototype.hide_render=True;prototype.hide_set(True)
 ng=bpy.data.node_groups.new('Pflanzung %02d'%i,'GeometryNodeTree')
 ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 def nd(t,x,y):
  o=ng.nodes.new(t);o.location=(x,y);return o
 ip=nd('NodeGroupInput',-400,210);op=nd('NodeGroupOutput',330,140)
 inst=nd('GeometryNodeInstanceOnPoints',40,140);info=nd('GeometryNodeObjectInfo',-400,-10)
 info.inputs['Object'].default_value=prototype
 # Lightweight silhouette for interactive playback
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
 ng.links.new(choose.outputs[0],inst.inputs['Instance']);ng.links.new(ip.outputs[0],inst.inputs['Points'])
 for tag,sock,y in [('Dimensions','Scale',-460),('Yaw','Rotation',-280)]:
  attr=nd('GeometryNodeInputNamedAttribute',-380,y);attr.data_type='FLOAT_VECTOR';attr.inputs['Name'].default_value=tag
  ng.links.new(attr.outputs['Attribute'],inst.inputs[sock])
 ng.links.new(inst.outputs[0],op.inputs[0]);mod=ob.modifiers.new('Anpflanzung','NODES');mod.node_group=ng
for i in range(len(basegreens)):instance(i)
print('Trees ready',flush=True)
# Photographic setup
def point(ob,pos,aim):
 ob.location=pos;ob.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
def cam(name,aim,az,el,distance,width,aperture):
 c=bpy.data.cameras.new(name);o=obj(name,c,'Atelier')
 az,el=radians(az),radians(el)
 point(o,V(aim)+V((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*distance,aim)
 c.clip_end=16000;c.clip_start=.4;c.lens=36*distance/width;c.dof.use_dof=True;c.dof.focus_distance=distance;c.dof.aperture_fstop=aperture;c.dof.aperture_blades=9
 return o
wide=cam('01  •  Wiescheid',(-295,620,-140),58,34,7400,2920,.0055)
close=cam('02  •  Turmstraße',(50,5,6),-23,30,296,106,.017)
track=cam('03  •  Regionalbahn',(401,39,16),57,25,412,145,.019)
sc.camera=wide
corner=cam('04  •  Gartentor',(44,9,5.6),6,32,122,54,.055)
sc.world=bpy.data.worlds.new('Himmel');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.get('Background');sky.inputs['Color'].default_value=(.69,.81,1,1);sky.inputs['Strength'].default_value=.50
def light(name,kind,pos,power,col,size):
 d=bpy.data.lights.new(name,kind);o=obj(name,d,'Atelier');point(o,pos,(0,0,0));d.energy=power;d.color=col
 if kind=='SUN':d.angle=radians(size)
 else:d.shape='DISK';d.size=size
light('Westsonne','SUN',(-900,-460,495),6.3,(1,.766,.49),4)
light('Lichtwanne','AREA',(-520,540,1840),10400000,(1,.91,.73),1080)
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.sample_clamp_indirect=3.0
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.08
sc.render.resolution_x=2800;sc.render.resolution_y=1960;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.filepath='//renders/Wiescheid-Nord-'
sc.render.film_transparent=False
# Street blade on a post next to the junction
def sign(x,y,z,angle):
 for name,mat,w,d,h,H in [('Pfosten','zinc',.085,.085,3.54,z+1.77),('Rahmen','trim',2.94,.11,.64,z+3.18),('Emaille','navy',2.85,.13,.56,z+3.18)]:
  o=block(name,mat,x,y,H,w,d,h,.025);o.rotation_euler.z=angle
 cu=bpy.data.curves.new('Turmstraße','FONT');cu.body='Turmstraße';cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.455;cu.extrude=.004;cu.resolution_u=6
 cu.materials.append(M['trim']);o=obj('Turmstraße • Straßenschild',cu,'Turmstraße');o.location=(x+sin(angle)*.072,y-cos(angle)*.072,z+3.18);o.rotation_euler=(pi/2,0,angle)
sign(40,7.33,float(D[1593,1120]),.146)
sign(-83.6,-11.3,float(D[1611,996]),.146)
sc['Sources']='Geobasis NRW • LoD2, DGM1, nDOM50, DOP | Contains modified Copernicus Sentinel data 2025 | © OpenStreetMap contributors, ODbL https://www.openstreetmap.org/copyright'
sc['Coordinates']='ETRS89 / UTM 32N • centre 359500 E, 5666200 N • Z origin 80 m NHN • 1 unit = 1 m'
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   s=a.spaces.active;s.clip_end=16000;s.clip_start=.5;s.overlay.show_overlays=False;s.shading.color_type='MATERIAL';s.shading.light='STUDIO';s.shading.show_cavity=True;s.shading.cavity_type="SCREEN";s.shading.color_type="TEXTURE";s.region_3d.view_distance=2770;s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=20
exec((root/'lighting.py').read_text())
exec((root/'vehicles.py').read_text())
exec((root/'aviation.py').read_text())
exec((root/'finish.py').read_text())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root.parent/'Wiescheid-Nord.blend'),compress=True)
