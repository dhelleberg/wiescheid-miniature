# Geometry kit for swept body panels, tyres, aircraft and small details
class Kit:
 def __init__(self):
  self.v=[];self.f=[];self.names=[];self.mi=[];self.sm=[]
 def poly(self,m,ids,smooth=False):
  if m not in self.names:self.names.append(m)
  self.f.append(tuple(ids));self.mi.append(self.names.index(m));self.sm.append(smooth)
 def skin(self,m,rings,smooth=False,caps=True):
  n=len(rings[0]);start=len(self.v)
  for ring in rings:self.v.extend(ring)
  for j in range(len(rings)-1):
   a=start+j*n
   for i in range(n):
    k=(i+1)%n;self.poly(m,(a+i,a+k,a+n+k,a+n+i),smooth)
  if caps:
   self.poly(m,range(start+n-1,start-1,-1));self.poly(m,range(len(self.v)-n,len(self.v)))
 def bar(self,m,A,B,radius,n=8,r2=None):
  a,b=V(A),V(B);normal=(b-a).normalized()
  u=normal.orthogonal().normalized();v=normal.cross(u).normalized()
  self.skin(m,[[p+(cos(k*tau/n)*u+sin(k*tau/n)*v)*r0 for k in range(n)] for p,r0 in [(a,radius),(b,radius if r2 is None else r2)]],True)
 def box(self,m,x,y,z,w,d,h):
  self.skin(m,[[(x+dx*w/2,y+dy*d/2,Z) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for Z in [z-h/2,z+h/2]])
 def ell(self,m,pt,scale):
  self.skin(m,[[(pt[0]+scale[0]*cos(j)*cos(i),pt[1]+scale[1]*cos(j)*sin(i),pt[2]+scale[2]*sin(j)) for i in np.arange(16)*tau/16] for j in np.linspace(-1.54,1.54,9)],True)
 def make(self,name):
  me=simple(name,self.v,self.f,self.names,self.mi);me.polygons.foreach_set('use_smooth',np.array(self.sm,dtype=bool));return me
def finishMat(key,h,r=.24,metal=.35):
 m,b=newmat(key,h,r,metal);b.inputs['Coat Weight'].default_value=.47;return m
for key,h in [('cranberry','ad252a'),('lagoon','27737e'),('sapphire','264870'),('pearl','f5f0e2'),('pine','315e4d'),('saffron','efa628'),('metallic','91979d'),('merlot','802637'),('coal','2b3038'),('sport','ec4930')]:
 finishMat(key,h)
finishMat('chrome','c5c6c3',.21,.83);finishMat('carGlass','172e40',.12,.42)
newmat('tyre','18191b',.64);newmat('plate','f5f1ed',.46);newmat('dash','222531',.62)
def autoMesh(m,model):
 k=Kit();wagon=model==1;van=model==2
 def section(x,w,l,h):
  t=h-l
  return [(x,y*w,l+t*z) for y,z in [(-.87,0),(.87,0),(.99,.16),(1,.58),(.96,.88),(.85,.98),(0,1.03),(-.85,.98),(-.96,.88),(-1,.58),(-.99,.16)]]
 k.skin(m,[section(*a) for a in [(-2.2,.77,.27,.87),(-2.12,.896,.21,1),(-1.73,.943,.192,1.04),(-.9,.954,.19,1.01),(.65,.951,.189,.976),(1.38,.938,.208,.93),(2.02,.862,.222,.818),(2.19,.78,.26,.735),(2.22,.72,.345,.651)]],True)
 h=1.53 if wagon else (1.72 if van else 1.438)
 tail=-1.98 if wagon or van else -1.72
 back=-1.62 if wagon or van else -.98
 def cabin(x,w,H):
  return [(x,w*y,.905+(H-.905)*z0) for y,z0 in [(-1,0),(1,0),(.824,.9),(.755,.98),(0,1.038),(-.755,.98),(-.824,.9)]]
 k.skin('carGlass',[cabin(*a) for a in [(tail,.84,1.02),(back,.85,h-.04),(-.42,.88,h),(.45,.86,h-.03),(1.18,.87,.96)]])
 k.skin(m,[section(x,w,H-.058,H+.053) for x,w,H in [(back-.085,.655,h-.031),(back+.15,.712,h),(-.27,.719,h+.012),(.408,.682,h-.025),(.52,.635,h-.066)]],True)
 for q in (-1,1):
  k.bar(m,(tail,q*.81,1),(back,q*.69,h),.066)
  k.bar(m,(.445,q*.69,h-.02),(1.16,q*.846,.964),.053)
  k.bar('dash',(-.34,q*.7,h-.014),(-.32,q*.885,.98),.052)
  k.bar('chrome',(tail,q*.872,1.025),(1.14,q*.868,.953),.019)
  k.bar('tyre',(-.95,q*.94,.248),(.96,q*.94,.248),.061)
  k.bar(m,(.88,q*.87,1.02),(.81,q*1.012,1.08),.035)
  k.ell(m,(.81,q*1.04,1.08),(.118,.095,.073))
  for i in [-1.03,-.065]:
   k.bar('chrome',(i,q*.944,.854),(i+.168,q*.944,.854),.023)
  if wagon:
   k.bar('chrome',(back,q*.523,h+.075),(.42,q*.523,h+.057),.033)
  k.ell('headlamp',(2.132,q*.619,.686),(.108,.207,.066))
  k.ell('taillamp',(-2.166,q*.64,.787),(.089,.206,.091))
  k.box('plate',q*2.223,0,.443,.022,.49,.114);k.box('sapphire',q*2.239,-.203,.443,.011,.044,.114)
  for i in [-1.394,1.399]:
   A=lambda j:(i,q*j,.346)
   k.bar('tyre',A(.708),A(.972),.354,24)
   k.bar('chrome',A(.976),A(.994),.225,20)
   k.bar('dash',A(.995),A(1.002),.184,18)
   for theta in np.arange(6)*pi/3:k.bar('chrome',A(1.007),(i+.18*cos(theta),q*1.007,.346+.18*sin(theta)),.021,5)
   k.bar('chrome',A(1.008),A(1.02),.056,10)
 k.box('tyre',2.213,0,.552,.047,.98,.219)
 for i in [.502,.56,.621]:k.box('chrome',2.242,0,i,.014,.96,.012)
 k.box('rubber',-2.186,0,.318,.041,1.47,.085)
 return k.make(m+' • '+['Limousine','Kombi','Crossover'][model])
models=[autoMesh(key,i%3) for i,key in enumerate(['cranberry','lagoon','sapphire','pearl','pine','saffron','metallic','merlot','coal','sport','pearl','metallic','sapphire','coal','pearl'])]
def floorZ(x,y):
 i=x+1080;j=1600-y;a,b=int(i),int(j)
 return float((D[b,a]*(1-i+a)+D[b,a+1]*(i-a))*(1-j+b)+(D[b+1,a]*(1-i+a)+D[b+1,a+1]*(i-a))*(j-b))
for i,(x,y,a) in enumerate(parked):
 if min(hypot(x-X,y-Y) for X,Y in [(45,4),(253,22),(-89,-16)])<9:continue
 o=obj('Parken %03d'%i,models[i%len(models)],'Verkehr / Parken');o.location=(x,y,floorZ(x,y)+.156);o.rotation_euler=(0,-atan((floorZ(x+cos(a),y+sin(a))-floorZ(x-cos(a),y-sin(a)))/2),a)
# Interpolated arclength paths, opposing right-hand lanes
head=lampdata('Abblendlicht','SPOT','fff0c8',176,'Vehicles',.105,49)
tail=lampdata('Rücklicht','POINT','ff2613',4.2,'Vehicles',.15)
def attachLight(name,data,parent,position,aim=None):
 o=obj(name,data,'Licht / Verkehr');o.parent=parent;o.location=position
 if aim:point(o,position,aim)
 return o
cars=[]
for num,pts in enumerate(paths):
 cu=bpy.data.curves.new('Fahrweg %02d'%num,'CURVE');cu.dimensions='3D';cu.twist_mode='Z_UP';cu.use_path=True;cu.path_duration=1152
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.points.foreach_set('co',np.asarray(np.column_stack([pts,np.ones(len(pts))]),'f').ravel());sp.use_cyclic_u=True
 route=obj('Fahrweg %02d'%num,cu,'Verkehr / Fahrwege');route.hide_render=True;route.display_type='WIRE'
 length=np.linalg.norm(pts-np.roll(pts,1,axis=0),axis=1).sum()
 cnt=[8,6,6,6,7,6,8,7][num]
 start=(np.linalg.norm(pts[:,:2]-[52 if num==0 else 21,6],axis=1).argmin()/len(pts)) if num<2 else .076*num
 for j in range(cnt):
  o=obj('Fahrt %02d.%02d'%(num,j),models[(num*3+j*5+j//3)%len(models)],'Verkehr / Fahrt')
  sz=[.968,1,.97,1.015][j%4];o.scale=(sz,sz,sz)
  con=o.constraints.new(type='FOLLOW_PATH');con.target=route;con.forward_axis='FORWARD_X';con.up_axis='UP_Z';con.use_fixed_location=True;con.use_curve_follow=True
  offset=(start+j/cnt+.017*sin(j*1.67))%1
  rate=[7.55,7.83,8.52,8.9,10.26,9.91,9.57,9.44][num]/length/24
  drive(con,'offset_factor','(%.9f+(frame-1)*%.12f*s)%%1.0'%(offset,rate),[('s','Cars')])
  for side in (-1,1):attachLight('Fahrlicht',head,o,(2.27,side*.62,.693),(10.1,side*1.28,-.35))
  attachLight('Heck',tail,o,(-2.45,0,.58))
  cars.append(o)
# Bidirectional regional unit. The consist remains entirely on the bridge approach and grade.
zug=sc.objects['Bahn / Roter Regionalzug']
orig=V((402.72,38.2,15.58));zug.data.transform(mathutils.Matrix.Translation(-orig))
for i,delta in enumerate([66.04,343,.00694*343]):
 drive(zug,'location','%.8f+%.8f*sin((frame-1)*s*0.005454153912)'%(orig[i],delta),[('s','Train')],i)
for side in [-1,1]:
 beam=lampdata('Spitzensignal','SPOT','fff2cd',1400,'Vehicles',.23,38)
 nightExpr='d*d*v*1400*(%d*cos((frame-1)*s*0.005454153912)>0)'%side
 drive(beam,'energy',nightExpr,[('d','Dusk'),('v','Vehicles'),('s','Train')])
 pos=(side*9.39,side*48.82,1.92+side*.336)
 attachLight('Zuglicht',beam,zug,pos,(side*13,side*68,.05))
 m=M['locofront' if side>0 else 'locoback'];bs=m.node_tree.nodes.get('Principled BSDF')
 inputs=[('d','Dusk'),('v','Vehicles'),('s','Train')]
 for i,(fw,rev) in enumerate([(1,1),(.89,.008),(.68,.003)]):
  drive(bs.inputs['Emission Color'],'default_value','%f if %d*cos((frame-1)*s*.005454153912)>0 else %f'%(fw,side,rev),inputs,i)
print('Rolling stock',len(cars),flush=True)
