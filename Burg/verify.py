import bpy,numpy as np
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
o=sc.objects
assert len([c for c in o if c.type=='CAMERA'])==15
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
