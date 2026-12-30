"""Remove internal trim that was added to the borders between roof planes."""
import bpy, numpy as np
from collections import Counter,defaultdict
from mathutils import Vector
from pathlib import Path
import math
scene=bpy.context.scene
def buildings():
 for o in scene.objects:
  if o.type=='MESH' and o.name.startswith(('Wiescheid /','Turmstraße /','Haus Graven /','Flugplatz /')) and 'gutter' in o.data.materials:
   yield o
roofmats={'slate','graphite','pewter','umber','ochre','tile','rust','zinc','felt','concrete','chalk','castleTile'}
def rods(me):
 xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
 counts=np.empty(len(me.polygons),dtype='i');me.polygons.foreach_get('loop_total',counts)
 idx=np.empty(len(me.loops),dtype='i');me.loops.foreach_get('vertex_index',idx)
 starts=np.cumsum(counts)-counts
 for i in np.flatnonzero(counts==6):
  if i<6 or any(counts[i-6:i]!=4):continue
  mat=me.materials[me.polygons[i].material_index].name
  if mat!='gutter' and mat not in roofmats:continue
  first=starts[i]
  cap=idx[first:first+6]
  if cap[0]<6 or cap[-1]!=cap[0]+5:continue
  if idx[first-24]!=cap[0]-6 or idx[first-21]!=cap[0]:continue
  pts=xyz[cap[0]-6:cap[0]+6].astype('d').reshape(2,6,3)
  a,b=pts.mean(axis=1)
  radius=np.linalg.norm(pts[0,0]-a)
  if min(abs(radius-size) for size in [.155,.115])>.00025:continue
  yield int(i),mat,a,b
def key(a,b):return tuple(sorted(tuple(np.rint(v*1000).astype(int)) for v in (a,b)))
def internal_trim(me):
 # A hipped roof has paired sloping edges. One tube is a perimeter fascia.
 tubes=list(rods(me))
 edges=Counter(key(a,b) for i,m,a,b in tubes)
 return [(i,key(a,b)) for i,m,a,b in tubes if m=='gutter' and abs(b[2]-a[2])>.075 and edges[key(a,b)]>1]
def clean():
 import bmesh
 changed=0;removed=0;seams=set()
 for ob in buildings():
  me=ob.data
  todo=internal_trim(me)
  if not todo:continue
  # The geometry writer creates two six-point rings, six sides and an end cap per tube.
  drop=set()
  for i,edge in todo:
   k=me.polygons[i].vertices[0]
   drop.update(range(k-6,k+6))
   seams.add(edge)
  old=len(me.polygons)
  bm=bmesh.new()
  try:
   bm.from_mesh(me);bm.verts.ensure_lookup_table()
   vertices=[bm.verts[i] for i in drop]
   assert len(vertices)==12*len(todo)
   assert all(f.material_index==me.materials.find('gutter') for v in vertices for f in v.link_faces)
   bmesh.ops.delete(bm,geom=vertices,context='VERTS')
   assert len(bm.faces)==old-7*len(todo)
   bm.to_mesh(me);me.update()
  finally:bm.free()
  changed+=1;removed+=len(todo)
 return (changed,removed,len(seams))
if __name__=='__main__':
 import sys
 print('Meshes / tubes / seams',clean(),flush=True)
 if '--save-test' in sys.argv:
  assert not any(internal_trim(o.data) for o in buildings())
  bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).parent/'tests'/'roof-fixed.blend'),compress=True,relative_remap=False)
