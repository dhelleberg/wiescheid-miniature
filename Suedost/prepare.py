from terrain import *
def extra(x,y):return x>490 or y< -360
im=np.vstack([np.hstack([np.asarray(Image.open('../Nord/data/DOP.jpg')),np.asarray(Image.open('data/east.jpg'))]),np.asarray(Image.open('data/south.jpg'))])
code=src[src.index('lamps=[]'):src.index(' if not path and kind')]
code=code.replace('glob.glob("data/*.gml")','glob.glob("data/*.gml")+glob.glob("../Nord/data/*.gml")').replace('  st=b.findtext',"""  if all(pt[0]<489.86 and pt[1]>-359.86 for pt in ar):continue
  key=tuple(sorted(set(map(tuple,ar.round(2)))))
  if key in seen:continue
  seen.add(key)
  st=b.findtext""")
seen=set()
code=code.replace("  for v in walls:", """  hotel=78<x<178 and -565<y<-474
  club=179<x<200 and -648<y<-585
  if hotel or club:
   plaster='chalk' if not club else 'cream'
   roofmat='slate' if not club else 'pewter'
   g='Gravenberg / Landhotel' if hotel else 'Sportpark / Vereinsheim'
   home=True
  for v in walls:""").replace('   if w<2.1','   if hotel and nr=="45" and w>6:continue\n   if w<2.1').replace('if (hero or castle)','if (hero or castle or hotel)').replace('if castle or not home','if castle or hotel or club or not home').replace('min(490,','min(720,').replace('max(-360,','max(-820,')
code=code.replace("pick(['glass']*5+['sheen','amber'])","pick(['glass']*4+['sheen','amber','hearth'])")
code=code.replace("   face(g,m,[tuple(p) for p in v])", """   if hotel and flat:m='slate' if nr or v[:,2].max()>12 else 'felt'
   face(g,m,[tuple(p) for p in v])""")
exec(code)
code=src[src.index(" if not path and kind!='service':\n  for d"):src.index('# Rail embankment')]
exec('for l,a in roads:\n'+src[src.index(" kind=a['highway'];main"):src.index(" g='Straßen / '")]+""" g='Südost / Laternen'
"""+code.replace('if inside(x,y,2):','if extra(x,y) and inside(x,y,2) and kind!="bridleway":').replace('    car(x','    if extra(x,y) and (x>360 or y>-450):car(x').replace("   block('Gärten / Zäune'", "   if not extra(x,y) or 195<x<278 and -710<y<-586:continue\n   block('Gärten / Zäune'"))
def railz(x,y):return 14.81+.00643*y+.00000023*min(0,y)**2
# Clear the two tracks through wooded areas. Keep the existing bridge open.
g='Bahn / Oberbau'
for n,l in enumerate(lines):
 cv2.polylines(occ,[px(l.coords)],False,1,23)
 strip(g,'ballast',l,0,4.14,.27,railz)
 for q in (-1,1):
  strip(g,'steel',l,q*.758,.142,.54,railz)
  for a,b in zip(np.arange(.1,l.length-2,2),np.arange(2.1,l.length,2)):
   x,y,t=at(l,a,q*.758)
   block(g,'steel',x+cos(t),y+sin(t),railz(x,y)+.456,2.01,.082,.14,t)
 base=1 if n==0 else -1
 for d in np.arange(.55,l.length-.5,.74):
  x,y,t=at(l,d);h=railz(x,y)
  block(g,'stone',x,y,h+.356,.28,2.61,.175,t)
  if 222<y<284:
   block(g,'concrete',x,y,h-.43,.79,5.1,1.22,t)
   block(g,'steel',x-base*sin(t)*2.46,y+base*cos(t)*2.46,h+.6,.81,.19,1.13,t)
  elif int(d*10)%2==0:
   pass
  # The ballast shoulders taper down to the survey surface.
  if d+.74<l.length:
   for q in [base]:
    pts=[]
    for dd,u,dz in [(d-.37,2.06,.27),(d+.37,2.06,.27),(d+.37,3.05,-.36),(d-.37,3.05,-.36)]:
     X,Y,_=at(l,dd,u*q);pts.append((X,Y,railz(X,Y)+dz))
    face(g,'ballast',pts if q>0 else pts[::-1])
 for d in np.arange(8,l.length,46):
  x,y,a=at(l,d,base*3.18);h=railz(x,y)
  block(g,'gutter',x,y,h+3.46,.28,.32,9.52,a)
  block(g,'steel',x+1.84*base*sin(a),y-1.84*base*cos(a),h+7.13,.14,4.2,.17,a)
 for p,q in zip(l.coords,list(l.coords)[1:]):
  for u in [6.26,7.19]:rod(g,'wire',(*p,railz(*p)+u),(*q,railz(*q)+u),.035,4)
route=np.array([(*pt,railz(*pt)+.54) for pt in l.coords])
np.save('data/route.npy',route)
train=src[src.index(" for idx in range(4):\n  x,y,a=at(l,369"):src.index('# Marker field')]
exec('if True:\n'+train.replace('x,y,a=at(l,369+idx*24.32);c,s=cos(a),sin(a);h=railz(x,y)+.53',"""g2='Regionalbahn / Wagen %d'%(idx+1)
  x=y=a=h=0;c=1;s=0""").replace('h+k+.00694*i','h+k'))
green=np.load('data/green.npy')
occ[:3920,:3140]=1
cv2.fillPoly(occ,[px([(197,-588),(276,-588),(277,-705),(197,-705)])],1)
exec(src[src.index('# Marker field'):src.index("exec(open('gardens")].replace("green=cv2.resize(turf.astype('float32'),(3140,3920),interpolation=cv2.INTER_AREA)",'').replace('int(k),3140','int(k),3600'))
print('Additional trees',len(trees),'lamps',len(lamps),'parking',len(parked))
exec(src[src.index('for j,i in zip(*np.where'):src.index("exec(open('sites")])
def pack(C):
 out={}
 for g,(v,f,m,_) in C.items():
  keys=list(dict.fromkeys(m));lookup={k:i for i,k in enumerate(keys)}
  out[g]=(np.array(v,'f'),np.fromiter((i for p in f for i in p),dtype='i'),np.cumsum([0]+[len(p) for p in f[:-1]],dtype='i'),keys,np.array([lookup[k] for k in m],'i'))
 return out
pickle.dump((pack(C),D,trees,lamps,parked),open('data/delta.bin','wb'),protocol=4)
