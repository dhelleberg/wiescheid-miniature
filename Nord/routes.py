import pyproj,json,numpy as np,shapely as s,collections
T=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
d=json.load(open('data/osm.json'))['elements']
by=collections.defaultdict(list)
for e in d:
 a=e.get('tags',{})
 if not e.get('geometry'): continue
 l=s.LineString([T.transform(i['lon'],i['lat']) for i in e['geometry']]);l=s.transform(l,lambda arr:arr-[359500,5666200])
 if a.get('highway') in ['residential','primary','secondary','tertiary','unclassified'] or a.get('railway')=='rail':
  by[a.get('name',a.get('railway','-'))].append(l)
for name,lines in by.items():
 for l in s.get_parts(s.line_merge(s.MultiLineString(lines)).intersection(s.box(-1080,-360,490,1600))):
  if l.length>280:print(name,int(l.length),np.round(l.simplify(6).coords).astype(int).tolist()[:17])
