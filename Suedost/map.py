import pyproj,json,numpy as np,shapely as sh
from PIL import Image
t=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
e0=json.load(open('../Nord/data/osm.json'))['elements']
ways={e['id']:e for e in e0 if e.get('geometry')}
for k in ['south','east']:
 d=json.load(open('data/'+k+'.json'))['elements']
 nodes={n['id']:{'lat':n['lat'],'lon':n['lon']} for n in d if n['type']=='node'}
 for e in d:
  if e['type']=='way' and e.get('tags') and e['id'] not in ways:
   e['geometry']=[nodes[i] for i in e['nodes']];ways[e['id']]=e
rails=[]
for i,e in ways.items():
 a=e.get('tags',{});p=e['geometry']
 ar=np.array([t.transform(i['lon'],i['lat']) for i in p])-[359500,5666200]
 if a.get('railway')=='rail':
  rails.append(sh.LineString(ar))
 if i in (89495546,137399959) or (a.get('leisure')=='pitch' and 170<ar[0,0]<300 and ar[0,1]<-520):print(i,a,ar.round(1)[:18])
for l in sh.get_parts(sh.line_merge(sh.MultiLineString(rails)).intersection(sh.box(-1080,-820,720,1600))):print(round(l.length),np.round(l.simplify(1).coords,1).tolist()[:20])
json.dump({'elements':list(ways.values())},open('data/osm.json','w'))
for k in ['../Nord/data/DOP.jpg','data/east.jpg','data/south.jpg','data/landmarks.jpg']:
 im=Image.open(k);print(k,im.size)
