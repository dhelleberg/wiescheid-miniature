from lxml import etree as ET
import numpy as np,math,json,pyproj,pickle
def local(a):
 b=np.array(a,float)
 b[...,:2]=(b[...,:2]-[-395,784])@np.array([[.83865,.54464],[-.54464,.83865]])
 return b
for b in ET.parse('../workshop/data/359_5666.gml').iter('{*}Building'):
 def polys(kind):
  for p in b.findall('.//{*}'+kind+'Surface//{*}exterior//{*}posList'):
   v=np.fromstring(p.text,sep=' ').reshape(-1,3)[:-1]-[359500,5666200,80]
   if len(v)>2:yield v
 roofs=list(polys('Roof'));walls=list(polys('Wall'))
 if not roofs:continue
 ar=np.vstack(roofs);x,y,h=ar.mean(0)
 if not (-436<x<-362 and 750<y<820):continue
 print('Building',x,y,h,'foot',np.vstack(walls)[:,2].min())
 for v in roofs:print('roof',np.round(local(v),1).tolist()[:15])
tr=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
osm=json.load(open('../Nord/data/osm.json'))['elements']
for e in osm:
 a=e.get('tags',{})
 if not e.get('geometry'):continue
 ar=local(np.array([tr.transform(p['lon'],p['lat']) for p in e['geometry']])-[359500,5666200])
 if not (np.abs(ar)<28).all(1).any():continue
 print(e['id'],a.get('name',''),a.get('highway',a.get('building','')),ar[(np.abs(ar)<45).all(1)].round(1).tolist()[:18])
