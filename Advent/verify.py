import bpy,numpy as np
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
o=sc.objects
assert len([c for c in o if c.type=='CAMERA'])==20
assert len(bpy.data.scenes)==1
assert sc.camera.name=='20  •  Beide Orte'
for key in ('Burg • Bruchstein','Advent • Adventshof','Advent • Turmstraße 8'):
 assert not o[key].hide_render and o[key].visible_get()
print(sc.name,sc.camera.name,sc.frame_current)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
train=[o['Regionalbahn / Wagen %d'%i] for i in range(1,5)]
cars=[c for c in o if c.name.startswith('Fahrt ')]
roads=[o['Straßen / '+tag] for tag in ('Asphalt & Pflaster','Turmstraße')]
trees=[(a.data,BVHTree.FromObject(a,bpy.context.evaluated_depsgraph_get())) for a in roads]
def surface(x,y):
 for me,t in trees:
  co,no,idx,d=t.ray_cast((x,y,100),(0,0,-1),200)
  if idx is not None:return me.materials[me.polygons[idx].material_index].name,co.z
 return '',0
for p in [(58.59,-74.15),(45.45,4.2),(-89.18,-15.74),(221,33)]:assert surface(*p)[0]=='asphalt'
print('Road junctions OK',flush=True)
dist=[];p=[];err=[]
for f in range(1,1153):
 sc.frame_set(f)
 pts=np.array([list(a.matrix_world.translation) for a in train])
 dist.extend(np.linalg.norm(np.diff(pts,axis=0),axis=1));p.extend(pts)
 if f in (1,83,577,900,1004,1152):
  for car in cars:
   x,y,z=car.matrix_world.translation
   m,h=surface(x,y)
   if m not in ('asphalt','paint') or abs(z-h-.04)>.032:err.append((car.name,f,m,z-h))
  print(f,round(bpy.data.lights['Flutlicht • GSV'].energy),flush=True)
print('Rolling stock',min(dist),max(dist),np.min(p,axis=0),np.max(p,axis=0))
print('Road samples',len(cars)*6,'outside',err[:5])
print('invalid',[(a.name,f.data_path) for a in o if a.animation_data for f in a.animation_data.drivers if not f.driver.is_valid])
assert min(dist)>24 and max(dist)<24.5
c=o['00  |  WIESCHEID  •  Control']
lamps=[a.data for a in bpy.data.collections['Weihnachtshaus'].objects if a.type=='LIGHT']
count=sum(a.get('LEDs',0) for a in o)
print('Advent',len(lamps),'lamps', count,'LEDs')
assert count>30000
def evaluate(f):
 c.update_tag();sc.frame_set(f)
 return np.array([a.energy for a in lamps])
full=evaluate(577)
assert full.min()>0 and np.allclose(full,evaluate(289)) and np.allclose(full,evaluate(864))
assert not evaluate(1).any()
for key in ['Garden lights','Roof lights','Snowflakes','Courtyard lights','Weihnachtshaus']:
 c[key]=0.
 pwr=evaluate(577)
 for m in bpy.data.materials:
  if m.name.startswith('LED • '):
   strength=m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value
   assert (strength==0)==(key=='Weihnachtshaus' or m.name.endswith(key)),(m.name,strength)
 if key=='Weihnachtshaus':assert not pwr.any()
 c[key]=1.
assert np.allclose(full,evaluate(577))
assert not err
print('Dusk, night, dawn, day and dimmer tests OK')
