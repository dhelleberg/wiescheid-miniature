"""Install continuous road surfaces in Blender. Retain the existing lamp hardware."""
import bpy
import numpy as np
from pathlib import Path
root=Path(__file__).parent
def hardware(me):
 # The road objects also contain the lamp stems, housings and lenses.
 loc=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',loc.ravel())
 counts=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_total',counts)
 indices=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',indices)
 mat=np.empty(len(counts),'i');me.polygons.foreach_get('material_index',mat)
 names=[m.name for m in me.materials]
 out=[]
 for key in ('lamp','graphite','gutter'):
  which=(mat==names.index(key))
  mask=np.repeat(which,counts)
  vertices,loops=np.unique(indices[mask],return_inverse=True)
  out.append((key,loc[vertices],counts[which],loops.ravel().astype('i')))
 return out

def assemble(old,tag,parts):
 data=hardware(old)
 for (zone,key),triple in parts.items():
  if zone==tag:data.append((key,*triple))
 me=bpy.data.meshes.new(old.name+' • Joined')
 vertices=[];sizes=[];loops=[];materials=[]
 n=0
 for i,(key,xyz,counts,idx) in enumerate(data):
  me.materials.append(bpy.data.materials[key])
  vertices.append(xyz);loops.append(idx+n);sizes.append(counts);materials.append(np.full(len(counts),i,'i'))
  n+=len(xyz)
 verts=np.vstack(vertices);loops=np.concatenate(loops);counts=np.concatenate(sizes);mat=np.concatenate(materials)
 assert np.isfinite(verts).all() and len(loops)==counts.sum() and loops.max()<len(verts)
 me.vertices.add(len(verts));me.vertices.foreach_set('co',verts.ravel())
 me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
 me.polygons.add(len(counts));me.polygons.foreach_set('loop_start',np.cumsum(counts,dtype='i')-counts)
 me.polygons.foreach_set('material_index',mat)
 me.polygons.foreach_set('use_smooth',np.isin(mat,[i for i,(key,*_) in enumerate(data) if key in ['paint','asphalt']]))
 me.update(calc_edges=True)
 changed=me.validate(verbose=False)
 print(tag,'validation corrections',changed, 'faces',len(me.polygons))
 assert not me.validate() and len(me.polygons)>=len(counts)-8
 assert [(k,len(c)) for k,_,c,_ in hardware(me)]==[(k,len(c)) for k,_,c,_ in data[:3]]
 return me

def install():
 with np.load(root/'data'/'streets.npz',allow_pickle=False) as archive:
  parts={tuple(k.split('|')[:2]):[archive[k[:-1]+str(i)] for i in range(3)] for k in archive.files if k.endswith('|0')}
 scene=bpy.context.scene
 objects=[scene.objects['Straßen / '+tag] for tag in ['Asphalt & Pflaster','Turmstraße']]
 assert all(o.mode=='OBJECT' for o in objects)
 new=[assemble(o.data,o.name.split(' / ')[1],parts) for o in objects]
 for o,me in zip(objects,new):
  o.data=me
  o['Construction']='Joined pavement and kerbs • terrain grid • OSM road widths'
 bpy.context.view_layer.update()
if __name__=='__main__':
 install()
 bpy.ops.wm.save_as_mainfile(filepath=str(root/'tests'/'street-fixed.blend'),compress=True,relative_remap=False)
