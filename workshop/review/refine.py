p='prepare.py'
s=open(p).read().replace("occ=np.zeros(N.shape", "exec(open('detail.py').read())\nocc=np.zeros(N.shape")
s=s.replace('num=0;named=0','num=0;named=0;plots={-1:[],1:[]}').replace("  num+=1;named+=hero","""  if hero:
   lane=next(l for l,a in roads if a.get('name')=='Turmstraße')
   plots[1 if y>.148*x-2.4 else -1].append((lane.project(Point(x,y)),x,y))
  num+=1;named+=hero""")
s=s.replace("  strip(g,'paving',l,0,w+2.78,.075)","""  if a.get('sidewalk')!='no':
   for q in (-1,1):strip(g,'paving',l,q*(w*.5+.76),1.52,.109)""")
s=s.replace(" if not path:\n  for d"," if not path and a.get('name')!='Turmstraße':\n  for d")
s=s.replace('240+idx*24.32','369+idx*24.32').replace("train('silver',0,0,3.79,23.84,2.86,.28)","train('signal',0,0,3.79,23.84,2.92,.28)")
s=s.replace("  if h<4.5:kind", """  rx=x-(393+.192*y)
  if -30<y<128 and abs(rx)<23 and h>4.5:
   h=min(h,3.1+abs(rx)*.29+R(-1,1));r=min(r,h*.43)
  if h<4.5:kind""")
s=s.replace("print('Trees',", "exec(open('gardens.py').read())\nprint('Trees',")
open(p,'w').write(s)
p='atelier.py'
s=open(p).read().replace("pal=dict(zinc","pal=dict(hedge='475c28',chaff='cd994b',stubble='996333',lavender='935db1',skin='db9b74',zinc")
s=s.replace("table='555a59'","table='303939'").replace("(.017,.018,.65)","(.022,.019,.48)").replace("(-800,-360,545),5.0","(-900,-460,495),6.3").replace("4700000","3450000").replace("(.69,.795,1,1)","(.69,.81,1,1)").replace("=(.69,.81,1,1);sky.inputs['Strength'].default_value=.53","=(.69,.81,1,1);sky.inputs['Strength'].default_value=.50")
s=s.replace("(0,0,-6),26,38,3550,1410,.0078","(0,0,-62),25,39,3690,1390,.009").replace("(365,-82,15),49,24,441,191,.019","(405,49,16),57,25,412,160,.022")
s=s.replace("w*.175,w*.17,h*.21","w*.114,w*.121,h*.14").replace("rng.uniform(.72,1.25","rng.uniform(.78,1.19")
s=s.replace("'WIESCHEID',182,-29.3","'WIESCHEID',166,-28.3").replace('167,-43.1','156,-43.25')
open(p,'w').write(s)
