"""Turmstraße 8 and 10 • miniature light installation. +X east, +Y towards the street."""
import bpy,mathutils,random,pickle,numpy as np,sys,bmesh
from pathlib import Path
from math import *
from mathutils import Vector as V
from collections import defaultdict, Counter
root=Path(__file__).resolve().parent
sc=bpy.context.scene
assert sc.objects.get('Burg • Bruchstein') and not bpy.data.collections.get('Weihnachtshaus')
M={m.name:m for m in bpy.data.materials}
collections={c.name:c for c in bpy.data.collections}
nord=root.parent/'Nord';src=(nord/'atelier.py').read_text()
exec(src[src.index('def group('):src.index('pal=dict')])
exec(src[src.index('def newmat'):src.index('for k,h in pal.items()')])
exec(src[src.index('def mesh'):src.index('C,D,trees,')])
exec(src[src.index('def point'):src.index('wide=cam')])
exec((nord/'vehicles.py').read_text().split('def finishMat')[0])
random.seed(812);R=random.uniform;pick=random.choice
angle=asin(.1464);C,S=cos(angle),sin(angle)
def world(x,y,z):return V((C*(140.15+x)-S*(y-10.2),S*(140.15+x)+C*(y-10.2),z+3.56))
def local(X,Y):return C*X+S*Y-140.15,-S*X+C*Y+10.2
grp='Weihnachtshaus'
def item(k,name):
 o=obj('Advent • '+name,k.make(name),grp)
 o.location=world(0,0,0);o.rotation_euler.z=angle
 return o
def slab(k,m,x1,x2,y1,y2,z1,z2):
 k.box(m,(x1+x2)/2,(y1+y2)/2,(z1+z2)/2,x2-x1,y2-y1,z2-z1)
def face(k,m,vs):
 i=len(k.v);k.v.extend(vs);k.poly(m,range(i,i+len(vs)))
def shade(name,col,scale=0,bump=.035):
 m,bs=newmat(name,col,.72)
 if scale:noise(m,bs,col,scale,.22,bump,(1,1,1.3))
for name,h in [('Winterputz','edddc5'),('Kakao','735446'),('Schiefer','413638'),('Graphit','302932'),('Moos','46632c'),('Zweig','174a32'),('Weihnachtsrot','aa111a'),('Himmelblau','2d5593'),('Eis','d5e5ee'),('Mütze','a42823'),('Tanne','295742'),('Filz','ebe3cd'),('Zimt','9c5137'),('Nachtglas','192537'),('Asche','191822'),('Platten','948b80')]:
 shade(name,h,3.8 if name in ['Winterputz','Kakao','Schiefer','Moos','Platten'] else 0)
ctrl=sc.objects['00  |  WIESCHEID  •  Control']
for name in ['Weihnachtshaus','Roof lights','Garden lights','Snowflakes','Courtyard lights']:
 ctrl[name]=1.;ctrl.id_properties_ui(name).update(min=0.,max=2.,soft_min=0.,soft_max=2.,description='Steady festive lighting, automatic at dusk')
ctrl['Festive level']=0.
def driveLED(id,prop,expr,inputs):
 d=id.driver_add(prop).driver;d.type='SCRIPTED'
 for alias,key in inputs:
  var=d.variables.new();var.name=alias;var.type='SINGLE_PROP';var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]'
 d.expression=expr
driveLED(ctrl,'["Festive level"]','min(1,max(0,(d-0.18)/0.28))*v',[('d','Dusk'),('v','Weihnachtshaus')])
def nightpower(id,prop,strength,zone):driveLED(id,prop,str(float(strength))+'*e*z',[('e','Festive level'),('z',zone)])
# Small luminous beads are batched by circuit. Indirect light is sampled from dedicated fixtures.
roof='Roof lights';yard='Garden lights';flakes='Snowflakes';court='Courtyard lights'
pal={'red':('ff1323',8.4),'green':('10ff46',7.9),'honey':('ffb443',10),'gold':('ffda85',13),'ivory':('fff3c9',17),'ice':('a6eaff',12),'mint':('6effdc',10),'blue':('1939ff',7),'violet':('b361ff',8),'cold':('63baff',7.4),'amber':('ff7110',8),'silk':('ffdc8c',.66),'snow':('99d8ff',1.6),'ocean':('1849fb',2.1),'cherry':('ff1823',2.1),'fir':('2ae387',1.7)}
em={};dots=defaultdict(list);wire=Kit();motif=Kit()
def led(col,zone):
 key=(col,zone)
 if key not in em:
  h,power=pal[col];name='LED • '+col+' • '+zone
  m,bs=newmat(name,h,.42)
  bs.inputs['Emission Color'].default_value=color(h)
  nightpower(bs.inputs['Emission Strength'],'default_value',power,zone)
  m.cycles.emission_sampling='NONE'
  em[key]=name
 return em[key]
def dot(p,col='gold',r=.024,zone=yard):
 if type(col)!=str:col=pick(col)
 dots[led(col,zone)].append((*p,r))
def line(A,B,col='gold',step=.111,r=.023,zone=yard,cord=.006,sag=0):
 a,b=V(A),V(B);n=max(1,round((b-a).length/step))
 if cord and not sag and (b-a).length>.012:wire.bar('wire',a,b,cord,4)
 last=a
 for i in range(n):
  t=i/n;p=a.lerp(b,t);p.z-=4*t*(1-t)*sag
  dot(p,col,r,zone)
  if sag and cord and i and i%3==0:wire.bar('wire',last,p,cord,4);last=p
 if sag and cord and (b-last).length>.01:wire.bar('wire',last,b,cord,4)
def trace(pts,col='gold',step=.067,r=.021,zone=yard,tube=None):
 for a,b in zip(pts,pts[1:]):
  if (V(a)-V(b)).length<.001:continue
  if tube:motif.bar(led(col,zone),a,b,tube,5)
  line(a,b,col,step,r,zone,0 if tube else .005)
def wash(p,h,power,zone=yard,size=.55,target=None,angle=95):
 l=bpy.data.lights.new('Licht • '+zone,'SPOT' if target else 'POINT');l.color=color(h)[:3];l.shadow_soft_size=size
 if target:l.spot_size=radians(angle);l.spot_blend=.85
 l.use_custom_distance=True;l.cutoff_distance=19 if power<120 else 32
 nightpower(l,'energy',power,zone)
 o=obj('Schein • '+zone,l,grp)
 if target:point(o,world(*p),world(*target))
 else:o.location=world(*p)
 return o
def star(p,r,col,zone=yard,n=5,orient=0,inner=.46,thick=.017):
 x,y,z=p
 pts=[(x+r*cos(orient)*sin(t*pi/n)*(inner if t%2 else 1),y+r*sin(orient)*sin(t*pi/n)*(inner if t%2 else 1),z+r*cos(t*pi/n)*(inner if t%2 else 1)) for t in range(n*2+1)]
 trace(pts,col,.049,thick*1.35,zone,thick)
def snow(p,r,col='ice',east=False,kind=0):
 x,y,z=p
 def P(a,b,t):
  h=r*(a*sin(t)+b*cos(t))
  return (x if east else x+h,y+h if east else y,z+r*(a*cos(t)-b*sin(t)))
 def stroke(t,points):trace([P(i,j,t) for i,j in points],col,.047,.014,flakes,.009)
 for j in range(6):
  t=j*tau/6
  stroke(t,[(0,0),(.99,0)])
  for q in (-1,1):
   if kind%2:stroke(t,[(.45,0),(.73,q*.154),(1.04,0)])
   else:stroke(t,[(.575,0),(.794,q*.212)])
   stroke(t,[(.325,0),(.28,q*.163)])
   if kind==2:stroke(t,[(.76,0),(.91,q*.145)])
 wash((x+(.30 if east else 0),y+(.30 if not east else 0),z),pal[col][0],5.4,flakes,.34)
# Surveyed site. Swap only the two street house shells, leaving reversible originals.
for num in ['8','10']:
 ob=sc.objects['Turmstraße / '+num];ob.hide_render=True;ob.hide_set(True);ob.hide_viewport=True
# Clear the placeholder hedge and gate only where the new fence runs.
def clear(x,y):
 return (-7.92<x<13.12 and -15.36<y<4.2) or (-21.8<x<-7.5 and -.6<y<4.2)
g=sc.objects['Turmstraße / Gärten'].data;bm=bmesh.new();bm.from_mesh(g)
drop=set()
for v in bm.verts:
 if v in drop or not clear(*local(v.co.x,v.co.y)):continue
 buf=[v]
 while buf:
  w=buf.pop()
  if w in drop:continue
  drop.add(w)
  buf.extend(e.other_vert(w) for e in w.link_edges)
bmesh.ops.delete(bm,geom=list(drop),context='VERTS');bm.to_mesh(g);bm.free();g.update()
for o in bpy.data.collections['Grün • nDOM'].objects:
 me=o.data
 if not me.attributes.get('Dimensions'):continue
 ar=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',ar.ravel())
 X,Y=local(ar[:,0],ar[:,1])
 for i in np.flatnonzero((abs(X)<21)&(abs(Y)<21)):
  if clear(X[i],Y[i]):me.attributes['Dimensions'].data[i].vector=(.001,.001,.001)
 me.update()
# Garden to the east, front verge and accessible courtyard.
k=Kit()
slab(k,'Moos',-5.7,12.42,.02,3.65,-.27,.125)
slab(k,'Moos',5.39,12.42,-11.65,.025,-.35,.124)
slab(k,'Platten',-19.72,-5.7,.02,3.65,-.38,.132)
slab(k,'Platten',-10.91,-5.4,-16.65,.025,-.39,.132)
slab(k,'Platten',-5.52,10.53,-16.65,-11.65,-.55,.137)
slab(k,'Moos',-20.3,-10.65,.06,3.24,.13,.19)
for y in np.arange(-16.4,3.64,.8):k.box('stone',-8.22,y,.134,4.92,.012,.007)
for x in np.arange(-10.52,-5.71,.8):k.box('stone',x,-6.49,.136,.013,19.96,.008)
item(k,'Garten und Hof')
# The two projecting street gables, raised stair bays and ridge positions follow the aerial view.
def house(offset,flip):
 k=Kit();main=flip==1
 def P(x,y,z):return V((offset+flip*x,y,z))
 def B(m,x,y,z,w,d,h):k.box(m,*P(x,y,z),w,d,h)
 def Q(m,pts):
  ar=[P(*p) for p in pts]
  if (ar[1]-ar[0]).cross(ar[2]-ar[0]).z<0:ar.reverse()
  face(k,m,ar)
 def L(p,q,col='gold',spacing=.105,r=.022,sag=0):
  line(P(*p),P(*q),col,spacing,r,roof,.008,sag)
 def rail(p,q,r=.072):k.bar('Graphit',P(*p),P(*q),r,6)
 B('Winterputz',0,-4.325,2.88,10.8,8.65,6.52)
 B('Kakao',0,-4.32,.19,10.84,8.69,.67)
 B('Winterputz',3.31,-.23,3.02,4.16,1.27,6.36)
 B('Kakao',3.31,-.23,.2,4.21,1.31,.61)
 B('Winterputz',-4.01,-.21,3.15,2.79,1.48,6.86)
 B('Kakao',-4.01,-.21,.18,2.83,1.53,.61)
 for x,w,y0 in [(3.3,2.23,.41),(-.66,2.49,.004),(-4.08,1.05,.54)]:
  for i in [0,1]:
   z=1.48+3.1*i;h=1.42 if not i else 1.15
   B('Graphit',x,y0+.042,z,w+.19,.16,h+.18)
   B('Nachtglas' if i else led('silk',roof),x,y0+.137,z,w,.049,h)
   B('Asche',x,y0+.17,z-h/2-.06,w+.34,.31,.102)
   B('stone',x,y0+.14,z+h/2+.11,w+.28,.24,.135)
   for q in [-1,1]:
    B('Graphit',x+q*w*.474,y0+.18,z,w*.043,.074,h)
   if w>1.3:B('Graphit',x,y0+.19,z,.069,.094,h)
   if not i:
    for q in [-1,1] if w>1.3 else [0]:
     star(P(x+w*.24*q,y0+.21,z),.246,'gold',roof,thick=.013)
     B('oxblood',x+w*.24*q,y0+.22,z-.49,.27,.12,.17)
   else:B('slate',x,y0+.163,z+.38,w,.058,.38)
 for x,y,z in [(5.41,-6.8,1.54),(-5.41,-3.3,1.5)]:
  B('Graphit',x,y,z,.135,1.69,1.64); B(led('silk',roof),x*1.019,y,z,.067,1.48,1.44)
  B('Graphit',x*1.028,y,z,.048,.077,1.51);B('stone',x*1.025,y,z-.83,.37,1.87,.099)
 for t in [-4.3,-1.7,.76,3.78]:
  for z in [1.54,4.59]:
   B('Graphit',t,-8.69,z,1.59,.18,1.48);B('glass' if z>2 else 'sheen',t,-8.8,z,1.39,.06,1.31)
   B('Graphit',t,-8.86,z,.07,.07,1.34)
 for t in [-5.45,-2.43,5.32]:rail((t,.581,.14),(t,.581,6.18),.052)
 # Roof pitches and lit strings. Lower rows stop at their intersections with the dormers.
 def panel(A,B,C1,D,n,palette,trim=True):
  Q('Schiefer',[A,B,C1,D]);a,b,c0,d=map(V,[A,B,C1,D])
  if trim:rail(A,B,.091)
  for j in range(1,23):
   t=j/23;p=a.lerp(d,t);q=b.lerp(c0,t)
   if (p-q).length>.01:rail(p,q,.014)
  if n:
   for j in range(n):
    t=(j+.37)/n;p=a.lerp(b,t)+V((0,0,.066));q=d.lerp(c0,t)+V((0,0,.066))
    L(p,q,palette[j%len(palette)],.147,.022)
 def edge(A,B):
  a,b=V(A),V(B);n=ceil((a-b).length/1.53)
  for j in range(n):
   L(a.lerp(b,j/n),a.lerp(b,(j+1)/n),['gold','honey','ivory'],.086,.024,.153)
  for j in np.arange(.08,(a-b).length,.237):
   p=a.lerp(b,j/(b-a).length);L(p,p-V((0,0,R(.125,.363))),['gold','honey'],.078,.017)
 rg=['green','red'] if main else ['gold','gold','honey']
 panel((-5.62,-8.87,6.16),(5.62,-8.87,6.16),(3.3,-4.45,9.54),(-4,-4.45,9.54),30,rg)
 panel((5.65,-8.87,6.16),(5.65,.69,6.16),(3.3,.69,9.54),(3.3,-4.45,9.54),21,rg)
 panel((-5.62,-8.87,6.16),(-5.62,.26,6.16),(-4,-4.45,9.54),(-4,-4.45,9.54),20,['gold'] if not main else rg)
 panel((-5.62,.26,6.16),(5.62,.26,6.16),(3.3,-4.45,9.54),(-4,-4.45,9.54),0,rg)
 panel((.95,.686,6.16),(.95,-1.28,6.16),(3.3,-4.45,9.54),(3.3,.686,9.54),9,rg)
 for p in [[(1.23,.409,6.12),(5.39,.409,6.12),(3.3,.409,9.47)],[(1.23,.409,6.12),(1.23,-.52,6.12),(3.3,-.52,9.47),(3.3,.409,9.47)]]:
  face(k,'Winterputz',[P(*a) for a in p])
 # Main plane leads into the two projecting slopes.
 for j,x in enumerate(np.linspace(-4,3.24,24)):
  y=.26
  if x>.95:y=.26-(x-.95)*4.71/2.35
  if x< -2.37:y=.26-(-2.37-x)*4.71/1.7
  if y> -4.43:L((x,y,6.24+(.26-y)*3.38/4.71),(x,-4.45,9.62),rg[j%len(rg)],.142,.021)
 for A,B1 in [((5.61,-8.81,6.11),(5.61,.69,6.11)),((5.65,.72,6.13),(3.3,.72,9.54)),((3.3,.72,9.54),(.95,.72,6.12)),((.95,.32,6.1),(-2.39,.32,6.1)),((-5.61,.24,6.12),(-5.61,-8.87,6.12))]:
  edge(A,B1);rail(A,B1,.056)
 rail((3.3,.72,9.55),(3.3,-4.41,9.55),.104);rail((3.3,-4.45,9.56),(-4.03,-4.45,9.56),.096)
 for x in [-5.41,5.41]:
  if x>0:face(k,'Winterputz',[P(5.397,-8.65,6.11),P(5.397,.23,6.11),P(5.397,.23,6.47),P(5.397,-7.95,6.47)])
 # Four-sided short hipped roof on the stair bay.
 corners=[(-5.72,.81,6.59),(-2.28,.81,6.59),(-2.28,-2.91,6.59),(-5.72,-2.91,6.59)]
 for i,p in enumerate(corners):
  q=corners[(i+1)%4];peak=(-4,-1.14,8.81)
  panel(p,q,peak,peak,8,rg if main else ['red']);edge(p,q)
 B('stone',-3.45,-4.71,9.41,.63,.63,1.75);B('Graphit',-3.45,-4.71,10.33,.81,.81,.13)
 if main:
  star(P(2.07,-4.42,10.89),1.16,'ivory',roof,orient=-.08,thick=.036)
  star(P(2.07,-4.42,10.89),.81,'gold',roof,orient=-.08,thick=.026)
  rail((2.07,-4.42,9.53),(2.07,-4.42,11.31),.027)
  for dx in [-1.4,1.4]:rail((2.07+dx,-4.42,9.53),(2.07,-4.42,11.05),.012)
 for i,(x,y,z,r) in enumerate([(3.2,.51,6.83,.56),(4.25,.51,3.12,.52),(2.32,.51,3.04,.468),(-.71,.105,3.09,.465),(-3.92,.64,3.14,.47),(-3.51,.64,5.78,.372)]):
  snow(P(x,y,z),r,(['ice','ivory','ice','ice','ivory','ice'] if main else ['gold','ivory','gold','ice','gold','ivory'])[i],False,i%3)
 if main:
  for i,(y,z,r) in enumerate([(-1.88,3.64,.602),(-4.65,5.02,.566),(-7.09,3.34,.455)]):snow(P(5.5,y,z),r,'ice' if i!=2 else 'ivory',True,i)
  for y in [-1.65,-5.7]:wash(P(7.7,y,.54),'ffb32c',463,flakes,.65,P(5.4,y,3.1),110)
 for x in [3,-.87,-4.12]:
  wash(P(x,2.22,.55),'cde5ff' if main else 'ffb32f',127 if main else 251,flakes,.52,P(x,0,3.7),102)
 item(k,'Turmstraße '+('8' if main else '10'))
house(0,1);house(-16.09,-1)
wash((-7.45,-1.49,.55),'21ff69',513,flakes,.7,(-10.55,-1.42,3.63),102)
wash((-7.32,-3,1.7),'ffd584',30,court,1.4)

for x,y,z,h,power in [(5.9,-2.1,8.34,'20ff43',25),(5.9,-6.27,8.34,'ff2522',22),(-3.91,1.26,8.14,'21ff41',21),(-12.2,1.3,8.14,'ff1715',26),(-15,-1.49,8.94,'ffb42c',43),(-21.92,-3.76,8.2,'ffb42c',46)]:
 wash((x,y,z),h,power,roof,1.15)
