# Courtyard, seen through the gap between the houses
k=Kit()
cone(-1.64,-14.62,6.42,1.35,court,['gold','green','ivory','red'])
cone(6.7,-14.88,5.51,1.32,court,warm)
cone(-9.57,-13.32,3.8,.77,court,warm)
for i in range(13):
 t=i*tau/13;present(-1.64+1.54*cos(t),-14.62+1.54*sin(t),.16,R(.29,.55),court)
# Four candles on a 2.5 m evergreen wreath
for i in range(52):
 t=i*tau/52;x=5.32;y=-10.64+1.049*sin(t);z=2.025+1.049*cos(t)
 k.ell('Tanne',(x,y,z),(.15,.199,.19))
 for j in range(4):dot((x+.136,y+R(-.127,.127),z+R(-.135,.135)),pick(['gold','red','green']),.03,court)
 if i%13==0:
  k.bar('Weihnachtsrot',(5.535,y,z-.15),(5.535,y,z+.23),.092,12)
  k.ell(led('honey',court),(5.535,y,z+.315),(.048,.048,.095))
wash((5.99,-10.65,2.18),'ffb849',36,court,.7)
# Wood market cabin and strings over the drive
for i in range(18):
 k.box('Zimt' if i%2 else 'Kakao',-8.157+.23*i,-14.1,.612,.226,.122,.954)
for x in [-8.23,-4.17]:
 k.box('Kakao',x,-15.1,1.31,.152,2,2.4)
 k.box('Zimt',x,-14,1.31,.159,.152,2.4)
 line((x,-13.89,.16),(x,-13.89,2.54),warm,.106,.026,court)
k.box('Kakao',-6.2,-16.08,1.35,4.14,.136,2.51)
k.box('Zimt',-6.2,-14,1.113,4.23,.54,.11)
for q in [-1,1]:
 face(k,'Weihnachtsrot',[(-8.57,-15,3.16),(-3.83,-15,3.16),(-3.83,-15+q*1.41,2.52),(-8.57,-15+q*1.41,2.52)])
for z in [2.54,2.104]:line((-8.57,-13.55,z),(-3.83,-13.55,z),warm,.092,.026,court)
k.box('Tanne',-6.2,-13.66,2.317,4.75,.121,.46)
cu=bpy.data.curves.new('Waffelstube','FONT');cu.body='Waffeln   •   Glühwein';cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.337;cu.extrude=.008
cu.materials.append(M[led('silk',court)])
sign=obj('Advent • Waffelstube',cu,grp);sign.location=world(-6.2,-13.583,2.32);sign.rotation_euler=(pi/2,0,pi+angle)
for x in [-8.12,-4.28]:star((x,-13.54,2.32),.153,'honey',court,thick=.009)
for i in range(8):
 x=-7.63+i*.207
 k.bar('Winterputz',(x,-13.99,1.17),(x,-13.99,1.31),.057,10,.073)
 k.ell('Weihnachtsrot',(x,-13.99,1.31),(.063,.063,.01))
for i in range(4):
 k.box('mustard',-5.31,-13.98,1.19+i*.036,.328,.308,.031)
k.bar('Graphit',(-5.09,-15.76,.21),(-5.09,-15.76,1.48),.311,16)
for i in range(4):
 y=-3.48-2.85*i
 line((-10.64,y,4.36),(-5.34,y,4.36),warm,.146,.029,court,.009,.68)
 star((-7.96,y,3.51),.261,'gold',court,thick=.011)
wash((-6.15,-14.61,1.98),'ffb75a',89,court,.59)
wash((-6.44,-12.67,2.94),'ffb756',98,court,.89)
wash((-8,-7,3.09),'ffc455',101,court,1.09)
item(k,'Adventshof')
# Miniature visitors on the footpath and Santa on the sleigh
k=Kit()
shade('Pfirsich','e4a77d')
def visitor(x,y,z,s,coat,cap,a,santa=False):
 def P(u,v,h):return V((x+s*(u*cos(a)+v*sin(a)),y+s*(v*cos(a)-u*sin(a)),z+s*h))
 def E(m,p,sz):k.ell(m,P(*p),tuple(r*s for r in sz))
 def B(m,p,q,r,d=None):k.bar(m,P(*p),P(*q),r*s,12,(d or r)*s)
 for q in [-1,1]:
  w=q*.099
  if santa:
   B(coat,(w,0,.7),(w,.34,.64),.106)
   B('Asche',(w,.34,.64),(w,.36,.33),.086)
   E('Asche',(w,.416,.34),(.088,.154,.08))
  else:
   B('Nachtglas',(w,0,.79),(w,q*.089,.1),.084,.066)
   E('Asche',(w,.039+q*.089,.061),(.084,.137,.061))
 width=.29 if santa else .213
 B(coat,(0,0,.65),(0,0,1.3),width,width*.82)
 B(cap if not santa else 'Filz',(0,0,1.285),(0,0,1.376),.181)
 E('Pfirsich',(0,0,1.488),(.143,.148,.176))
 for q in [-1,1]:
  E('Asche',(.06*q,.135,1.511),(.013,.015,.017))
  p=(q*width*.89,0,1.214);b=(q*width*1.35,.067,.933);d=(q*.226,.18,.79)
  if santa:
   b=(q*.41,.126,1.04 if q<0 else 1.17);d=(q*.34,.39,1.14) if q<0 else (.48,.23,1.54)
  B(coat,p,b,.09);B(coat,b,d,.082)
  B('Filz' if santa else cap,d,tuple(V(d).lerp(V(b),.23)),.089)
  E('Asche',d,(.072,.081,.088))
 E(cap,(0,0,1.613),(.16,.16,.126))
 B('Filz' if santa else cap,(0,0,1.553),(0,0,1.625),.17)
 if santa:
  E('Pfirsich',(0,.155,1.469),(.039,.039,.037))
  E('Filz',(0,.13,1.305),(.166,.129,.179))
  for q in [-1,1]:E('Filz',(.069*q,.166,1.42),(.093,.053,.041))
  B(cap,(0,0,1.62),(-.113,-.055,1.93),.16,.045)
  B(cap,(-.113,-.055,1.93),(-.225,-.065,1.775),.063,.022)
  E('Filz',(-.225,-.065,1.77),(.065,)*3)
  B('Asche',(0,0,.817),(0,0,.905),.28)
  E('brass',(0,.278,.861),(.063,.015,.049))
  for h in [.989,1.071,1.155]:E('brass',(0,.264,h),(.022,)*3)
 else:E('Filz',(0,0,1.751),(.052,)*3)
k.box('Kakao',7.6,-4.91,1.06,.81,.39,.38)
k.box('Weihnachtsrot',7.6,-4.91,1.25,1.012,.476,.083)
visitor(7.6,-4.91,.56,1.15,'Weihnachtsrot','Weihnachtsrot',.36,True)
wash((8.47,-4.33,2.52),'ffcc87',16,yard,.52)
for x,y,s,a in [(-6.23,2.66,1,.98),(-6.57,3.21,.68,1.58),(-7.09,2.92,.98,1.73),(-8.63,.19,.91,2.71),(-8.22,-.37,.79,3.04),(-8.77,-.85,.99,3.6),(-9.51,3.28,1,-1.7),(-9.91,2.74,.61,-1.52),(-3.92,4.14,.91,3.41),(-3.33,4.17,.73,3.16),(3.38,4.28,.97,2.67),(4.03,4.24,.99,3.21),(4.53,4.07,.62,3.21),(-5.09,-12.86,.94,3.6),(-5.68,-12.74,.69,3.14),(-7.47,-12.06,.98,2.88),(-7.97,-11.89,1,2.25),(-6.64,-14.58,1.07,0)]:
 visitor(x,y,.139 if y<3.7 else .078,s,pick(['Himmelblau','Tanne','Mütze','Kakao','Graphit','Asche','Nachtglas']),pick(['Filz','Zimt','mustard','Mütze']),a)
item(k,'Besuch am Abend')
