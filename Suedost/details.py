from terrain import *
code=Path('prepare.py').read_text()
exec(code[code.index('def pack(C):'):code.index('pickle.dump')])
random.seed(705)
spots=[];patio=[];parking=[]
g='Gravenberg / Fachwerk'
a=atan2(28.42,6.69)
def pt(u,v,h):return 88.61+u*cos(a)-v*sin(a),-522.58+u*sin(a)+v*cos(a),h
def B(m,u,v,h,w,d,t):block(g,m,*pt(u,v,h),w,d,t,a)
for lo,hi in [(0,10.2),(12.9,19.5),(22.3,29.24)]:
 for h in [7.54,10.03,10.42,12.58]:B('ebony',(lo+hi)/2,.046,h,hi-lo,.19,.16)
 for i,u in enumerate(np.linspace(lo+.08,hi-.08,round((hi-lo)/3.35)+1)):
  B('ebony',u,.055,10.05,.17,.22,5.25)
 for u in np.linspace(lo+.08,hi-.08,round((hi-lo)/3.35)+1)[:-1]:
  for h in [8.88,11.55]:
   for k in [0,1]:
    U=u+.89+1.57*k
    B('trim',U,.072,h,.99,.21,1.58);B(pick(['glass','sheen','hearth']),U,.18,h,.85,.07,1.39)
    B('trim',U,.23,h,.046,.06,1.41);B('trim',U,.23,h+.20,.89,.06,.047)
    B('forest',U+(-.61 if k==0 else .61),.153,h,.34,.16,1.49)
    for dh in [-.5,.5]:B('black',U+(-.61 if k==0 else .61),.24,h+dh,.31,.05,.05)
    B('forest',U,.26,h-.8,1.07,.42,.18)
    for off in np.arange(-.45,.5,.136):
     B(pick(['poppy','leaf','blush','poppy']),U+off,.37,h-.67,.18,.26,R(.12,.27))
  for j in [0,1]:
   rod(g,'ebony',pt(u+.12+1.55*j,.14,10.43),pt(u+1.56+1.55*j,.14,10.04),.073,5)
B('forest',20.88,3.8,8.35,1.83,.21,2.38)
B('slate',20.88,2.25,9.34,3.2,4.6,.24)
for i in [-1,1]:B('chalk',20.88+i*1.12,4.03,8.2,.22,.21,2.24)
B('forest',6.9,.26,10.21,6.35,.17,.58)
# Roof dormers on the street slope
for u in [2.4,6.1,10.2,14.4,18.3,22.3,26.4]:
 B('slate',u,-2.16,14.3,1.97,2.61,1.74)
 B('trim',u,-.83,14.44,1.52,.12,1.27);B('glass',u,-.74,14.44,1.31,.1,1.10)
 B('trim',u,-.67,14.44,.07,.07,1.11);B('graphite',u,-2.12,15.23,2.27,3.17,.19)
# Round garden roof and glazed lantern on the south wing.
g='Gravenberg / Dachgarten'
x,y=105.36,-546
rod(g,'zinc',(x,y,10.94),(x,y,11.12),10.51,32)
rod(g,'reed',(x,y,11.12),(x,y,11.19),9.9,32)
for i in range(150):
 t=R(0,tau);r=R(2.4,9.5)
 block(g,pick(['leaf','reed','wild','chaff']),x+r*cos(t),y+r*sin(t),11.23,.13,.17,.1,t)
rod(g,'trim',(x,y,11.18),(x,y,11.68),2.02,16)
rod(g,'sheen',(x,y,11.69),(x,y,12.41),1.92,16,.47)
for i in range(16):
 t=tau*i/16
 rod(g,'silver',(x+1.94*cos(t),y+1.94*sin(t),11.69),(x+.46*cos(t),y+.46*sin(t),12.43),.055,5)
# Glazing and folded metal seams along the main roof
for u in [4.1,10.9,17.7,24.5,31.3,38.1]:
 B('zinc',u,-11.2,13.07,5.23,2.13,.53)
 B('glass',u,-11.2,13.38,4.96,1.94,.13)
 for q in range(-2,3):B('silver',u+q*.96,-11.2,13.47,.07,2,.07)
for u in np.arange(2,39,1.34):
 B('zinc',u,-10.65,12.86,.037,11.23,.08)
for u in [5,8,14,18,23,29,33,37]:
 B('zinc',u,-14.5,13.11,1.47,1.34,.57)
 B('trim',u,-14.5,13.49,1.29,1.15,.24)
for i in range(6):
 u=R(12,21)
 B('gutter',u,-6.8,13.61,.62,.61,1.59)
 B('steel',u,-6.8,14.48,.78,.71,.18)

# Courtyard tables with fabric parasols.
g='Gravenberg / Biergarten'
for i,(x,y) in enumerate([(123,-489),(128,-492),(133,-495),(138,-498),(124,-495),(129,-499),(134,-502),(121,-501),(127,-505),(133,-507),(116.5,-506),(120,-510)]):
 h=z(x,y)
 patio.append((x,y,h+2.35))
 rod(g,'walnut',(x,y,h),(x,y,h+3.45),.072,9)
 rod(g,'wood',(x,y,h+.69),(x,y,h+.83),1.04,12)
 for j in range(8):
  t=j*pi/4;v=t+pi/4
  p=(x+2.32*cos(t),y+2.32*sin(t),h+2.73);q=(x+2.32*cos(v),y+2.32*sin(v),h+2.73)
  face(g,('forest' if i%3 else 'cream') if j%2 else ('canopy' if i%3 else 'trim'),[p,q,(x,y,h+3.52)])
  rod(g,'stone',p,(x,y,h+3.51),.019,4)
 for j in range(5):
  t=j*tau/5
  for r,H,d,w in [(1.37,.43,.48,.12),(1.6,.71,.085,.59)]:
   block(g,'wood',x+r*cos(t),y+r*sin(t),h+H,d,.53,w,t)
  for q in [-1,1]:block(g,'gutter',x+1.37*cos(t)+q*.19*sin(t),y+1.37*sin(t)-q*.19*cos(t),h+.21,.065,.09,.43,t)
for i in [0,1,3,5,6,9,10,12]:
 parking.append((54.5+1.61*i,-544+2.27*i,-.58))
for i in [1,3,4,8,11,15,16,19,23,24,27,28]:
 parking.append((188+i*2.9,-577+.023*i,pi/2))
# Pitch coordinates follow the surveyed touchlines, with the slight crown of the turf.
a=.0129
def P(x,y,h=0):return 236.5+x*cos(a)-y*sin(a),-646.8+x*sin(a)+y*cos(a),8.19-.000196*x*x+h
def line(x,y,X,Y,r=.088,h=.04,m='paint'):
 n=max(1,ceil(abs(X-x)/4))
 p=P(x,y,h)
 for j in range(1,n+1):
  q=P(x+(X-x)*j/n,y+(Y-y)*j/n,h);rod(g,m,p,q,r,6);p=q
g='Sportpark / Kunstrasen'
for i in range(-18,18):
 for j in range(16):
  x=2.04*i;y=(j-8)*6.89
  face(g,'pitch'+str(j%2),[P(x,y),P(x+2.04,y),P(x+2.04,y+6.89),P(x,y+6.89)])
line(-33,0,33,0)
for i in range(100):
 t=i*tau/100;v=t+tau/100;line(9.15*cos(t),9.15*sin(t),9.15*cos(v),9.15*sin(v))
for y in [0,41.5,-41.5]:rod(g,'paint',P(0,y),P(0,y,.07),.235,12)
for side in [-1,1]:
 line(33*side,-52.5,33*side,52.5);line(-33,52.5*side,33,52.5*side)
 for w,d in [(20.16,16.5),(9.16,5.5)]:
  Y=(52.5-d)*side
  line(-w,Y,w,Y)
  for q in [-w,w]:line(q,Y,q,52.5*side)
 for t in np.linspace(-.925,.925,35)[:-1]:
  v=t+1.85/34;line(9.15*sin(t),side*(41.5-9.15*cos(t)),9.15*sin(v),side*(41.5-9.15*cos(v)))
 y=side*52.5
 for x in [-3.66,3.66]:
  rod(g,'paint',P(x,y),P(x,y,2.45),.091,8);rod(g,'trim',P(x,y,2.45),P(x,y+side*2),.052)
 rod(g,'paint',P(-3.66,y,2.45),P(3.66,y,2.45),.093,8)
 for x in np.linspace(-3.66,3.66,34):rod(g,'trim',P(x,y,2.44),P(x,y+side*2),.017,4)
 for h in np.arange(.1,2.44,.22):line(-3.65,y+side*(2-h*.82),3.65,y+side*(2-h*.82),.018,h,'trim')
 for x in [-33,33]:
  rod(g,'trim',P(x,y),P(x,y,1.65),.038,6)
  face(g,'signal',[P(x,y,1.65),P(x+.5,y,1.49),P(x,y,1.29)])
 for x in range(-20,21,4):rod(g,'forest',P(x,56*side,-.7),P(x,56*side,6),.084,6)
 for h in np.arange(.3,6.1,.38):line(-20,56*side,20,56*side,.019,h,'wire')
 for y in range(-54,55,3):rod(g,'steel',P(side*37.2,y,-.55),P(side*37.2,y,1.12),.049,6)
 line(side*37.2,-54,side*37.2,54,.068,1.12,'trim')
 for y in [-43,0,43]:
  x=38.7*side
  rod(g,'silver',P(x,y,-1.7),P(x,y,16.8),.212,9,.108)
  block(g,'steel',*P(x,y,16.6),.33,3.4,.22,a)
  for t in [-1,0,1]:
   block(g,'graphite',*P(x,y+t,17.2),.61,.91,.92,a)
   block(g,'LED',*P(x-side*.321,y+t,17.2),.046,.82,.79,a)
  spots.append((P(x-side*.4,y,17.2),P(6*side,y*.73)))
# A friendly match
g='Sportpark / Spiel'
for s in [-1,1]:
 for i,(u,v) in enumerate([(0,48),(9,31),(-12,33),(21,19),(-19,13),(-4,7),(8,2),(27,-6),(-16,-11),(5,-24),(-6,-18)]):
  x=u*s+R(-2,2);y=v*s+R(-2,2);m='mustard' if i==0 else 'signal' if s>0 else 'navy'
  rod(g,m,P(x,y,.83),P(x,y-.07,1.48),.195,8,.27)
  rod(g,'skin',P(x,y-.07,1.48),P(x,y-.1,1.79),.158,8)
  rod(g,'umber',P(x,y-.1,1.72),P(x,y-.1,1.82),.175,8)
  for q in [-1,1]:
   rod(g,'trim',P(x+.1*q,y,.95),P(x+.12*q,y+q*.16,.58),.12)
   rod(g,m,P(x+.12*q,y+q*.16,.58),P(x+.2*q,y+q*.34,.02),.085)
   rod(g,'skin',P(x+.22*q,y,1.39),P(x+.36*q,y-.23*q,.97),.079)
pickle.dump((pack(C),spots,patio,parking,pt(6.9,.36,10.22)),open('data/details.bin','wb'),protocol=4)
