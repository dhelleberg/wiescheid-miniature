# Front gardens in the Turmstraße inset
l=next(l for l,a in roads if a.get('name')=='Turmstraße')
g='Turmstraße / Gärten'
def hedge(line,h):
 for d in np.arange(.3,line.length-.1,.77):
  x,y,a=at(line,d);i,j=px([(x,y)])[0]
  if occupied[j,i]:continue
  block(g,'hedge',x,y,z(x,y)+h*.41,.85,.67,h*.8,a)
  trees.append((random.randrange(32,42),x,y,z(x,y)+h*.37,.55,h*R(.55,.78),R(0,tau)))
for side in [-1,1]:
 homes=sorted(plots[side])
 for i,(dist1,dx,dy) in enumerate(homes):
  if i==0:continue
  d=(homes[i-1][0]+dist1)*.5
  if 129<d<145 and side<0:continue
  x,y,a=at(l,d,side*4.2)
  u,v,_=at(l,d,side*R(23,39))
  hedge(LineString([(x,y),(u,v)]),R(1.05,1.56))
  u,v,_=at(l,d+R(3,6),side*4.2)
  hedge(LineString([(x,y),(u,v)]),R(.68,1.1))
  # small garden gates, posts and letter boxes
  H=z(u,v)
  for off in [0,1.36]:
   block(g,'stone',u+cos(a)*off,v+sin(a)*off,H+.52,.28,.28,1.21,a)
   block(g,'cream',u+cos(a)*off,v+sin(a)*off,H+1.16,.33,.33,.11,a)
  block(g,'forest',u+cos(a)*.67,v+sin(a)*.67,H+.48,1.18,.13,.86,a)
  block(g,pick(['forest','oxblood','slate']),u,v,H+.84,.42,.49,.35,a)
  for k in range(7):
   X=x+R(-1,1);Y=y+side*R(.65,1.55)
   block(g,pick(['blush','poppy','hay','wild','lavender']),X,Y,z(X,Y)+.38,.26,.26,R(.19,.57),a)
for d,off in [(55,2),(118,-2.16),(122,-2.17),(209,2),(256,2)]:
 x,y,a=at(l,d,off);H=z(x,y)+.13
 for q in (-1,1):
  rod(g,'navy',(x+.16*q,y,H),(x+.065*q,y,H+.84),.105,7)
  rod(g,'skin',(x,y+.19*q,H+1.31),(x+.12*q,y+.29*q,H+.81),.082,7)
 rod(g,pick(['blush','ivory','navy','mustard','poppy']),(x,y,H+.79),(x,y,H+1.39),.238,8)
 rod(g,'skin',(x,y,H+1.40),(x,y,H+1.72),.16,9)
 rod(g,'bark',(x,y,H+1.62),(x,y,H+1.78),.18,9,.125)
for x,y,a in [(53,0,.148),(95,11,.148),(-29,-7,.148)]:
 # Keep cars on the carriageway
 d=l.project(Point(x,y));u,v,a=at(l,d,-1.23)
 car(u,v,a)
# turbine-free harvested rows and headlands
for n,(p,k) in enumerate(fields):
 if k!='farmland':continue
 a={0:-.66,2:2.021,4:-.93,12:.43}.get(n,.41)
 P=p.buffer(-2);c,s=cos(a),sin(a);x,y=p.centroid.coords[0]
 for d in np.arange(-175,176,6.6):
  X=x-s*d;Y=y+c*d
  line=P.intersection(LineString([(X-c*250,Y-s*250),(X+c*250,Y+s*250)]))
  for piece in sh.get_parts(line):
   if piece.length<3:continue
   strip('Felder / Schwaden','chaff',piece,0,.88,.17,z,2)
   strip('Felder / Schwaden','stubble',piece,-.62,.39,.09,z,2)
