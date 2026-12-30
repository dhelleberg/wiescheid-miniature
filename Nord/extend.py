from pathlib import Path
src=Path('../workshop')
s=(src/'prepare.py').read_text()
s=s[:s.index('def ras')] + '''def ras(pat,s):
 a=np.vstack([np.hstack([rasterio.open(glob.glob('data/'+pat+'*%d_%d_*.tif'%(x,y))[0] if x==358 or y==5667 else glob.glob('../workshop/data/'+pat+'*%d_%d_*.tif'%(x,y))[0]).read(1) for x in [358,359]]) for y in [5667,5666,5665]])
 return a[200*s:2160*s,420*s:1990*s].copy()
''' +s[s.index('D=ndi'):]
s=s.replace('979.999,x+490','1569.999,x+1080').replace('719.999,360-y','1959.999,1600-y').replace('abs(x)<490-gap and abs(y)<360-gap','-1080+gap<x<490-gap and -360+gap<y<1600-gap').replace('box(-490,-360,490,360)','box(-1080,-360,490,1600)').replace('p[0]+490','p[0]+1080').replace('360-p[1]','1600-p[1]').replace("max(-490,x+o","max(-1080,x+o").replace("Y=min(360,max","Y=min(1600,max")
s=s.replace('for file in sorted(glob.glob(\'data/*.gml\')):','for file in sorted(glob.glob("data/*.gml")+glob.glob("../workshop/data/*.gml")):').replace('np.any(abs(ar[:,:2])>[489.9,359.9])','not all(inside(*pt[:2],.14) for pt in ar)').replace('coords,5)','coords,2.5)').replace('px(ar,5)','px(ar,2.5)')
s=s.replace("exec(open('detail.py').read())","""# Preserve the original street's survey detail and summer satellite tint
tiled=cv2.resize(albedo,(7850,9800),interpolation=cv2.INTER_CUBIC)
tiled[-3600:,-4900:]=np.asarray(Image.open('../workshop/data/pasture.jpg'))
Image.fromarray(tiled).save('data/pasture.jpg',quality=93)
del tiled
lamps=[];parked=[]""")
s=s.replace('  for v in walls:',"""  castle=-436<x<-362 and 750<y<820 and h>2.5
  if castle:
   plaster='masonry';roofmat='castleTile';g='Haus Graven / Wasserburg';home=True
  if -330<x<-228 and 1030<y<1160:g='Flugplatz / Hangars';plaster='hangar';roofmat='zinc'
  for v in walls:""").replace('if hero and not flat:', 'if (hero or castle) and not flat:').replace('if not home or len(v)<3:continue','if castle or not home or len(v)<3:continue')
s=s.replace("block(g,'trim',x+.31*sin(an),y-.31*cos(an),H+5.72,.29,.88,.07,an)","""block(g,'lamp',x+.31*sin(an),y-.31*cos(an),H+5.72,.29,.88,.07,an)
    lamps.append((x+.31*sin(an),y-.31*cos(an),H+5.48))""")
s=s[:s.index('def car')] + '''def car(x,y,a):
 if inside(x,y,4) and all(hypot(x-X,y-Y)>6.2 for X,Y,_ in parked):parked.append((x,y,a))
''' + s[s.index('for l,a in roads:'):]
s=s.replace("if not path and a.get('name')!='Turmstraße':","if kind in ('service','living_street') and a.get('access')!='private':").replace('(.31 if main else .44)','(.24 if main else .31)')
s=s.replace("  def train(m,i,j,k,l,w,r):","""  def train(m,i,j,k,l,w,r):
   if m=='glass':m='coach'
   if m=='trim':m='locofront' if q==1 else 'locoback'""")
s=s.replace("  for q in (-1,1):\n   train('rubber'","  for q in (-1,1):\n   train('rubber'")
s=s.replace('1960,1440','3140,3920').replace('divmod(int(k),1960)','divmod(int(k),3140)').replace('i/2-489.75,359.75-j/2','i/2-1079.75,1599.75-j/2').replace('i*.5-490,360-j*.5','i*.5-1080,1600-j*.5')
s=s.replace('  if h<4.5:kind',"""  if hypot(x+395,y-784)<75:
   if hypot(x+395,y-784)<28 or (abs(x+395)<28 and y<767):continue
   if h>8:h*=.66;r*=.79
  if h<4.5:kind""").replace('if fill else 2.45','if fill else 2.57')
s=s.replace("print('meshes'", "exec(open('sites.py').read())\nprint('meshes'")
s=s.replace("pickle.dump((out,D,trees)", """old,_,_=pickle.load(open('../workshop/data/model.bin','rb'))
for key in old:
 if key.startswith('Turmstraße / '):out[key]=old[key]
pickle.dump((out,D,trees,lamps,parked,paths)""")
s=s.replace('D=np.pad(D,1', 'print("heights",D.min(),D.max());D=np.pad(D,1')
s+='\nfrom streets import build as build_streets\nbuild_streets(D)\n'
Path('prepare.py').write_text(s)
