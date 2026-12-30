# Wire reindeer. The paired teams face the street, and a second group runs along the fence.
k=Kit()
def lightbody(x,y,z,rx,ry,rz,col,bodies,amount,zone=yard):
 k.ell(led(bodies,zone),(x,y,z),(rx,ry,rz))
 for j in range(amount):
  t=j*2.39996;u=(j+.5)/amount*2-1;d=sqrt(1-u**2)
  dot((x+1.02*rx*d*cos(t),y+1.02*ry*d*sin(t),z+rz*u),col,.012,zone)
def deer(x,y,size,a,lit=True,rack=True):
 body='snow' if lit else 'silk';cold='cold' if lit else 'honey';edge='ice' if lit else 'gold'
 def pos(u,v,h):return V((x+size*(u*cos(a)+v*sin(a)),y+size*(v*cos(a)-u*sin(a)),.154+h*size))
 def ell(u,v,h,rx,ry,rz,m):
  rings=[]
  for t in np.linspace(-1.54,1.54,10):
   rings.append([pos(u+rx*cos(t)*cos(j),v+ry*cos(t)*sin(j),h+rz*sin(t)) for j in np.arange(16)*tau/16])
  k.skin(led(body,yard),rings,True)
  for j in range(m):
   t=j*2.4;z=(j+.5)*2/m-1;d=1.03*sqrt(1-z*z)
   dot(pos(u+rx*d*cos(t),v+ry*d*sin(t),h+rz*z),pick([cold,edge]),.014*size)
 def rod(A,B,r,t=None):
  p,q=pos(*A),pos(*B)
  k.bar(led(body,yard),p,q,r*size,8,(t if t else r)*size)
  line(p+V((r*size,0,0)),q+V(((t or r)*size,0,0)),edge,.064,.013,yard,0)
 ell(0,0,.68,.158,.398,.211,95)
 ell(0,.381,1.168,.116,.153,.127,38);ell(0,.526,1.139,.093,.113,.082,21)
 rod((0,.198,.72),(0,.369,1.157),.136,.081)
 rod((0,-.331,.77),(0,-.463,.891),.077,.019)
 k.ell(led('red',yard),pos(0,.621,1.143),(.034*size,)*3)
 k.bar('Weihnachtsrot',pos(0,.304,.94),pos(0,.325,.991),.128*size,10,.12*size)
 for q in [-1,1]:
  k.ell('Asche',pos(q*.111,.436,1.198),(.024*size,)*3)
  rod((q*.072,.338,1.204),(q*.205,.243,1.34),.043,.014)
  for j in [-1,1]:
   v=.24*j
   knee=(q*.104,v+(.04 if j==1 else -.081),.32)
   rod((q*.094,v,.63),knee,.073,.042)
   rod(knee,(q*.107,v+q*.079,.026),.043,.031)
  if rack:
   for pts in [[(q*.055,.32,1.24),(q*.122,.289,1.474),(q*.242,.24,1.59),(q*.288,.162,1.77)],[(q*.123,.293,1.47),(q*.089,.29,1.635)],[(q*.236,.254,1.582),(q*.324,.357,1.69)],[(q*.089,.309,1.39),(q*.212,.42,1.53)]]:
    trace([pos(*p) for p in pts],edge,.044,.014,yard,.012)
for i in range(3):
 for q in [-1,1]:deer(7.6+q*.551,-2.61+i*1.35,1 if i!=1 else .89,.129,True,i!=1)
for x,y,a,size,lit in [(1.48,1.79,1.33,1.03,True),(2.81,1.89,1.59,.841,True),(3.86,1.784,1.04,.98,True),(9.9,-4.88,.45,1.19,False),(10.96,-5.7,.58,.833,False),(-3.17,1.71,.82,.866,False)]:
 deer(x,y,size,a,lit)
for q in [-1,1]:
 trace([(7.6+q*.558,y,h) for y,h in [(-3.64,1.36),(-2.282,1.12),(-.91,1.053),(.48,1.12)]],'honey',.136,.016,yard,.007)
for x,y in [(7.6,.47),(7.7,-2.4),(2.07,2.1),(10,-4.77)]:
 wash((x,y,1.76),'85bcff' if x<9 else 'ffb951',15,yard,.7)
# High-backed sleigh with curled gold runners, star embroideries and presents.
sx,sy=7.6,-4.99
k.box('Weihnachtsrot',sx,sy,.646,1.53,2.28,.49)
k.box('Weihnachtsrot',sx,sy-.99,1.09,1.55,.19,1.08)
k.box('Zimt',sx,sy-.426,.951,1.55,.48,.23)
for q in [-1,1]:
 X=sx+.69*q
 pts=[(X,sy-1.42,.248),(X,sy-1.26,.205),(X,sy+.97,.205),(X,sy+1.34,.3),(X,sy+1.48,.5),(X,sy+1.51,.68),(X,sy+1.39,.774),(X,sy+1.28,.71)]
 trace(pts,'gold',.052,.017,yard,.028)
 for y in [sy-.74,sy+.68]:k.bar('brass',(X,y,.2),(X,y,.55),.046)
 X=sx+.79*q
 curve=[(X,sy+j,z) for j,z in [(-1.16,.47),(1.14,.47),(1.26,1.04),(1.16,1.22),(.97,1.185),(.67,.935),(.27,.861),(-.24,1.12),(-.76,1.57),(-1.16,1.66),(-1.16,.47)]]
 face(k,'Weihnachtsrot',curve[:-1]);trace(curve,'blue',.063,.025,yard,.014)
 for j in range(3):star((X+q*.038,sy-.79+j*.77,.754 if j else .957),.195,'gold',yard,orient=pi/2,thick=.014)
for z in [.54,.86]:trace([(sx-.723,sy+1.17,z),(sx+.723,sy+1.17,z)],'red',.058,.026,yard,.015)
for j in range(4):star((sx-.56+j*.368,sy+1.166,.703),.132,'blue',thick=.013)
def present(x,y,z,size,zone):
 m=pick(['cherry','ocean','fir','silk']);k.box(led(m,zone),x,y,z+size/2,size,size,size)
 for q in [-1,1]:
  k.box('brass',x+q*size*.505,y,z+size/2,.016,size*.142,size)
  k.box('brass',x,y+q*size*.505,z+size/2,size*.142,.016,size)
  k.ell(led('honey',zone),(x+q*size*.103,y,z+size*1.063),(.099,.047,.044))
for j in range(3):present(sx-.437+j*.438,sy-.518,1.092,R(.283,.446),yard)
wash((sx,sy+.36,1.64),'ff6354',26,yard,.41)
# A little colony of illuminated animals in the lawn lights.
def penguin(x,y,z0,size,ang):
 def p(u,v,h):return (x+(u*cos(ang)+v*sin(ang))*size,y+(v*cos(ang)-u*sin(ang))*size,z0+h*size)
 def E(m,u,v,h,r,d,z):k.ell(m,p(u,v,h),(r*size,d*size,z*size))
 blue=led('ocean',yard)
 E(blue,0,0,.29,.166,.155,.264);E(blue,0,.022,.525,.129,.124,.144)
 E(led('snow',yard),0,.068,.282,.145,.131,.218)
 k.bar('mustard',p(0,.112,.51),p(0,.224,.492),.049*size,7,.009)
 for q in [-1,1]:
  E('mustard',q*.079,.064,.034,.069,.112,.028)
  E('Eis',q*.061,.121,.542,.039,.037,.041);E('Asche',q*.061,.145,.545,.021,.021,.023)
  k.bar(blue,p(q*.134,0,.382),p(q*.242,.022,.202),.054*size,7,.021*size)
  for n in range(9):dot(p(.156*q,0,.148+.034*n),'blue',.013)
for j,(x,y) in enumerate([(10.04,-.66),(10.6,-.91),(11.196,-.6),(10.5,-.05),(8.64,1.77),(7.85,1.77),(8.96,2.26),(5.4,2.017),(5.08,1.73),(11.47,-2.78),(9.96,-2.96),(9.65,-2.38),(10.7,-2.143),(11.71,1.05)]):
 penguin(x,y,.164,R(.67,1.13),R(-.12,1.4))
def bunny(x,y,size):
 def part(dx,dy,h,w,d,r,amt):
  lightbody(x+dx*size,y+dy*size,.149+h*size,w*size,d*size,r*size,'ice','snow',amt)
 part(0,0,.186,.166,.221,.19,28);part(.015,.102,.382,.121,.13,.122,17)
 for q in [-1,1]:
  part(q*.053,.081,.56,.035,.044,.138,6)
  k.ell('Asche',(x+q*.068*size,y+.196*size,.152+.417*size),(.018,)*3)
for X,Y in [(11.8,2.49),(11.37,2.135),(10.707,2.548),(9.19,-3.65),(9.82,-3.972),(6.13,-2.1),(.09,1.621),(-.49,2.21),(-2.1,1.33)]:
 bunny(X,Y,R(.69,1.18))
for j in range(18):
 x=R(5.96,11.86);y=R(-8.14,-6.27)
 k.bar(led('silk',yard),(x,y,.156),(x,y,.377),.064,8)
 k.bar(led('cherry',yard),(x,y,.354),(x,y,.491),.164,10,.053)
for x,y in [(9.61,-1.47),(-.74,2.23),(11.6,1.06)]:
 wash((x,y,.71),'7194ff',8,yard,.551)
item(k,'Rentiere und Schlitten')
