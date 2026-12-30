"""Generate one continuous road network draped over the surveyed terrain grid."""
from pathlib import Path
import numpy as np
import shapely as sh
import pyproj, json
from scipy import ndimage
import pickle
from shapely import LineString, box
root=Path(__file__).resolve().parent
bounds=box(-1080,-820,720,1600)
widths={'primary':8.3,'primary_link':4.8,'residential':5.75,'service':3.7,'unclassified':5,'track':2.65,'living_street':4.45,'secondary':7.4,'tertiary':6.8}
tr=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
def get_lines():
 for e in json.load(open(root/'data/osm.json'))['elements']:
  a=e.get('tags',{})
  if 'highway' not in a or a.get('area')=='yes' or not e.get('geometry'): continue
  coords=np.array([tr.transform(p['lon'],p['lat']) for p in e['geometry']])-[359500,5666200]
  for l in sh.get_parts(LineString(coords).intersection(bounds)):
   if l.length>2:yield l,a
def union(seq):
 return sh.union_all(seq,grid_size=.001)
def clean(p):
 return sh.set_precision(p.buffer(0).simplify(.004),.001)
def soften(p,d):
 return clean(p.buffer(d,quad_segs=8).buffer(-d,quad_segs=8))
def make_layers():
 streets=[];alleys=[];paved=[];paths=[];center=[];mark=[];turm=[]
 for l,a in get_lines():
  kind=a['highway']
  w=widths.get(kind,1.65)
  if kind in ('cycleway','footway','path','track','steps','bridleway'):
   paths.append(l.buffer(w/2,quad_segs=5))
   continue
  road=l.buffer(w/2,quad_segs=8)
  if kind=='service':alleys.append(road);continue
  streets.append(road)
  if a.get('name')=='Turmstraße':turm.append(road.buffer(.25))
  if a.get('sidewalk')!='no':paved.append(l.buffer(w/2+1.52,quad_segs=8))
  if kind not in ('primary','secondary','tertiary','primary_link'):continue
  for d in np.arange(2,l.length-2,7):
   v=[l.interpolate(d+t).coords[0] for t in (-1.5,0,1.5)]
   center.append(LineString(v).buffer(.08,cap_style='flat'))
  for sign in (-1,1):
   mark.append(l.offset_curve(sign*(w/2-.26)).buffer(.0625,cap_style='flat'))
 # Rounding the concave corners leaves room for vehicles to turn at a T.
 main=soften(union(streets),1.85)
 asphalt=soften(union([main,*alleys]),.53)
 kerb=asphalt.buffer(.175,quad_segs=5).difference(asphalt).intersection(main.buffer(1.36))
 kerb=sh.set_precision(kerb,.001)
 paved=soften(union(paved),1.88).difference(asphalt.union(kerb))
 paths=union(paths).difference(union([paved,asphalt,kerb]))
 # Only keep white edge stripes where they still border the verge.
 paint=union([union(center),union(mark).intersection(asphalt.boundary.buffer(.46))]).intersection(asphalt)
 mats={'paint':paint,'curb':kerb,'paving':paved,'asphalt':asphalt.difference(paint),'grit':paths}
 layers={k:sh.set_precision(p.intersection(bounds),.001) for k,p in mats.items()}
 test=sh.Point(58.59269735915586,-74.15243706386536)
 print('Junction distance to curb',test.distance(layers['curb']))
 assert layers['asphalt'].contains(test) and test.distance(layers['curb'])>2.7
 for k,p in layers.items():
  assert p.is_valid,k
  print(k,round(p.area),flush=True)
  for other,q in layers.items():
   if k<other:
    overlap=p.intersection(q).area
    print(k,other,'overlap',round(overlap,5))
    assert overlap<.04,(k,other,overlap)
 return layers,union(turm)
def parts(g):
 return [p for p in sh.get_parts(g) if p.geom_type=='Polygon' and p.area>1e-6]
def grid(g):
 # Clip the planar layers against the metre grid before lifting their vertices.
 # Full cells remain quads, cells containing a boundary use constrained triangles.
 tiles=[]
 g=sh.set_precision(g,0)
 for u in range(-1080,720,48):
  strip=g.intersection(box(u,-820,u+48,1600))
  if strip.is_empty:continue
  for v in range(-820,1600,48):
   p=strip.intersection(box(u,v,u+48,v+48))
   if p.area<=1e-6:continue
   x,y,X,Y=p.bounds
   i,j=np.mgrid[int(np.floor(x)):int(np.ceil(X)),int(np.floor(y)):int(np.ceil(Y))]
   cells=sh.box(i.ravel(),j.ravel(),i.ravel()+1,j.ravel()+1)
   sh.prepare(p)
   inner=sh.contains_properly(p,cells)
   if inner.any():tiles.append((4,sh.get_coordinates(cells[inner]).reshape(-1,5,2)[:,:4].copy()))
   touch=cells[~inner & sh.intersects(p,cells)]
   if len(touch):
    cut=sh.intersection(p,touch)
    cut=cut[sh.area(cut)>1e-8]
    if len(cut):
     triangles=sh.get_parts(sh.constrained_delaunay_triangles(cut))
     if len(triangles):tiles.append((3,sh.get_coordinates(triangles).reshape(-1,4,2)[:,:3].copy()))
 return tiles
def surface(p,height,D,wall):
 result=[]
 caparea=0
 for n,f in grid(p):
  f=np.rint(f*1e5).astype('int64')
  e=f[:,1]-f[:,0];h=f[:,2]-f[:,0]
  cross=e[:,0]*h[:,1]-e[:,1]*h[:,0]
  caparea+=np.abs(cross).sum()*1e-10*(.5 if n==3 else 1)
  f[cross<0]=f[cross<0,::-1]
  result.append((n,f[cross!=0]))
 if not result:return
 assert abs(p.area-caparea)<.2,(p.area,caparea)
 sizes=np.concatenate([np.full(len(f),n,'i') for n,f in result])
 xy=np.vstack([f.reshape(-1,2) for n,f in result])
 xy,indices=np.unique(xy,axis=0,return_inverse=True)
 xy=xy/1e5
 indices=indices.ravel().astype('i')
 coords=np.array([1600-xy[:,1],xy[:,0]+1080])
 ground=ndimage.map_coordinates(D,coords,order=1,mode='nearest')
 verts=np.column_stack([xy,ground+height])
 if wall:
  start=np.cumsum(sizes)-sizes
  end=np.roll(indices,-1);end[start+sizes-1]=indices[start]
  keys=indices.astype('int64')*len(xy)+end
  rev=end.astype('int64')*len(xy)+indices
  outside=~np.isin(keys,rev,kind='sort')
  a,b=indices[outside],end[outside]
  src,link=np.unique(np.r_[a,b],return_inverse=True)
  c,d=np.split(link+len(verts),2)
  bottom=verts[src].copy();bottom[:,2]=ground[src]-.026
  verts=np.vstack([verts,bottom]);indices=np.r_[indices,np.column_stack([b,a,c,d]).ravel()].astype('i')
  sizes=np.r_[sizes,np.full(len(a),4,'i')]
 return (verts.astype('f'),sizes,indices)
def generate(D):
 layers,hero=make_layers()
 result={}
 for m,p in layers.items():
  for tag,poly in [('Turmstraße',hero.intersection(p)),('Asphalt & Pflaster',p.difference(hero))] if m in ('curb','asphalt') else [('Asphalt & Pflaster',p)]:
   if not poly.area:continue
   h={'asphalt':.135,'grit':.085,'paint':.135,'paving':.202,'curb':.215}[m]
   print('Meshing',tag,m,flush=True)
   item=surface(poly,h,D,m in ('curb','paving','grit'))
   if item:result[tag,m]=item
 return result
def build(D):
 patches=generate(D)
 print('Patches',[(key,len(vals[1])) for key,vals in patches.items()])
 np.savez(root/'data/streets.npz',**{tag+'|'+m+'|'+str(i):v for (tag,m),values in patches.items() for i,v in enumerate(values)})

if __name__=='__main__':
 with open(root/'data/model.bin','rb') as f:build(pickle.load(f)[1])
