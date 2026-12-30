from lxml import etree as ET
import numpy as np,math,json,pyproj,pickle
def local(a):
 b=np.array(a,float)
 b[...,:2]=(b[...,:2])@np.array([[.9892,-.1464],[.1464,.9892]])
 return b
for b in ET.parse('workshop/data/359_5666.gml').iter('{*}Building'):
 def polys(kind):
  for p in b.findall('.//{*}'+kind+'Surface//{*}exterior//{*}posList'):
   v=np.fromstring(p.text,sep=' ').reshape(-1,3)[:-1]-[359500,5666200,80]
   if len(v)>2:yield v
 roofs=list(polys('Roof'));walls=list(polys('Wall'))
 if not roofs:continue
 ar=np.vstack(roofs);x,y,h=ar.mean(0)
 st=b.findtext('.//{*}ThoroughfareName','');nr=b.findtext('.//{*}ThoroughfareNumber','')
 if 'Turmstra' not in st:continue
 print('Building',nr,ar.min(0).round(2),ar.max(0).round(2),'local',local(ar).min(0).round(2),local(ar).max(0).round(2),'foot',np.vstack(walls)[:,2].min())
 if nr.startswith('8'):
  for v in roofs:print('roof',np.round(local(v),2).tolist()[:15])
tr=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
osm=json.load(open('Nord/data/osm.json'))['elements']
for e in osm:
 a=e.get('tags',{})
 if not e.get('geometry') or a.get('name')!='Turmstraße':continue
 ar=local(np.array([tr.transform(p['lon'],p['lat']) for p in e['geometry']])-[359500,5666200])
 print(e['id'],ar.round(1).tolist()[:25])
