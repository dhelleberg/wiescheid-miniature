"""Haus Graven. UTM 32N, one model unit per metre. Local axes parallel to the survey."""
import bpy,mathutils,random,pickle,numpy as np,sys
from pathlib import Path
from math import *
from mathutils import Vector as V
root=Path(__file__).resolve().parent
sc=bpy.context.scene
assert sc.objects.get('Haus Graven / Wasserburg') and not sc.objects.get('Burg • Bruchstein')
M={m.name:m for m in bpy.data.materials}
collections={c.name:c for c in bpy.data.collections}
nord=root.parent/'Nord';src=(nord/'atelier.py').read_text()
exec(src[src.index('def group('):src.index('pal=dict')])
exec(src[src.index('def newmat'):src.index('for k,h in pal.items()')])
exec(src[src.index('def mesh'):src.index('C,D,trees,')])
exec(src[src.index('def point'):src.index('wide=cam')])
exec((nord/'vehicles.py').read_text().split('def finishMat')[0])
random.seed(1656);R=random.uniform;pick=random.choice
angle=radians(-33)
c,s=cos(angle),sin(angle)
def world(x,y,z):return (-395+c*x-s*y,784+s*x+c*y,z)
def item(k,name):
 o=obj('Burg • '+name,k.make(name),'Haus Graven')
 o.location=world(0,0,0);o.rotation_euler.z=angle
 return o
def slab(k,m,x1,x2,y1,y2,z1,z2):
 k.box(m,(x1+x2)/2,(y1+y2)/2,(z1+z2)/2,x2-x1,y2-y1,z2-z1)
def face(k,m,vs):
 i=len(k.v);k.v.extend(vs);k.poly(m,range(i,i+len(vs)))
def shade(name,col,scale=0,bump=.055):
 m,bs=newmat(name,col,.84)
 if scale:noise(m,bs,col,scale,.38,bump,(1,1,1.4))
for name,col in [('Fuge','968672'),('Haustein','c5b697'),('Kalk','d6c6ab'),('Sockel','615d46'),('Granit','797468'),('Kies','c1ae92'),('Burgdach','524440'),('Mauerwerk','b49b77'),('Sandstein','caac82'),('Kiesweg','b7a688')]:
 shade(name,col,3.8 if name!='Kies' else 12)
for name,col in [('Laden','234638'),('Rahmen','e7dec9'),('Nische','211e1a'),('Bleigrau','514a42'),('Rinne','51453b'),('Efeu','2c4b26'),('Traube','45612b'),('Ranke','66823b'),('Rose','b72537'),('Flachs','fbf0d7'),('Linde','697d39'),('Klinker','936343'),('Kupfer','678176'),('Biber','604e45')]:shade(name,col)
stones=['a48e75','b09b7e','aa9272','938470','ae967c','bdab90','b09d86','9a8974']
for i,h in enumerate(stones):shade('Rhein'+str(i),h,5,.029)
for name in ['Haus Graven / Wasserburg','Haus Graven / Innenhof','Hoflinde']:
 o=sc.objects[name];o.hide_render=True;o.hide_set(True);o.hide_viewport=True
# Street openings on the gate wing are real geometry. The entrance aligns with the OSM centreline.
k=Kit()
slab(k,'Fuge',-23.98,23.22,-18.86,-8.56,-4.37,3.58)
slab(k,'Fuge',14.55,23.36,-13.1,20.46,-4.36,3.38)
slab(k,'Fuge',-24.06,-15.73,-10.03,15.46,-4.32,3.22)
slab(k,'Fuge',-24.06,-15.73,19.24,20.47,-4.32,3.22)
towers=[(-23.46,-17.32,6.42,3.32,7.53),(22.10,-16.73,7.05,3.45,7.88)]
for x,y,w,z,h in towers:slab(k,'Fuge',x-w/2,x+w/2,y-w/2,y+w/2,-4.33,z)
cy=17.35;cz=.12;rad=1.89
for i in range(32):
 a,b=i*pi/32,(i+1)*pi/32
 y0=cy-rad*cos(a);z0=cz+rad*sin(a);y1=cy-rad*cos(b);z1=cz+rad*sin(b)
 k.skin('Mauerwerk',[[(x,y0,z0),(x,y1,z1),(x,y1,3.22),(x,y0,3.22)] for x in [-24.06,-15.73]])
item(k,'Bruchstein')
# Normal-local façade coordinates. Positive depth always faces outside.
walls=Kit();trim=Kit();green=Kit();glass=Kit()
def pt(t,d,z):return (ox+u*t+v*d,oy+v*t-u*d,z)
def box(k,m,t,d,z,w,b,h):
 X,Y,Z=pt(t,d,z);k.box(m,X,Y,Z,w if u else b,b if u else w,h)
def beam(k,m,t,d,z,T,D,Z,r):k.bar(m,pt(t,d,z),pt(T,D,Z),r,6)
def surface(x,y,dx,dy):
 global ox,oy,u,v
 ox,oy,u,v=x,y,dx,dy
def stone(a,b,low,top,arch=False):
 z=low
 while z<top-.04:
  H=min(R(.17,.33),top-z);x=a
  while x<b-.05:
   w=min(R(.34,.92),b-x)
   if not arch or abs(x+w/2-cy)>2.01+w/2 or z>2.12:
    col='Rhein'+str(random.randrange(8)) if z>-3.11 else pick(['Granit','Sockel'])
    box(walls,col,x+w*.5,.006,z+H/2,w-.017,R(.033,.087),H-.019)
   x+=w
  z+=H
def win(x,z,w,h,shutters=False,small=False):
 box(trim,'Nische',x,.067,z,w+.19,.091,h+.21)
 box(trim,'Kalk' if shutters else 'Haustein',x,.08,z+h/2+.116,w+.36,.18,.18)
 box(trim,'Granit',x,.12,z-h/2-.121,w+.34,.33,.13)
 col=pick(['glass','glass','glass','hearth','sheen','amber']) if not small else pick(['glass','glass','glass','Nische','hearth'])
 box(glass,col,x,.12,z,w,.045,h)
 for q in (-1,1):
  box(trim,'Rahmen' if not small else 'Bleigrau',x+q*w/2,.15,z,.061,.099,h+.073)
  box(trim,'Rahmen' if not small else 'Bleigrau',x,.15,z+q*h/2,w,.099,.063)
  if shutters:
   t=x+q*(w*.76+.102)
   box(trim,'Laden',t,.107,z,w*.47,.11,h+.03)
   for e in [-1,1]:box(trim,'forest',t,.173,z+e*h*.34,w*.46,.055,.074)
   for j in [-1,0,1]:box(trim,'forest',t+j*w*.121,.169,z,.021,.022,h)
   for j in [-1,1]:box(trim,'black',t-q*w*.067,.21,z+j*h*.34,w*.29,.034,.036)
 if not small:
  for i in [-1,0,1]:box(trim,'Rahmen',x,.176,z+i*h/4,w,.07,.031 if i else .06)
  box(trim,'Rahmen',x,.182,z,.054,.088,h)
 else:
  for j in [-1,1]:box(trim,'wire',x+j*w*.18,.175,z,.046,.048,h+.06)
def door(t):
 z=-.82
 box(trim,'Sandstein',t,.088,z,1.97,.2,2.81);box(trim,'Nische',t,.2,z,1.62,.12,2.59)
 for i in range(10):box(trim,'Laden',t+(i-4.5)*.148,.27,z-.145,.137,.08,2.17)
 box(glass,'hearth',t,.31,z+1.052,1.44,.05,.31)
 for i in range(-2,3):box(trim,'Rahmen',t+i*.255,.36,z+1.056,.04,.046,.32)
 box(trim,'Granit',t,.32,-2.116,2.3,.83,.21)
 box(trim,'brass',t+.32,.37,-.91,.24,.1,.049)
 for i in [-1,1]:
  box(trim,'wire',t+i*1.14,.28,.16,.29,.26,.54)
  box(glass,'amber',t+i*1.14,.31,.16,.23,.27,.39)
def pipe(t,z=3.22):
 beam(trim,'Rinne',t,.18,-3.48,t,.18,z,.071)
 for h in [-2.3,-.48,1.55,2.93]:beam(trim,'steel',t,.18,h,t,.18,h+.047,.083)
def ivy(t0,height,spread,flowers=False):
 for j in range(10):
  x=t0+R(-.36,.36);z=-2.31;dx=R(-spread,spread);h=R(.62,1)*height
  for i in range(16):
   X=x+R(-.14,.14)+dx/16;Z=z+h/16
   beam(green,'bark',x,.186,z,X,.182,Z,.019)
   for _ in range(8):
    t=X+R(-.24,.24);d=R(.205,.31);H=Z+R(-.24,.24);r=R(.055,.175)
    face(green,pick(['Traube','Efeu','Traube','Ranke']),[pt(t-r,d,H),pt(t,d+.05,H-r*1.4),pt(t+r,d,H+.017),pt(t+.04,d-.05,H+r)])
    if flowers and random.random()<.033:green.ell('Rose',pt(t,d+.096,H),(.089,.087,.093))
   x,z=X,Z
# South curtain and two flanking pavilions
surface(0,-18.86,1,0);stone(-20.25,18.57,-3.95,3.57)
for i,x in enumerate([-18.3,-15,-11.8,-8.6,-5.35,-2.15,1.1,4.35,7.58,10.82,14.1,17.1]):
 win(x,1.53 if i%4 else 1.44,.63,.88,small=True)
 if i in (0,3,7,10):win(x,-1.34,.57,.65,small=True)
for t in [-19.94,-4.25,18.29]:pipe(t)
for x,y,w,z,h in towers:
 for dx,dy in [(1,0),(0,1),(0,-1),(-1,0)]:
  surface(x+dy*w/2,y-dx*w/2,dx,dy)
  stone(-w/2,w/2,-4,z)
  if dx==1 or (dy*x>0):
   win(.04,1.43,.68,1.08,small=True);win(.04,-1.41,.48,.74,small=True)
  for q in [-1,1]:
   for i in range(21):
    width=.48 if i%2 else .32
    box(trim,'Haustein',q*(w-width)/2,.043,-3.47+.324*i,width,.103,.304)
# Side elevations
surface(23.36,0,0,1);stone(-13.21,20.46,-3.97,3.37)
for i,t in enumerate([-11,-7.55,-4.2,-.8,2.65,6,9.55,12.85,16.3,18.96]):
 win(t,1.53,.61,.8,small=True)
 if i in [1,3,6,8]:win(t,-1.17,.77,.94,small=True)
for t in [-12.71,4.59,19.94]:pipe(t)
surface(-24.06,0,0,-1);stone(-15.46,14.02,-4,3.22);stone(-20.47,-19.24,-3.92,3.22)
for x in [-13.5,-10.5,-7.3,-4.3,-1.2,2.2,5.5,8.75,11.86]:win(x,1.42,.65,.92,small=True)
for x in [2.4,6.3,10.5]:win(x,-1.31,.53,.78,small=True)
# Courtyard windows
surface(0,-8.56,-1,0);stone(-14.55,15.73,-2.6,3.58)
for i,x in enumerate([-12.9,-9.6,-6.32,-3, .31,3.61,6.9,10.23,13.55]):
 win(x,1.86,.97,1.31,True)
 if i==4:door(x)
 else:win(x,-.86,1.09,1.71,True)
for x in [-14,14.9,4.94]:pipe(x,3.6)
for t in [-11.23,-1.27,8.72]:ivy(t,5.53,1.37,True)
surface(14.55,0,0,-1);stone(-20.46,8.56,-2.56,3.38)
for i,x in enumerate([-18.9,-15.55,-12.3,-9,-5.78,-2.5,.75,4.03,7.01]):
 win(x,1.68,.9,1.28,True)
 if i in (2,7):door(x)
 else:win(x,-.79,1.02,1.65,True)
for x in [-17.2,-7.2,2.33]:ivy(x,5.44,1.3,True)
surface(-15.73,0,0,1);stone(-8.56,15.46,-2.6,3.22);stone(19.24,20.47,-2.6,3.22)
for i,t in enumerate([-6.52,-3.28,-.05,3.18,6.37,9.61,12.84]):
 win(t,1.64,.95,1.14,True)
 if i in (0,5):door(t)
 else:win(t,-.85,1.04,1.62,True)
for t in [-4.94,1.62,11.27,14.67,19.91]:ivy(t,5.68,1.16,t<13)
# Gate surrounds and a simplified pair of heraldic shields.
for q in [1,-1]:
 surface(-15.73 if q==1 else -24.06,0,0,q)
 t=cy*q
 for i in range(19):
  a=i*pi/19+.004;b=(i+1)*pi/19-.004
  end=2.32 if i!=9 else 2.46
  trim.skin('Kalk' if i%2 else 'Haustein',[[pt(t+r*cos(theta),d,cz+r*sin(theta)) for r,theta in [(rad,a),(end,a),(end,b),(rad,b)]] for d in [-.09,.22]])
 for side in [-1,1]:
  for j in range(7):box(trim,pick(['Kalk','Haustein']),t+side*2.091,.083,cz-.18-j*.369,.422,.303,.351)
  box(trim,'Kalk',t+side*2.091,.115,cz,.57,.45,.118)
 box(trim,'Granit',t,.08,2.77,1.52,.23,.69)
 box(trim,'Kalk',t,.23,2.78,1.39,.14,.56)
 for j in (-1,1):
  T=t+j*.265
  face(trim,'oxblood' if j==1 else 'navy',[pt(T+dx,.319,2.81+dz) for dx,dz in [(-.19,.17),(-.17,-.1),(0,-.249),(.17,-.1),(.19,.17)]])
  beam(trim,'brass',T-.128,.33,2.713,T+.135,.33,2.925,.035)
 if q<0:
  for t1 in [-14.45,-19.94]:ivy(t1,5.25,.78)
# Stone gables and upper lights
for x,w,h,e in [(-19.89,8.33,8.2,3.22),(18.955,8.81,8.3,3.38)]:
 surface(x,20.44, -1,0)
 stone(-w/2,w/2,-3.04,e)
 for z in np.arange(e,h-.18,.23):
  wd=(w/2)*(h-z-.15)/(h-e)
  if wd>.13:stone(-wd,wd,z,z+.23)
 for t in [-2.1,0,2.1]:
  win(t,1.39,.73,1.1,small=True)
  win(t,-1.03,.79,1.28)
 win(0,4.84,.85,1.18,small=True)
 face(walls,'Mauerwerk',[pt(-w/2,0,e),pt(w/2,0,e),pt(0,0,h)])
item(walls,'Mauerschichten');item(trim,'Fensterläden und Portal');item(green,'Rosen und Efeu');item(glass,'Sprossenfenster')
# Pantile courses with raised overlaps, edge caps and lead gutters
roof=Kit()
def section(A,B,C,D):
 a,b,c0,d=map(V,[A,B,C,D])
 n=(b-a).cross(d-a).normalized()
 if n.z<0:n=-n
 face(roof,'Burgdach',[A,B,C,D] if (b-a).cross(d-a).z>0 else [D,C,B,A])
 count=round((a-d).length/.264)
 for i in range(count):
  p=a.lerp(d,i/count);q=b.lerp(c0,i/count)
  roof.bar('Biber',p+n*.008,q+n*.008,.022,5)
  if i%2==0:
   num=max(1,int((p-q).length/.42))
   for j in range(num):
    r=(j+.21*(i%4))/num
    P=p.lerp(q,r)
    Q=a.lerp(b,r).lerp(d.lerp(c0,r),min(1,(i+2)/count))
    if (Q-P).length>.01:roof.bar('Burgdach',P+n*.02,Q+n*.02,.021,4)
 roof.bar('Rinne',a,b,.102,8)
def gable(x0,x1,y0,y1,z,h):
 x=(x0+x1)/2
 for X in (x0-.21,x1+.21):
  A=(X,y0,z);B=(X,y1,z);C=(x,y1,h);D=(x,y0,h)
  section(A,B,C,D);roof.bar('Burgdach',B,C,.128,8)
 roof.bar('Burgdach',(x,y0,h),(x,y1,h),.162)
gable(-24.06,-15.73,-12.97,20.74,3.22,8.21)
gable(14.55,23.36,-12.97,20.74,3.38,8.33)
# Close the two gable ends where the courtyard wings rise above the main roof
for x,w,h,z in [(-19.895,8.33,8.21,3.22),(18.955,8.81,8.33,3.38)]:
 face(roof,'Mauerwerk',[(x-w/2,-12.97,z),(x+w/2,-12.97,z),(x,-12.97,h)])
for y in [-19.07,-8.34]:
 section((-23.99,y,3.57),(23.16,y,3.57),(23.16,-13.7,7.19),(-23.99,-13.7,7.19))
roof.bar('Burgdach',(-23.99,-13.7,7.19),(23.16,-13.7,7.19),.17)
for x,y,w,z,h in towers:
 r=w*.5+.214
 P=[(x+q*r,y+t*r,z) for q,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for i,A in enumerate(P):
  section(A,P[(i+1)%4],(x,y,h),(x,y,h));roof.bar('Burgdach',A,(x,y,h),.094)
 roof.bar('Rinne',(x,y,h),(x,y,h+.56),.038,6)
 roof.ell('Kupfer',(x,y,h+.26),(.141,.141,.161))
for x in [-12.5,10.22]:
 roof.box('Haustein',x,-13.54,7.38,.83,.72,2.68)
 roof.box('Rinne',x,-13.54,8.77,1.04,.91,.167)
 roof.box('Klinker',x,-13.54,8.99,.69,.58,.32)
item(roof,'Dachlandschaft')
# Gravel drive and lawn, with a circular island around the linden
yard=Kit()
slab(yard,'Kies',-15.72,14.54,-8.55,20.43,-2.62,-2.068)
slab(yard,'Kiesweg',-36.5,-15.64,15.46,19.24,-2.53,-2.061)
for x0,x1 in [(-13.96,-2.64),(.07,12.85)]:
 slab(yard,'lawn0',x0,x1,-7.12,-1.55,-2.07,-2.024)
 for y in [-7.12,-1.55]:
  for x in np.arange(x0,x1-.51,.57):yard.box('Haustein',x+.27,y,-2.014,.546,.118,.123)
yard.bar('lawn1',(-.58,6.8,-2.09),(-.58,6.8,-2.01),4.61,64)
for i in range(72):
 t=i*tau/72
 def rim(q,z):return (-.58+4.66*cos(q),6.8+4.66*sin(q),z)
 yard.bar('Haustein',rim(t,-2.013),rim(t+.08,-2.013),.097,5)
# Wooden benches, planters and café tables
for i in range(3):
 x=-10.89;y=1.61+i*5.16
 yard.bar('wood',(x,y,-2.07),(x,y,1.23),.064)
 for j in range(12):
  def canopy(t,r,h):return (x+r*cos(t*tau/12),y+r*sin(t*tau/12),h)
  a,b=canopy(j,2.24,.55),canopy(j+1,2.24,.55)
  face(yard,'Flachs' if j%2 else 'cream',[a,b,(x,y,1.16)])
  face(yard,'Flachs',[a,b,canopy(j+1,2.24,.414),canopy(j,2.24,.414)])
  yard.bar('walnut',a,(x,y,1.13),.016,4)
 yard.ell('Rinne',(x,y,1.23),(.12,.12,.099))
 for q in [-1,1]:
  X=x+1.02*q
  for j in range(7):yard.box('wood',X+(j-3)*.153,y,-1.27,.14,1.79,.084)
  for t in [-1,1]:
   for w in [-1,1]:yard.box('wire',X+t*.428,y+w*.72,-1.675,.058,.058,.79)
   for w in [-1,1]:
    Y=y+t*1.24;U=X+w*.327
    yard.box('walnut',U,Y,-1.62,.49,.5,.085)
    for k in range(3):yard.box('wood',U,Y+t*.24,-1.49+.133*k,.48,.06,.113)
    for l in [-1,1]:yard.box('wire',U+l*.183,Y,-1.85,.049,.079,.454)
  yard.bar('cream',(X,y,-1.22),(X,y,-1.03),.088)
  yard.ell('Rose',(X,y,-.99),(.119,.127,.108))
for x in [-13.89,-7.79,-2.59,.07,6.83,12.84]:
 for y in [-1.57,-7.12]:
  yard.bar('Granit',(x,y,-2.07),(x,y,-1.62),.33,10,.437)
  yard.ell('Traube',(x,y,-1.27),(.51,.52,.52))
for x in [-4,3.2]:
 for y in [13.7,14.88]:
  for i in range(4):yard.box('wood',x,y+i*.102,-1.61,2.3,.092,.075)
  for j in [-1,1]:yard.box('wire',x+j*.84,y+.15,-1.827,.106,.284,.487)
# Gate bollards, wrought iron railings and lanterns
for y in [15.52,19.13]:
 for x in [-35.6,-33.5,-31.4,-29.3,-27.2,-25.1]:
  yard.box('wire',x,y,-1.59,.094,.094,1.23)
  yard.ell('Rinne',(x,y,-.91),(.104,.104,.104))
 for h in [-1.03,-1.64]:yard.bar('wire',(-35.6,y,h),(-24.2,y,h),.044)
for x in [-5.7,5.4]:
 yard.box('Sandstein',x,19.74,-1.37,.57,.61,1.51)
 yard.box('Granit',x,19.74,-.56,.73,.77,.15)
 yard.box('hearth',x,19.74,-.25,.356,.359,.52)
 yard.bar('wire',(x,19.74,.01),(x,19.74,.32),.42,4,.065)
item(yard,'Burgcafé')
# Courtyard linden with distinct limbs and many small tufts.
lime=Kit()
lime.bar('bark',(-.58,6.8,-2.16),(-.58,6.8,2.77),.378,11,.248)
for j in range(32):
 a=j*2.39996;h=R(2.6,6.54);r=R(1.13,3.54)*min(1,(8.63-h)*.357)
 A=(-.58,6.8,R(-.12,2.52));B=(-.58+r*cos(a),6.8+r*sin(a),h)
 lime.bar('bark',A,B,.109,7,.034)
 for k in range(15):
  t=R(0,tau);r=R(.13,1.396);f=R(.49,.985)
  lime.ell(pick(['Laub 01','Laub 12','Laub 07','Linde','Laub 10']),(B[0]+r*cos(t),B[1]+r*sin(t),B[2]+R(-.66,.914)),(f,f,f*.88))
item(lime,'Hoflinde')
# Pull back stray survey crowns from the moat directly beside the keep.
for o in bpy.data.collections['Grün • nDOM'].objects:
 if o.type!='MESH' or not len(o.data.vertices) or not o.data.attributes.get('Dimensions'):continue
 me=o.data;P=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',P.ravel())
 X,Y=P[:,0]+395,P[:,1]-784
 U,W=X*c+Y*s,-X*s+Y*c
 ids=np.where(((U>-27.6)&(U<26.9)&(W>-22)&(W<22.6))|((U<-20)&(U>-37)&(W>12)&(W<23)))[0]
 if len(ids):
  for i in ids:me.attributes['Dimensions'].data[i].vector=(.001,.001,.001)
  me.update()
# Set the underwater ground just below the mapped south-side waterline.
terrain=sc.objects['Geobasis NRW • DGM1 & DOP'].data
assert len(terrain.vertices)==1801*2421
for X in range(-443,-343):
 for Y in range(738,821):
  U=(X+395)*c+(Y-784)*s;W=-(X+395)*s+(Y-784)*c
  if -28<U<27 and -28<W<-17.58:
   p=terrain.vertices[(1600-Y)*1801+1080+X]
   if abs(p.co.x-X)<.01 and abs(p.co.y-Y)<.01:p.co.z=min(-4.05,p.co.z)
terrain.update()
reeds=sc.objects['Haus Graven / Schilf'].data
for i in range(0,len(reeds.vertices),8):
 p=reeds.vertices[i].co;X=p.x+395;Y=p.y-784
 if -27<X*c+Y*s<26 and -21< -X*s+Y*c<21.7:
  for j in range(i,min(i+8,len(reeds.vertices))):reeds.vertices[j].co.z-=3.7
reeds.update()
# More varied water reflections and a stone edge beneath the northern terrace.
m=M['moat'];bs=m.node_tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.117
bs.inputs['Metallic'].default_value=.47
for node in m.node_tree.nodes:
 if node.type=='BUMP':node.inputs['Distance'].default_value=.084
detail=Kit()
slab(detail,'Granit',-15.78,14.61,20.36,20.55,-3.39,-2.14)
for i in range(47):
 detail.box('Haustein',-15.44+i*.645,20.46,-2.075,.637,.39,.164)
# Tapered carved shield panels and the date stone over the arch
for q in (1,-1):
 surface(-15.73 if q==1 else -24.06,0,0,q)
 for j in [-1,1]:
  for dx,h in [(-.058,.026),(.058,.026),(0,-.076)]:
   detail.ell('brass',pt(q*cy+j*.265+dx,.336,2.809+h),(.024,.024,.024))
 for side in (-1,1):
  beam(detail,'wire',q*cy+side*2.35,.14,1.28,q*cy+side*2.35,.55,1.28,.034)
  box(detail,'wire',q*cy+side*2.35,.55,1.04,.293,.255,.446)
  box(detail,'hearth',q*cy+side*2.35,.55,1.03,.256,.269,.35)
  detail.bar('wire',pt(q*cy+side*2.35,.55,1.23),pt(q*cy+side*2.35,.55,1.42),.246,4,.038)
 # Small date plaque
 box(detail,'Haustein',q*cy,.212,2.349,.82,.22,.262)
 font=bpy.data.curves.new('Jahreszahl','FONT');font.body='1 6 5 6';font.align_x='CENTER';font.align_y='CENTER';font.font=bpy.data.fonts['Georgia Regular'];font.size=.2;font.extrude=.007;font.materials.append(M['Nische'])
 ob=obj('Burg • Jahreszahl',font,'Haus Graven')
 ob.location=world(*pt(q*cy,.334,2.349));ob.rotation_euler=(pi/2,0,angle+q*pi/2)
# Path from the lawn to the cafe, drain run and a few pots.
for t in range(35):
 for q in (-1,1):detail.box('Granit',-1.22+q*1.17,-8.51+.21*t,-2.044,.13,.198,.064)
for i in range(83):
 detail.box('Haustein',-14.65+i*.348,-7.72,-2.028,.336,.152,.084)
for x,y in [(-14.11,14.74),(-14.08,8.52),(-14.05,4.35),(13.36,5.1),(12.97,-4.42),(3.8,-7.62)]:
 detail.bar('rust',(x,y,-2.064),(x,y,-1.548),.264,12,.358)
 detail.bar('Klinker',(x,y,-1.579),(x,y,-1.518),.391,12)
 for j in range(15):
  X=x+R(-.26,.26);Y=y+R(-.26,.26);z=R(-1.51,-1.19)
  detail.ell('Traube',(X,Y,z),(.125,.117,.146))
  if j%2:detail.ell(pick(['Rose','cream']),(X,Y,z+.104),(.083,.074,.086))
# Border planting
for i in range(25):
 t=R(-.8,1.6);X=26.23+2.24*cos(t);Y=21.55+4.41*sin(t)
 detail.ell(pick(['Laub 01','Laub 12','Linde']),(X,Y,R(-1.91,-.76)),(1.38,1.49,1.53))
item(detail,'Hofdetails')

# Aim lights at the side of the walls that faces the moat.
for i,o in enumerate(sorted((o for o in sc.objects if o.name.startswith('Burglicht')),key=lambda o:o.name)):
 a,b,X,Y=[(-23,-24,-23,-20),(-15,-22,-15,-18.5),(-6,-22,-6,-18.5),(4,-22,4,-18.5),(14,-22,14,-18.5),(22,-24,22,-20),(27,-7,23,-7),(27,7,23,7),(-28,-7,-24,-7),(-28,6,-24,6)][i]
 point(o,world(a,b,-3.22),world(X,Y,1.75))
for i,(x,y,z) in enumerate([(-19.1,17.35,1.39),(-10,6,.22),(-11.1,11.7,.164),(-11,1.45,.17),(-1,-6,1.41),(13,9,1.64),(12,-4,1.48)]):
 obj('Laterne • Burghof',bpy.data.lights['Vorfeld'],'Licht / Burg').location=world(x,y,z)
# Additional viewpoints, including a view into the courtyard.
def lens(name,eye,aim,width,aperture):
 A=V(world(*eye));B=V(world(*aim));D=(A-B).length
 o=cam(name,B,0,45,D,width,aperture)
 point(o,A,B);o.data.clip_start=.35
 return o
burg=sc.objects['05  •  Haus Graven']
court=lens('13  •  Burghof',(15,49,26),(-5.65,5,1.03),48,.042)
gate=lens('14  •  Torbogen',(-1.5,19.1,1.2),(-15.6,13.55,.18),15.95,.095)
front=lens('15  •  Wasserburg',(40,-88,24),(0,-9,1.12),78,.041)
sc.camera=burg
sc.frame_set(1004)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  space=a.spaces.active;space.camera=burg;space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=14;space.region_3d.view_camera_offset=(.08,0)
bpy.context.view_layer.update()
print('Castle meshes',[(o.name,len(o.data.polygons)) for o in sc.objects if o.name.startswith('Burg •') and o.type=='MESH'],flush=True)
if __name__=='__main__':
 bpy.ops.wm.save_as_mainfile(filepath=str(root/'tests'/'proof.blend'),compress=True,relative_remap=False)
