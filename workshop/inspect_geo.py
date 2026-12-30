from lxml import etree as ET
import glob, numpy as np, json, rasterio, pyproj,shapely as s,collections
from shapely.geometry import LineString,Polygon,box
from PIL import Image,ImageDraw
img=Image.open('data/DOP.jpg').resize((1470,1080));draw=ImageDraw.Draw(img)
t=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
area=box(-490,-360,490,360)
def tr(p):
 x,y=t.transform(p["lon"],p["lat"]);return x-359500,y-5666200
def px(p):return (p[0]+490)*1.5,(360-p[1])*1.5
for e in json.load(open("data/osm.json"))["elements"]:
 a=e.get('tags',{})
 if not e.get('geometry'): continue
 l=LineString([tr(p) for p in e['geometry']]).intersection(area)
 if l.is_empty:continue
 if 'highway' in a or 'railway' in a:
  for line in s.get_parts(l):
   draw.line(list(map(px,line.coords)),fill='cyan' if 'railway' in a else 'red' if a.get('name')=='Turmstraße' else 'yellow',width=2)
  if 'railway' in a or a.get('name')=='Turmstraße':print(l.simplify(1),a.get('bridge','-'))
 elif a.get('landuse') in ['meadow','farmland','grass','orchard']:
  for line in s.get_parts(l):draw.line(list(map(px,line.coords)),fill='white',width=2)
build=[]
for f in glob.glob('data/*.gml'):
 root=ET.parse(f)
 for b in root.iter('{*}Building'):
  pts=b.findall('.//{*}RoofSurface//{*}posList')
  if not pts:continue
  ar=np.vstack([np.fromstring(p.text,sep=' ').reshape(-1,3) for p in pts])-[359500,5666200,0]
  x,y,z=ar.mean(0)
  if abs(x)>490 or abs(y)>360:continue
  st=b.findtext('.//{*}ThoroughfareName','-')
  build.append((round(ar[:,2].max(),2),round(x),round(y),st,b.findtext('.//{*}ThoroughfareNumber','-'),b.findtext('.//{*}function','-')))
  if st=='Turmstraße':
   draw.text(px((x,y)),build[-1][-2],fill='red',stroke_width=1,stroke_fill='white')
print(len(build),sorted(build,reverse=True)[:8]);print(collections.Counter(p[-1] for p in build))
img.save('data/key.jpg',quality=92)
