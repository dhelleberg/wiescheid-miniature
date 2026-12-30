finishMat('GFK','f9f8ef',.22,.13);finishMat('Dayglow','ff4826',.245,.1);finishMat('Haube','17314b',.08,.55)
def sailplane(tip):
 k=Kit()
 # Narrow oval cross-sections along a composite fuselage
 def fus(m,sections):
  k.skin(m,[[(x,w*cos(a),z+h*sin(a)) for a in np.arange(24)*tau/24] for x,w,h,z in sections],True)
 fus('GFK',[(-5.4,.046,.066,.19),(-5.17,.097,.113,.17),(-4.4,.122,.123,.123),(-2.2,.164,.155,.067),(-1.3,.203,.219,.03),(-.6,.295,.324,0),(0,.345,.406,.0),(.62,.365,.432,-.024),(1.4,.34,.363,-.075),(2,.27,.25,-.11),(2.42,.125,.139,-.12),(2.53,.031,.04,-.11)])
 fus('Haube',[(.065,.204,.039,.309),(.35,.312,.219,.28),(.93,.327,.296,.238),(1.39,.306,.267,.185),(1.82,.241,.15,.13),(2.05,.112,.03,.095)])
 def panel(m,pts):
  # swept, tapered, slightly cambered airfoil
  k.skin(m,[[(x+c*t,y,z+c*w) for t,w in [(.5,0),(.461,.032),(.24,.065),(-.07,.062),(-.5,.0),(-.08,-.027),(.26,-.036),(.47,-.02)]] for x,y,z,c in pts],True)
 for q in (-1,1):
  panel('GFK',[(0,0,.148,1.04),(-.03,2.4*q,.186,.94),(-.11,5.63*q,.295,.692),(-.23,7.61*q,.415,.46),(-.29,8.24*q,.481,.347)])
  panel(tip,[(-.29,8.24*q,.481,.347),(-.404,8.93*q,.59,.22),(-.63,9.05*q,1.01,.102)])
  panel('GFK',[(-5.07,0,1.54,.81),(-5.24,q*1.41,1.607,.384)])
  panel(tip,[(-5.24,q*1.41,1.607,.384),(-5.27,q*1.636,1.617,.245)])
  k.bar('zinc',(-.325,q*4.5,.319),(-.407,q*8.15,.496),.012,5)
  k.bar(tip,(2.21,q*.209,-.07),(.645,q*.368,-.038),.035)
  k.bar(tip,(.645,q*.368,-.038),(-1.58,q*.207,.028),.03,7,.01)
 k.skin('GFK',[[(x1,-w,z),(x2,-w,z),(x2,w,z),(x1,w,z)] for x1,x2,w,z in [(-5.37,-4.06,.078,.15),(-5.42,-4.66,.055,1.28),(-5.43,-4.79,.037,1.55)]])
 k.box(tip,-5.074,0,1.34,.71,.12,.17)
 k.bar('tyre',(.075,-.067,-.4),(.075,.067,-.4),.15,12)
 k.bar('tyre',(-5.15,-.045,.025),(-5.15,.045,.025),.081,10)
 return k.make('Segler • '+tip)
sail=[sailplane(k) for k in ['Dayglow','sapphire','cranberry']]
for i,(x,y) in enumerate([(-349,1137),(-372,1130),(-395,1124),(-273,1151)]):
 o=obj('Startbereit %d'%(i+1),sail[i%3],'Segelflug / Boden');o.location=(x,y,floorZ(x,y)+.565);o.rotation_euler=(-.09,.085,1.81 if i!=3 else .29)
# Glide in a banked circuit aligned with the runway. Both paths close at 48 seconds.
air=[]
for i,(x,y,z0,rx,ry,rise,phase,turn) in enumerate([(-484,1351,70,287,145,38,-pi/2,1),(-625,915,131,153,153,8,.35,-1)]):
 o=obj(['D-7158 • Platzrunde','D-4481 • Thermik'][i],sail[i],'Segelflug / Flug')
 air.append(o)
 def av(prop,formula,j):
  drive(o,prop,formula.replace('T','(%f+(frame-1)*%.11f*s)'%(phase,turn*tau/1152)),[('s','Gliders')],j)
 a=.291
 av('location',f'{x}+{rx*cos(a):.6f}*cos(T)-{ry*sin(a):.6f}*sin(T)',0)
 av('location',f'{y}+{rx*sin(a):.6f}*cos(T)+{ry*cos(a):.6f}*sin(T)',1)
 av('location',f'{z0}+{rise}*sin(T)',2)
 av('rotation_euler',f'{turn}*(.39+.195*cos(2*T))*min(1.5,s*s)' if i==0 else '-.258*min(1.5,s*s)',0)
 av('rotation_euler',f'-.089*{turn}*cos(T)' if i==0 else '.036*cos(T)',1)
 av('rotation_euler',f'{a}+atan2({turn*ry}*cos(T),{-turn*rx}*sin(T))',2)
# Tracking cameras retain a natural horizon
glide=cam('07  •  Platzrunde',(0,0,0),-39,24,128,50,.063)
c=glide.constraints.new(type='COPY_LOCATION');c.target=air[0];c.use_offset=True
follow=cam('08  •  Express',(0,0,0),61,21,298,134,.027)
c=follow.constraints.new(type='COPY_LOCATION');c.target=zug;c.use_offset=True
detail=cam('09  •  Turmstraße • Fahrt',(0,0,0),126,14,54,23,.082)
c=detail.constraints.new(type='COPY_LOCATION');c.target=cars[0];c.use_offset=True
# A clipped linden in the castle court, pollarded trunks and tucked dormer windows
def detailTrees():
 kit=Kit();rr=random.Random(818)
 for x,y,rad,H in [(-390,792,3.8,8.4),(-392,781,.94,2.4),(-389,779,1,2.6),(-387,777,.9,2.4)]:
  h=floorZ(x,y)
  kit.bar('bark',(x,y,h-.15),(x,y,h+.79*H),rad*.072,10,rad*.042)
  for n in range(32):
   t=n*2.39;r0=rad*rr.uniform(.28,.76);Z=h+H*.79+rad*rr.uniform(-.45,.49)
   kit.ell('Laub %02d'%rr.choice([1,3,7,10,15]),(x+r0*cos(t),y+r0*sin(t),Z),(rad*.46,rad*.46,rad*.48))
 obj('Hoflinde',kit.make('Linden'), 'Haus Graven')
detailTrees()
sc.camera=glide;sc.frame_set(1);bpy.context.view_layer.update()
for o in air:print(o.name,o.matrix_world.translation[:])
