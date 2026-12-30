from lxml import etree as ET
import glob, numpy as np, json, rasterio, pyproj, shapely as sh, collections, pickle, random, cv2
from shapely.geometry import LineString,Polygon,Point,box
from scipy import ndimage as ndi
from math import *
from PIL import Image
random.seed(317)
R=random.uniform
pick=random.choice
rng=np.random.default_rng(311)
C=collections.defaultdict(lambda:[[],[],[],[]])
def face(g,m,P):
 v,f,ms,idx=C[g]
 if len(P)<3:return
 f.append(tuple(range(len(v),len(v)+len(P))))
 v.extend(P);ms.append(m)
def block(g,m,x,y,z,w,d,h,a=0):
 c,s=cos(a),sin(a);i,j=c*w/2,s*w/2;k,l=-s*d/2,c*d/2
 v,f,ms,_=C[g];q=len(v)
 for H in (z-h/2,z+h/2):v.extend(((x-i-k,y-j-l,H),(x+i-k,y+j-l,H),(x+i+k,y+j+l,H),(x-i+k,y-j+l,H)))
 f.extend(tuple(q+n for n in p) for p in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)));ms.extend([m]*6)
def rod(g,m,A,B,r,sides=5,top=None):
 x,y,z=A;u,v,w=B;u-=x;v-=y;w-=z;D=hypot(u,v);L=hypot(D,w)
 if L<.001:return
 i,j=(-v/D,u/D) if D else (1,0)
 verts,faces,ms,_=C[g];q=len(verts)
 for pt,radius in [(A,r),(B,r if top is None else top)]:
  for n in range(sides):
   a=radius*cos(tau*n/sides);b=radius*sin(tau*n/sides)/L
   verts.append((pt[0]+a*i-b*w*j,pt[1]+a*j+b*w*i,pt[2]+b*(u*j-v*i)))
 for n in range(sides):
  k=(n+1)%sides;faces.append((q+n,q+k,q+k+sides,q+n+sides))
 faces.append(tuple(range(q+sides,q+2*sides)));ms.extend([m]*(sides+1))
def ras(pat,s):
 a=np.vstack([np.hstack([rasterio.open(glob.glob('data/'+pat+'*%d_%d_*.tif'%(x,y))[0] if x==358 or y==5667 else glob.glob('../workshop/data/'+pat+'*%d_%d_*.tif'%(x,y))[0]).read(1) for x in [358,359]]) for y in [5667,5666,5665]])
 return a[200*s:2160*s,420*s:1990*s].copy()
D=ndi.gaussian_filter(ras('dgm1',1),.85)
print("heights",D.min(),D.max());D=np.pad(D,1,mode='edge')
D=(D[:-1,:-1]+D[1:,:-1]+D[:-1,1:]+D[1:,1:])/4-80
N=ras('ndom',2)
def z(x,y):
 i=max(0,min(1569.999,x+1080));j=max(0,min(1959.999,1600-y));a,b=int(i),int(j)
 return float((D[b,a]*(1-i+a)+D[b,a+1]*(i-a))*(1-j+b)+(D[b+1,a]*(1-i+a)+D[b+1,a+1]*(i-a))*(j-b))
def inside(x,y,gap=0):return -1080+gap<x<490-gap and -360+gap<y<1600-gap
projection=pyproj.Transformer.from_crs(4326,25832,always_xy=True)
area=box(-1080,-360,490,1600)
def tr(p):
 x,y=projection.transform(p["lon"],p["lat"]);return x-359500,y-5666200
def px(P,k=2):
 return np.rint([(k*(p[0]+1080),k*(1600-p[1])) for p in P]).astype('int32')
osm=json.load(open("data/osm.json"))["elements"]
roads=[]; fields=[]; fences=[]
for e in osm:
 a=e.get('tags',{})
 if not e.get('geometry'): continue
 coords=[tr(p) for p in e['geometry']]
 l=LineString(coords).intersection(area)
 if a.get('landuse') in ['meadow','farmland','grass','orchard'] and len(coords)>2:
  p=Polygon(coords).buffer(0).intersection(area)
  for part in sh.get_parts(p):
   if part.area>150: fields.append((part,a['landuse']))
 if l.is_empty:continue
 if 'highway' in a and a.get('area')!='yes':
  for part in sh.get_parts(l):
   if part.length>2:roads.append((part,a))
 if a.get('barrier') in ['fence','hedge','wall']:
  fences.extend(sh.get_parts(l))
# Ground albedo from the orthophoto, with relief shadows lifted, turf and crop pigments
im=np.asarray(Image.open('data/DOP.jpg').convert('RGB'))
gray=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY)
turf=(im[:,:,1].astype(float)-im[:,:,0]>2)&(im[:,:,1].astype(float)-im[:,:,2]>4)
albedo=cv2.addWeighted(im,1.10,cv2.GaussianBlur(im,(0,0),4),-.27,18)
def paint(mask,clr,strength,noise=0):
 v=albedo[mask].astype('float32');a=gray[mask].astype('float32')
 f=(a/115).clip(.38,1.45)**.48+rng.normal(0,noise,len(a))
 albedo[mask]=np.clip(v*(1-strength)+np.array(clr)*strength*f[:,None],0,255)
paint(turf,[137,155,73],.78,.075)
paint(~turf,[164,150,129],.3,.04)
fieldmask=np.zeros(gray.shape,'uint8')
for p,kind in fields:
 cv2.fillPoly(fieldmask,[px(p.exterior.coords,2.5)],1)
 mask=fieldmask>0
 paint(mask,pick([[154,165,73],[139,157,72],[174,171,89],[157,170,82]]) if kind!='farmland' else [204,162,83],.78,.06)
 fieldmask[:]=0
Image.fromarray(albedo).save('data/pasture.jpg',quality=96)
# Preserve the original street's survey detail and summer satellite tint
tiled=cv2.resize(albedo,(7850,9800),interpolation=cv2.INTER_CUBIC)
tiled[-3600:,-4900:]=np.asarray(Image.open('../workshop/data/pasture.jpg'))
Image.fromarray(tiled).save('data/pasture.jpg',quality=93)
del tiled
lamps=[];parked=[]
occ=np.zeros(N.shape,'uint8')
built=np.zeros_like(occ)
print('Mapped fields',len(fields),flush=True)
# Wall and roof polygons are drawn from CityGML, translated to the centre of the base
num=0;named=0;plots={-1:[],1:[]}
for file in sorted(glob.glob("data/*.gml")+glob.glob("../workshop/data/*.gml")):
 for b in ET.parse(file).iter('{*}Building'):
  def polys(kind):
   for p in b.findall('.//{*}'+kind+'Surface//{*}exterior//{*}posList'):
    v=np.fromstring(p.text,sep=' ').reshape(-1,3)[:-1]-[359500,5666200,80]
    if len(v)>2:yield v
  roofs=list(polys('Roof'));walls=list(polys('Wall'))
  if not roofs or not walls:continue
  ar=np.vstack(roofs);x,y,h=ar.mean(0)
  if not inside(x,y) or not all(inside(*pt[:2],.14) for pt in ar):continue
  st=b.findtext('.//{*}ThoroughfareName','')
  nr=b.findtext('.//{*}ThoroughfareNumber','')
  home=b.findtext('.//{*}function','') in ('31001_1000','31001_1100','31001_1310')
  hero=st=='Turmstraße'
  if hero:
   lane=next(l for l,a in roads if a.get('name')=='Turmstraße')
   plots[1 if y>.148*x-2.4 else -1].append((lane.project(Point(x,y)),x,y))
  num+=1;named+=hero
  g='Turmstraße / '+nr if hero else 'Wiescheid / '+(st or 'Nebengebäude')
  base=np.vstack(walls)[:,2].min()
  plaster=pick(['ivory']*5+['chalk']*3+['honey','clay','clinker','clinker','cream','taupe']) if home else pick(['cream','chalk','concrete','taupe'])
  pix=px(ar,2.5);xa,ya=pix.min(0);xb,yb=pix.max(0)
  patch=im[ya:yb:3,xa:xb:3].reshape(-1,3)
  red=np.mean(patch[:,0].astype(float)>patch[:,1]*1.17)>.12 if len(patch) else False
  roofmat=pick(['tile','rust','ochre']) if red or (home and random.random()<.14) else pick(['slate','graphite','slate','pewter','umber'])
  castle=-436<x<-362 and 750<y<820 and h>2.5
  if castle:
   plaster='masonry';roofmat='castleTile';g='Haus Graven / Wasserburg';home=True
  if -330<x<-228 and 1030<y<1160:g='Flugplatz / Hangars';plaster='hangar';roofmat='zinc'
  for v in walls:
   face(g,plaster,[tuple(p) for p in v])
   bot=v[:,2].min();hi=v[:,2].max()
   i,j=np.unravel_index(np.argmax(np.sum((v[:,None,:2]-v[None,:,:2])**2,axis=2)),(len(v),len(v)))
   x1,y1=v[i,:2];x2,y2=v[j,:2];w=hypot(x2-x1,y2-y1)
   if w<.04:continue
   ang=atan2(y2-y1,x2-x1);c,s=cos(ang),sin(ang)
   if bot<base+.65:
    block(g,plaster,(x1+x2)/2,(y1+y2)/2,bot-1.19,w,.04,2.4,ang)
    block(g,'stone',(x1+x2)/2,(y1+y2)/2,bot+.13,w,.09,.26,ang)
   if w<2.1 or hi-bot<2.22 or bot>base+.9:continue
   if not home and w<6:
    if w<3.65 and random.random()<.42:block(g,'trim',(x1+x2)/2,(y1+y2)/2,bot+1.09,w*.84,.12,2.14,ang)
    continue
   count=max(1,int(w/2.95));door=pick(list(range(count))) if home and random.random()<.32 else -1
   if hero and w>5:
    front=(y1+y2-2*y)*(-1 if y>.148*x-2.4 else 1)>3.8
    if front:door=count//2
    for q in [.018,.982]:
     X=x1+(x2-x1)*q;Y=y1+(y2-y1)*q
     hh=min(hi,ar[:,2].min())
     if hh>bot+2:rod(g,'gutter',(X,Y,bot),(X,Y,hh),.092,7)
   for floor in range(min(5,max(1,int((hi-bot+.28)/2.92)))):
    for k in range(count):
     q=(k+.5)/count;xx=x1+(x2-x1)*q;yy=y1+(y2-y1)*q
     zz=bot+floor*2.85+1.54
     if zz+.75>hi or (floor and zz+.9>np.median(v[v[:,2]>bot+.4,2])):continue
     if k==door and floor==0:
      block(g,'trim',xx,yy,zz-.42,1.24,.17,2.24,ang);block(g,pick(['forest','oxblood','slate']),xx,yy,zz-.44,1,.20,2.08,ang)
      block(g,'glass',xx,yy,zz+.05,.65,.24,.63,ang)
      if hero:
       block(g,'gutter',xx,yy,zz+.86,1.97,1.66,.14,ang)
       block(g,'stone',xx,yy,bot+.08,1.88,2.1,.18,ang)
       block(g,'brass',xx+.33*c,yy+.33*s,zz-.54,.14,.29,.08,ang)
       block(g,'trim',xx+.97*c,yy+.97*s,zz+.14,.3,.28,.42,ang)
      continue
     width=1.45 if home else 1.94
     block(g,'trim',xx,yy,zz,width+.22,.15,1.53,ang)
     block(g,pick(['glass']*5+['sheen','amber']),xx,yy,zz,width,.185,1.32,ang)
     block(g,'trim',xx,yy,zz,.07,.208,1.35,ang)
     block(g,'trim',xx,yy,zz-.75,width+.26,.36,.10,ang)
     if hero:
      block(g,'trim',xx,yy,zz+.28,width,.24,.065,ang)
      if random.random()<.3:
       block(g,'rust',xx,yy,zz-.68,width*.8,.58,.23,ang)
       block(g,'leaf',xx,yy,zz-.53,width*.85,.6,.18,ang)
       for offset in [-.45,-.22,.25,.48]:
        block(g,pick(['poppy','blush']),xx+c*offset,yy+s*offset,zz-.39,.18,.64,.16,ang)
  chimney=False
  for v in roofs:
   cv2.fillPoly(built,[px(v)],1)
   flat=np.ptp(v[:,2])<.2
   m=roofmat if not flat else pick(['zinc','felt','concrete','zinc'])
   if flat and len(patch) and patch.mean()>168:m='chalk'
   face(g,m,[tuple(p) for p in v])
   # fascia, ridge and gutter along each surveyed roof edge
   for P,Q in zip(v,np.roll(v,-1,axis=0)):
    if np.linalg.norm(P-Q)<.25:continue
    ridge=P[2]>ar[:,2].max()-.1 and Q[2]>ar[:,2].max()-.1
    rod(g,m if ridge or flat else 'gutter',P,Q,.115 if flat else .155,6)
   if (hero or castle) and not flat:
    for ht in np.arange(v[:,2].min()+.17,v[:,2].max(),.179):
     hits=[]
     for P,Q in zip(v,np.roll(v,-1,axis=0)):
      if (P[2]<ht)!=(Q[2]<ht):hits.append(P+(Q-P)*((ht-P[2])/(Q[2]-P[2])))
     if len(hits)==2:rod(g,m,hits[0],hits[1],.031,5)
   if castle or not home or len(v)<3:continue
   p=Polygon(v[:,:2]).buffer(0)
   if p.area<15:continue
   X,Y,Z=v.mean(0)
   if not chimney and not flat and p.contains(Point(X,Y)) and random.random()<.80:
    chimney=True;A=v[np.argmax(v[:,2])];X,Y,Z=.55*A+.45*v.mean(0)
    B=v[1]-v[0];a=atan2(B[1],B[0])
    block(g,pick(['clinker','rust','stone']),X,Y,Z+.43,.8,.69,2.28,a)
    block(g,'gutter',X,Y,Z+1.57,.96,.85,.19,a)
   normal=np.sum(np.cross(v,np.roll(v,-1,axis=0)),axis=0)
   normal/=max(.001,np.linalg.norm(normal))
   if normal[2]<0:normal=-normal
   if .46<normal[2]<.99 and normal[1]<.3 and random.random()<.38:
    u=np.cross(normal,[0,0,1]);u/=np.linalg.norm(u);d=np.cross(normal,u)
    solar=random.random()<.54
    for i in (range(-3,4) if solar else [-2,1]):
     for j in ([-.8,.8] if solar else [0]):
      center=v.mean(0)+u*i*1.17+d*j+normal*.14
      corners=[center+u*du+d*dv for du,dv in [(-.55,-.74),(.55,-.74),(.55,.74),(-.55,.74)]]
      if all(p.contains(Point(*pt[:2])) for pt in corners):
       face(g,'solar' if solar else 'sheen',corners)
       for A,B in zip(corners,corners[1:]+corners[:1]):rod(g,'zinc',A,B,.034,4)
print('Buildings',num,'on Turmstraße',named,flush=True)
def strip(g,m,line,offset,width,h,fz=z,step=1.3):
 knots=np.array(line.segmentize(step).coords)
 if len(knots)<2:return
 delta=np.gradient(knots,axis=0)
 ortho=np.column_stack((-delta[:,1],delta[:,0]))/np.maximum(np.linalg.norm(delta,axis=1)[:,None],.0001)
 v,F,M,_=C[g]
 start=len(v)
 for (x,y),(dx,dy) in zip(knots,ortho):
  for o in (offset-width*.5,offset+width*.5):
   X=min(490,max(-1080,x+o*dx));Y=min(1600,max(-360,y+o*dy))
   v.append((X,Y,fz(X,Y)+h))
 for i in range(start,len(v)-2,2):F.append((i,i+2,i+3,i+1));M.append(m)
def at(line,t,offset=0):
 A=line.interpolate(max(0,t-.15));B=line.interpolate(min(line.length,t+.15));a=atan2(B.y-A.y,B.x-A.x)
 p=line.interpolate(t);return p.x-sin(a)*offset,p.y+cos(a)*offset,a
def car(x,y,a):
 if inside(x,y,4) and all(hypot(x-X,y-Y)>6.2 for X,Y,_ in parked):parked.append((x,y,a))
for l,a in roads:
 kind=a['highway'];main=kind in ['primary','secondary','tertiary','primary_link']
 path=kind in ['cycleway','footway','path','track','steps']
 w={'primary':8.3,'primary_link':4.8,'residential':5.75,'service':3.7,'unclassified':5,'track':2.65,'living_street':4.45,'secondary':7.4,'tertiary':6.8}.get(kind,1.65)
 g='Straßen / '+('Turmstraße' if a.get('name')=='Turmstraße' else 'Asphalt & Pflaster')
 cv2.polylines(occ,[px(l.coords)],False,1,int(w*2+2))
 if not path and kind!='service':
  if a.get('sidewalk')!='no':
   for q in (-1,1):strip(g,'paving',l,q*(w*.5+.76),1.52,.109)
  for q in (-1,1):
   strip(g,'curb',l,q*(w*.5+.08),.23,.175)
 # Divided strips hug the crown of the street
 for k in range(3):
  strip(g,('grit' if path else 'asphalt'),l,w*(k-1)/3,w/3,.135 if not path else .075)
 if main:
  for q in (-1,1):strip(g,'paint',l,q*(w/2-.26),.125,.19)
  for d in np.arange(2,l.length-2,7):
   x,y,an=at(l,d);block(g,'paint',x,y,z(x,y)+.205,3,.16,.036,an)
 if not path and kind!='service':
  for d in np.arange(7,l.length-3,32):
   x,y,an=at(l,d,w/2+.63)
   if inside(x,y,2):
    H=z(x,y);rod(g,'gutter',(x,y,H),(x,y,H+5.8),.095,7,.065)
    block(g,'graphite',x+.31*sin(an),y-.31*cos(an),H+5.82,.37,.92,.17,an)
    block(g,'lamp',x+.31*sin(an),y-.31*cos(an),H+5.72,.29,.88,.07,an)
    lamps.append((x+.31*sin(an),y-.31*cos(an),H+5.48))
 if kind in ('service','living_street') and a.get('access')!='private':
  for d in np.arange(R(6,14),l.length-4,R(10,18)):
   if R(0,1)<(.24 if main else .31):
    side=pick([-1,1]);x,y,an=at(l,d,side*(w/2-(2.0 if main else 1.03)))
    car(x,y,an+(pi if side>0 else 0))
for l in fences:
 for p,q in zip(l.coords,list(l.coords)[1:]):
  a=atan2(q[1]-p[1],q[0]-p[0]);L=dist(p,q)
  for d in np.arange(.1,L,2.45):
   x=p[0]+cos(a)*d;y=p[1]+sin(a)*d;h=z(x,y)
   block('Gärten / Zäune','bark',x,y,h+.56,.115,.115,1.44,a)
   for o in (.55,1.11):block('Gärten / Zäune','wood',x+cos(a)*1.23,y+sin(a)*1.23,h+o,2.47,.085,.11,a)
# Rail embankment, bridge over the underpass, catenary and regional train
rails=sh.line_merge(sh.MultiLineString([LineString([tr(p) for p in e['geometry']]) for e in osm if e.get('tags',{}).get('railway')=='rail'])).intersection(area)
def railz(x,y):return 14.77+.00694*y
g='Bahn / Oberbau'
for n,l in enumerate(sorted(sh.get_parts(rails),key=lambda l:l.centroid.x)):
 if l.coords[0][1]>l.coords[-1][1]:l=l.reverse()
 print('track',n,l.length)
 cv2.polylines(occ,[px(l.coords)],False,1,13)
 strip(g,'ballast',l,0,4.2,.27,railz)
 for q in (-1,1):
  strip(g,'steel',l,q*.758,.142,.54,railz)
 for d in np.arange(.3,l.length,.74):
  x,y,a=at(l,d)
  block(g,'stone',x,y,railz(x,y)+.356,.28,2.61,.175,a)
  if 224<y<281:
   block(g,'concrete',x,y,railz(x,y)-.43,.79,5.1,1.22,a)
   block(g,'steel',x-(-1)**n*sin(a)*2.46,y+(-1)**n*cos(a)*2.46,railz(x,y)+.6,.81,.19,1.13,a)
 base=1 if n==0 else -1
 for d in np.arange(8,l.length,46):
  x,y,a=at(l,d,base*3.18);h=railz(x,y)
  block(g,'gutter',x,y,h+3.46,.28,.32,9.52,a)
  block(g,'steel',x+1.84*base*sin(a),y-1.84*base*cos(a),h+7.13,.14,4.2,.17,a)
 for p,q in zip(l.coords,list(l.coords)[1:]):
  for u in [6.26,7.19]:rod(g,'wire',(*p,railz(*p)+u),(*q,railz(*q)+u),.035,4)
 if n!=1 or l.length<300:continue
 g2='Bahn / Roter Regionalzug'
 for idx in range(4):
  x,y,a=at(l,369+idx*24.32);c,s=cos(a),sin(a);h=railz(x,y)+.53
  def train(m,i,j,k,l,w,r):
   if m=='glass':m='coach'
   if m=='trim':m='locofront' if q==1 else 'locoback'
   block(g2,m,x+i*c-j*s,y+i*s+j*c,h+k+.00694*i,l,w,r,a)
  train('rubber',0,0,.95,24.3,2.45,.75);train('signal',0,0,2.36,23.94,3.04,2.67)
  train('ivory',0,0,1.36,24,3.08,.22);train('signal',0,0,3.79,23.84,2.92,.28)
  train('signal',0,0,3.53,23.99,3.08,.32)
  for q in (-1,1):
   train('rubber',q*8.6,0,.51,3.9,2.75,.85);train('gutter',q*4.4,0,4.02,4.14,2.19,.28)
   for j in [-1,1]:
    train('ivory',q*7.26,j*1.53,2.39,1.84,.05,2.3)
    train('glass',q*7.26,j*1.57,2.72,1.26,.06,.94)
    train('signal',q*7.26,j*1.612,2.45,.09,.04,2.3)
    for k in [1.05,3.14,5.22,9.31,10.96]:
     train('glass',q*k,j*1.529,2.61,1.82 if k!=10.96 else 1.15,.06,1.09)
   if (idx==0 and q==-1) or (idx==3 and q==1):
    train('signal',q*12.23,0,1.86,1.0,2.86,1.04)
    train('glass',q*12.08,0,2.83,.4,2.82,1.07)
    for j in (-1,1):train('trim',q*12.75,j*.92,1.87,.08,.51,.22)
  if idx in [1,2]:
   for i in (-1,1):
    rod(g2,'wire',(x,y,h+4),(x+i*c*1.32,y+i*s*1.32,h+4.82),.068)
    rod(g2,'wire',(x+i*c*1.32,y+i*s*1.32,h+4.82),(x,y,h+5.66),.068)
   train('wire',0,0,5.68,.145,2.32,.08)
# Marker field derived from the surface model. Keep local maxima, thinning clusters by crown diameter.
trees=[]
occupied=cv2.dilate(built,np.ones((4,4),'uint8'))|occ
canopy=ndi.gaussian_filter(np.clip(N,0,33),1.6)
canopy[occupied>0]=0
busy=np.zeros_like(occupied)
green=cv2.resize(turf.astype('float32'),(3140,3920),interpolation=cv2.INTER_AREA)
green=cv2.blur(green,(5,5))
def scatter(inds,fill):
 for k in inds:
  j,i=divmod(int(k),3140)
  if busy[j,i] or occupied[j,i]:continue
  x,y=i/2-1079.75,1599.75-j/2
  h=float(canopy[j,i])
  if h<1.05:continue
  if green[j,i]<.16 and (h<11 or green[j,i]<.06):continue
  r=min(7.7,h*R(.25,.42)+.45)
  if not inside(x,y,r*.72):continue
  if h<3.6:r=min(r,1.9)
  if h>4.5 and abs(x-(393+.192*y))<9:r=min(r,2.4)
  rx=x-(393+.192*y)
  if -30<y<128 and abs(rx)<23 and h>4.5:
   h=min(h,3.1+abs(rx)*.29+R(-1,1));r=min(r,h*.43)
  if hypot(x+395,y-784)<75:
   if hypot(x+395,y-784)<28 or (abs(x+395)<28 and y<767):continue
   if h>8:h*=.66;r*=.79
  if h<4.5:kind=pick(range(32,42))
  elif random.random()<.092 and h>6:kind=pick(range(26,32));r*=.63
  else:kind=pick(range(26))
  trees.append((kind,x,y,z(x,y)-.12,r,h*R(.89,1.03),R(0,tau)))
  cv2.circle(busy,(i,j),int(r*(2.94 if fill else 2.57)+1),1,-1)
peaks=np.flatnonzero((canopy==ndi.maximum_filter(canopy,7))&(canopy>1.3))
scatter(peaks[np.argsort(-canopy.ravel()[peaks])],False)
scatter(rng.permutation(np.flatnonzero((canopy>1.3)&(green>.22)))[::7],True)
exec(open('gardens.py').read())
print('Trees',len(trees),collections.Counter('wood' if e[5]>4 else 'garden' for e in trees))
# Hay bales in a harvested field, paddock rails and tiny verge flowers
for x,y in [(-451,162),(-391,88),(-429,66),(-461,51),(-346,100),(-402,179),(-437,124),(-460,205),(-381,143),(-418,102)]:
 a=.37;h=z(x,y)
 def bale(t):return x+cos(a)*t,y+sin(a)*t,h+.86
 rod('Felder / Heu','hay',bale(-.84),bale(.84),1,16)
 for d in (-.58,.58):rod('Felder / Heu','straw',bale(d),bale(d+.055),1.026,16)
for x,y,u,v in [(-456,-192,-345,-275),(-344,-275,-265,-340),(-434,-146,-268,-80),(-268,-80,-157,-37),(-157,-37,-112,-94),(-111,-99,-155,-172),(-155,-172,-255,-325)]:
 a=atan2(v-y,u-x)
 for d in np.arange(0,hypot(v-y,u-x),3):
  X,Y=x+cos(a)*d,y+sin(a)*d;H=z(X,Y)
  block('Felder / Koppeln','wood',X,Y,H+.61,.17,.19,1.46,a)
  for hh in (.55,1.1):block('Felder / Koppeln','wood',X+cos(a)*1.5,Y+sin(a)*1.5,H+hh,3.04,.105,.15,a)
for j,i in zip(*np.where((green>.74)&(canopy<.85)&(occupied==0)&(rng.random(N.shape)<.012))):
 x,y=i*.5-1080,1600-j*.5
 if not inside(x,y,1):continue
 mat=pick(['wild','wild','wild','wild','poppy','blush','hay'])
 for k in range(4):
  X=x+R(-.66,.66);Y=y+R(-.66,.66);H=z(X,Y);w=R(.075,.19)
  face('Gärten / Blüten',mat,[(X-w,Y-w,H+.06),(X+w,Y-w,H+.21),(X,Y+w,H+.32)])
exec(open('sites.py').read())
print('meshes',len(C),sum(len(f) for v,f,m,_ in C.values()))
print(sorted({mat for v,f,m,_ in C.values() for mat in m}))
# compact arrays for fast import
out={}
for g,(v,f,m,_) in C.items():
 keys=list(dict.fromkeys(m));lookup={k:i for i,k in enumerate(keys)}
 out[g]=(np.array(v,'f'),np.fromiter((i for p in f for i in p),dtype='i'),np.cumsum([0]+[len(p) for p in f[:-1]],dtype='i'),keys,np.array([lookup[k] for k in m],'i'))
old,_,_=pickle.load(open('../workshop/data/model.bin','rb'))
for key in old:
 if key.startswith('Turmstraße / '):out[key]=old[key]
pickle.dump((out,D,trees,lamps,parked,paths),open('data/model.bin','wb'),protocol=4)

from streets import build as build_streets
build_streets(D)
