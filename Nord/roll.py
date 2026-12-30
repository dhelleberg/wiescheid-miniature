# Reuse one mesh for both wheels of each rotating axle.
code=(root/'vehicles.py').read_text()
body=code[code.index('def autoMesh'):code.index('models=[')]
body=body[:body.index('  for i in [-1.394,')] + body[body.index(" k.box('tyre',2.213"):]
exec(body.replace('autoMesh','autoBody'))
ws=code[code.index('  for i in [-1.394,'):code.index(" k.box('tyre',2.213")]
exec('def axle_pair():\n k=Kit()\n for q in (-1,1):\n'+ws.replace('[-1.394,1.399]','[0.]')+" return k.make('Räder • Achse')\n")
axle=axle_pair()
bodies=[autoBody(key,i%3) for i,key in enumerate(['cranberry','lagoon','sapphire','pearl','pine','saffron','metallic','merlot','coal','sport','pearl','metallic','sapphire','coal','pearl'])]
axle.transform(mathutils.Matrix.Translation((0,0,-.346)))
for car in moving:
 j=int(car.name[9:11]);idx=(int(car.name[6:8])*3+j*5+j//3)%15
 car.data=bodies[idx]
 route=int(car.name[6:8])
 coeff=[7.55,7.83,8.52,8.9,10.26,9.91,9.57,9.44][route]/(.35*24*car.scale.z)
 for x in [-1.394,1.399]:
  o=obj('Antrieb '+car.name,axle,'Verkehr / Fahrt');o.parent=car;o.location=(x,0,.346)
  drive(o,'rotation_euler','%.7f*(frame-1)*s'%coeff,[('s','Cars')],1)
print('Rolling axles',len(moving)*2)
