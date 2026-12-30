import pyproj,json,glob,numpy as np, rasterio, shapely as sh
from lxml import etree as ET
T=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
d=json.load(open('data/map.json'))['elements'];nodes={e['id']:{'lat':e['lat'],'lon':e['lon']} for e in d if e['type']=='node'}
ways={e['id']:e for e in json.load(open('../workshop/data/osm.json'))['elements'] if e['type']=='way'}
for e in d:
 if not 'nodes' in e or not 'tags' in e:continue
 a=e['tags'];e['geometry']=[nodes[i] for i in e['nodes']];ways[e['id']]=e
 p=[T.transform(i['lon'],i['lat']) for i in e['geometry']];x,y=zip(*p);L=sh.LineString(np.array(p)-[359500,5666200])
 if 'aeroway' in a or ('historic' in a and L.distance(sh.Point(-400,780))<120) or (a.get('natural')=='water' and L.distance(sh.Point(-400,780))<120) or ('railway' in a and L.bounds[2]<510 and L.bounds[1]<1600):
  print(e['id'],str(a)[:160],np.round(L.simplify(6).coords).astype(int).tolist()[:17])
json.dump({'elements':list(ways.values())},open('data/osm.json','w'))
for file in glob.glob('../workshop/data/*5666.gml')+glob.glob('data/*.gml'):
 for b in ET.parse(file).iter('{*}Building'):
  pts=b.findall('.//{*}RoofSurface//{*}posList')
  if not pts:continue
  ar=np.vstack([np.fromstring(p.text,sep=' ').reshape(-1,3) for p in pts])-[359500,5666200,80]
  x,y,z=ar.mean(0)
  if (abs(x+400)<60 and abs(y-780)<65) or (abs(x+270)<90 and abs(y-1110)<80):
   print('building',b.findtext('.//{*}ThoroughfareName','-'),b.findtext('.//{*}ThoroughfareNumber','-'),ar.min(0).round(2),ar.max(0).round(2))
   if y<850:
    for pt in pts:print((np.fromstring(pt.text,sep=' ').reshape(-1,3)[:-1]-[359500,5666200,80]).round(1).tolist()[:7])
