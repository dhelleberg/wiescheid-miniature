# The exported blend is driven entirely by native Blender properties and simple expressions.
ctrl=obj('00  |  WIESCHEID  •  Control',None,'00  |  Regie')
ctrl.empty_display_type='CIRCLE';ctrl.empty_display_size=7;ctrl.location=(0,0,24)
def setting(name,initial,low,high,description):
 ctrl[name]=initial
 if type(initial)!=bool:ctrl.id_properties_ui(name).update(min=low,max=high,soft_min=low,soft_max=high,description=description)
setting('Auto cycle',True,0,1,'Run from afternoon to night and back over 48 seconds')
setting('Night',0.,0.,1.,'Manual darkness with Auto cycle switched off')
for key in ['Windows','Streets','Vehicles','Landmarks']:
 setting(key,1.,0.,2.,'Lamp brightness')
for key in ['Cars','Train','Gliders']:
 setting(key,1.,0.,2.,'Playback multiplier. Zero holds the starting pose.')
setting('Dusk',0.,0.,1.,'Computed darkness')
def drive(id,prop,expr,inputs='',index=-1):
 c=id.driver_add(prop,index);d=c.driver;d.type='SCRIPTED'
 for alias,key in inputs:
  var=d.variables.new();var.name=alias;var.type='SINGLE_PROP';var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]'
 d.expression=expr
 return d
drive(ctrl,'["Dusk"]','min(1,max(0,0.5-1.08*cos((frame-1)*0.005454154))) if a else b',[('a','Auto cycle'),('b','Night')])
def night(id,prop,expr,key=None,i=-1):
 return drive(id,prop,expr,[('d','Dusk')]+([('v',key)] if key else []),i)
sun=sc.objects['Westsonne'].data;fill=sc.objects['Lichtwanne'].data
night(sun,'energy','6.25*(1-d)**3')
night(fill,'energy','10300000*(1-d)**3+180000')
for i,c in enumerate([.69,.81,1.]):
 night(sky.inputs['Color'],'default_value',str(c)+'*(1-d)+'+str([.19,.33,.74][i])+'*d',None,i)
night(sky.inputs['Strength'],'default_value','.49*(1-d)**2+.028')
moon=bpy.data.lights.new('Blaue Stunde','SUN');moon.angle=.16;moon.color=(.28,.45,1)
point(obj('Blaue Stunde',moon,'Atelier'),(670,600,700),(0,0,0));night(moon,'energy','.27*d')
sc.cycles.use_light_tree=True
def lit(name,hexcol,power,channel,formula='d*d*v'):
 m=M[name] if name in M else newmat(name,hexcol,.24,.14)[0]
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=color(hexcol)
 night(bs.inputs['Emission Strength'],'default_value',str(power)+'*'+formula,channel)
 return m
for key,hexcol,power in [('amber','ffb258',3.65),('sheen','ffdb9e',1.8),('hearth','ffbf79',2.45),('tv','9fcee7',.96)]:
 lit(key,hexcol,power,'Windows')
 if key in ['hearth','tv']:
  M[key].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=color('435566')
for key,hexcol,power in [('coach','ffca85',2.5),('locofront','fff1ce',22),('locoback','ff1812',10),('headlamp','fff1d2',12),('taillamp','ff2011',5.5)]:
 lit(key,hexcol,power,'Vehicles','(.018+.982*d*d)*v')
lit('lamp','ffbb6e',26,'Streets')
for k in ['ivory','taupe','cream','chalk','honey','clay','masonry','hangar','stone','trim','castleTile']:
 m=M[k];bs=m.node_tree.nodes.get('Principled BSDF');noise(m,bs,pal[k],1.6 if k in ['masonry','castleTile'] else 3.5,.46 if k in ['masonry','castleTile'] else .145,.052 if k in ['masonry','castleTile'] else .026)
for k in ['lawn0','lawn1','reed']:
 m=M[k];noise(m,m.node_tree.nodes.get('Principled BSDF'),pal[k],.39,.33,.21,(.4,1.5,1))
m=M['moat'];bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.155;bs.inputs['Metallic'].default_value=.26;noise(m,bs,None,1.7,.1,.047,(.58,2,1))
# Assign window colors per box, keeping panes and all of their sides together.
for ob in list(sc.objects):
 if ob.type!='MESH' or not ob.name.startswith(('Wiescheid /','Turmstraße /','Haus Graven /','Flugplatz /')):continue
 me=ob.data
 if not M['glass'].name in me.materials:continue
 mi=np.empty(len(me.polygons),dtype='i');me.polygons.foreach_get('material_index',mi)
 glass=me.materials.find('glass');idx=np.flatnonzero(mi==glass)
 for k in ['hearth','tv']:me.materials.append(M[k])
 choice=rng.choice([glass,len(me.materials)-2,len(me.materials)-1],size=(len(idx)+5)//6,p=[.73,.23,.04])
 mi[idx]=np.repeat(choice,6)[:len(idx)];me.polygons.foreach_set('material_index',mi)
def lampdata(name,kind,hexcol,power,channel,radius=.22,angle=95,formula='d*d*v'):
 l=bpy.data.lights.new(name,kind);l.color=color(hexcol)[:3];l.shadow_soft_size=radius
 if kind=='SPOT':l.spot_size=radians(angle);l.spot_blend=.77
 l.use_custom_distance=True;l.cutoff_distance=48 if power>300 else 25
 night(l,'energy',str(power)+'*'+formula,channel);return l
street=lampdata('Laterne • 2700 K','SPOT','ffc27d',1580,'Streets',.23,126)
for i,p in enumerate(lamps):
 o=obj('Lichtpunkt %03d'%i,street,'Licht / Straßen');o.location=p
uplight=lampdata('Burg • Strahler','SPOT','ffb769',800,'Landmarks',.32,68)
for i,(x,y) in enumerate([(-421,775),(-413,770),(-404,764),(-395,758),(-387,753),(-378,760),(-369,774),(-430,786),(-421,799),(-413,810)]):
 o=obj('Burglicht',uplight,'Licht / Burg');point(o,(x,y,-3.28),(x+(-1 if i in [5,6] else 1)*2.1,y+3.1,3.8))
hangarLight=lampdata('Vorfeld','POINT','ffdb9b',360,'Landmarks',.36)
for X,Y in [(-295,1117),(-267,1126),(-249,1131),(-397,803),(-383,791)]:
 o=obj('Hoflicht',hangarLight,'Licht / Burg');o.location=(X,Y,float(D[1600-Y,1080+X])+4)
print('Mapped light sources',len(lamps),flush=True)
