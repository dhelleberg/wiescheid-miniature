# The low net on the lawn and the blue-white fringe along the pavements.
k=Kit()
warm=['gold','gold','honey','ivory'];cool=['blue','blue','blue','cold','ice']
for i,y in enumerate(np.arange(-10.9,3.54,.259)):
 x0=-5.49 if y>.69 else 5.57
 for x in np.arange(x0+R(0,.15),12.28,.181):
  dot((x,y+.038*sin(.7*x),.173+R(-.006,.013)),warm,R(.011,.019))
 wire.bar('Tanne',(x0,y,.153),(12.3,y,.153),.006,4)
def fence(A,B,mode):
 a,b=map(V,[A,B]);span=(b-a).length;unit=(b-a)/span;n=ceil(span/1.94)
 def F(t,z):return a+unit*t+V((0,0,z))
 for i in range(n+1):
  p=F(span*i/n,.54);k.box('Graphit',*p,.076,.076,1.016)
  k.ell('brass',F(span*i/n,1.08),(.072,.072,.077))
 for h in [.26,.98]:k.bar('Graphit',F(0,h),F(span,h),.033,6)
 for t in np.arange(0,span,.135):k.bar('wire',F(t,.24),F(t,.98),.009,4)
 for t in np.arange(0,span,.079):
  u=t*n/span%1
  top=1.008-.197*sin(u*pi)
  length=R(.163,.472)
  for j in np.arange(0,length,.094):
   p=F(t,top-j);p.x+=R(-.027,.027);p.y+=R(-.024,.024)
   dot(p,mode,R(.013,.023))
 for i in range(n):
  t=span*(i+.5)/n;z=.527
  star(F(t,z),.217,'gold' if i%2 else 'ice',yard,orient=atan2(unit.y,unit.x),thick=.009)
 for t in np.arange(.82,span,2.38):
  p=F(t,.42);wash(p+V((.15,.22,.07)),'284bff' if mode==cool else 'ffb75a',21 if mode==cool else 9.4,yard,.43)
fence((-5.38,3.58,0),(12.41,3.58,0),cool)
fence((12.41,3.58,0),(12.41,-10.96,0),cool)
fence((-20.18,3.45,0),(-10.71,3.45,0),warm)
fence((5.64,-11.23,0),(12.4,-11.23,0),warm)
# Curved hanging strings, on branching brown trunks.
def willow(x,y,h,rad,zone=yard):
 k.bar('walnut',(x,y,.11),(x,y,h*.78),.081,7,.034)
 for j in range(24):
  t=j*2.4;d=R(.4,1)*rad;z=h*R(.75,1)
  P=V((x+d*cos(t),y+d*sin(t),z))
  A=V((x,y,h*.52));mid=A.lerp(P,.64)+V((0,0,.221))
  k.bar('walnut',A,mid,.035,5,.018);k.bar('walnut',mid,P,.018,5,.009)
  line(P,P+V((.095*cos(t),.095*sin(t),-z*R(.52,.87))),warm,.087,.015,zone,.006)
  line(mid,P,warm,.108,.014,zone,0)
 wash((x,y,h*.52),'ffbd51',20,zone,.69)
for i,(x,y) in enumerate([(6.77,-9.41),(9.08,-8.79),(11.3,-7.59),(11.58,-4.17)]):willow(x,y,[3.19,2.44,2.76,2.38][i],.91)
def birch(x,y,h,col):
 k.bar('stone',(x,y,.1),(x,y,h*.84),.065,7,.024)
 for j in range(16):
  t=j*2.4;d=R(.18,.32)*h;z=h*(.55+.45*j/16)
  p=V((x,y,z-.92));q=V((x+d*cos(t),y+d*sin(t),z))
  k.bar('stone',p,q,.023,6,.007)
  line(p,q,col,.078,.016,yard,0)
  for l in [-1,1]:
   b=p.lerp(q,R(.44,.67));e=b+V((.33*cos(t+l*.91),.33*sin(t+l*.91),.51))
   k.bar('stone',b,e,.012,4);line(b,e,col,.078,.016,yard,0)
 wash((x,y,h*.72),'ffdf8a',43,yard,.92)
birch(-12.22,1.94,4.4,warm);birch(-17.72,1.82,3.8,warm);birch(8.43,-11.91,5.61,['violet','ice','gold'])
for x,y,r in [(-4.22,1.32,.93),(5.15,1.24,.704),(6.19,-4.95,.743),(-15,1.55,.727)]:
 for j in range(24):
  t=j*2.4;f=r*R(.13,.74)
  k.ell('Tanne',(x+f*cos(t),y+f*sin(t),.23+r*R(.26,.86)),(r*.42,r*.42,r*.43))
 for j in range(215):
  t=2.4*j;z=(j/215)**.92;f=r*sqrt(1-z*z)*1.075
  dot((x+cos(t)*f,y+sin(t)*f,.44+z*r*1.14),warm,.022)
 wash((x,y+.37,1.46),'ffc065',14,yard,.42)
# Gilded garden lanterns
for x,y in [(10.5,2.96),(5.87,2.8),(.61,2.89),(-4.7,2.94),(-10.99,2.81),(-16.64,2.64)]:
 for a,b,r,t in [(.14,.28,.218,.173),(.28,.64,.129,.054),(.64,1.52,.052,.045),(1.52,1.63,.068,.168)]:
  k.bar('brass',(x,y,a),(x,y,b),r,10,t)
 k.bar(led('silk',yard),(x,y,1.65),(x,y,2),.135,6,.208)
 k.bar('brass',(x,y,2.01),(x,y,2.18),.249,6,.035)
 for a in range(6):
  t=tau*a/6
  k.bar('brass',(x+.138*cos(t),y+.138*sin(t),1.64),(x+.216*cos(t),y+.216*sin(t),2.02),.018,5)
 k.ell('brass',(x,y,2.206),(.043,.043,.074))
 wash((x,y,1.87),'ffd072',12.5,yard,.29)
# Golden star tree next door, and two gift-trimmed cone trees.
def cone(x,y,h,r,zone,col):
 k.bar('forest',(x,y,.12),(x,y,h),r,14,.026)
 for j in range(16):
  a=tau*j/16
  line((x+r*1.04*cos(a),y+r*1.04*sin(a),.18),(x,y,h),col,.103,.018,zone,.005)
 for j in range(40):
  t=j*2.4;z=j/42;d=r*(1-z)
  k.ell(led(pick(['cherry','gold','fir']),zone),(x+d*cos(t),y+d*sin(t),.2+z*(h-.2)),(.061,.061,.061))
 star((x,y,h+.28),.41,'ivory',zone,thick=.019)
 wash((x,y+.69,h*.44),'ffd68e',41,zone,.63)
cone(-14.67,1.98,3.48,.85,yard,warm)
star((-14.67,1.93,4.23),1.03,'gold',yard,thick=.034)
for x in [-19.45,-11.51]:
 for i in range(17):
  k.bar('Tanne',(x,2.77,.16),(x,2.77,1.55),.15,8)
  a=i*2.4;dot((x+.167*cos(a),2.77+.167*sin(a),.21+i*.079),pick(['green','red','gold']),.043)
item(k,'Lichtergarten')
