# Shorelines, grass strip and airport furniture
for e in osm:
 if e['id'] not in (161305598,161305599,100657072):continue
 P=[tr(p) for p in e['geometry']]
 if e['id']==100657072:
  runway=LineString(P)
  if runway.coords[0][0]>runway.coords[-1][0]:runway=runway.reverse()
  for q in np.arange(15):
   strip('Flugplatz / Graspiste','lawn'+str(int(q)%2),runway,-14+q*2,2,.085,z,2)
  for d in [3,runway.length-3]:
   for i in [-12,-8,-4,4,8,12]:
    x,y,a=at(runway,d,i);block('Flugplatz / Schwelle','paint',x,y,z(x,y)+.155,3.8,1.35,.055,a)
  for d in np.arange(14,runway.length-6,43):
   for j in [-15,15]:
    x,y,a=at(runway,d,j);block('Flugplatz / Schwelle','paint',x,y,z(x,y)+.13,1.8,.85,.1,a)
  continue
 h=-3.72 if e['id']==161305599 else -2.37
 pond=Polygon(P).buffer(1.15)
 for tris in sh.get_parts(sh.constrained_delaunay_triangles(pond)):
  face('Haus Graven / Wasser','moat',[(x,y,h) for x,y in list(tris.exterior.coords)[:-1]])
 for x,y in pond.exterior.coords:
  for i in range(10):
   u=x+R(-1,1);v=y+R(-1,1)
   if abs(z(u,v)-h)<.61:rod('Haus Graven / Schilf','reed',(u,v,h-.55),(u+R(-.2,.2),v+R(-.15,.15),h+R(.25,.91)),.08,4,.013)
# Castle courtyard, balustrade and parasols
g='Haus Graven / Innenhof'
for x,y in [(-402,793),(-399,798),(-396,802),(-374,784)]:
 H=z(x,y)
 rod(g,'wood',(x,y,H),(x,y,H+2.9),.055,8)
 rod(g,'cream',(x,y,H+2.3),(x,y,H+2.96),1.88,10,.13)
 rod(g,'wood',(x,y,H+.67),(x,y,H+.78),.72,10)
 for i in range(4):
  a=i*pi/2;block(g,'walnut',x+cos(a),y+sin(a),H+.42,.56,.52,.33,a)
for X,Y in [(-393,773),(-398,775.8),(-387,769)]:
 rod(g,'stone',(X,Y,z(X,Y)),(X,Y,z(X,Y)+.6),.75,9)
 trees.append((37,X,Y,z(X,Y)+.34,.88,1.6,.1))
# Wind sock
g='Flugplatz / Windsack';x,y=-302,1133;h=z(x,y)
rod(g,'trim',(x,y,h),(x,y,h+8.5),.091,9,.058)
for i in range(6):
 def sock(j):return (x+.63*j,y+.17*j,h+8.1-.06*j**1.65)
 rod(g,'signal' if i%2==0 else 'trim',sock(i),sock(i+1),.59-.061*i,14,.529-.061*i)
exec(open('traffic.py').read())
