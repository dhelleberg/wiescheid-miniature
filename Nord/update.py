lanes=np.load(root/'data/lanes.npz')
for i in range(8):
 sp=sc.objects['Fahrweg %02d'%i].data.splines[0]
 P=lanes['arr_'+str(i)]
 sp.points.foreach_set('co',np.asarray(np.column_stack([P,np.ones(len(P))]),'f').ravel())
 sc.objects['Fahrweg %02d'%i].data.update_tag()
sc.frame_set(1)
moving=sorted([o for o in sc.objects if o.name.startswith('Fahrt ')],key=lambda o:o.name)
for i,shift in [(38,.017),(52,-.033),(53,-.043)]:
 dr=moving[i].animation_data.drivers[0].driver
 if '1.0000' not in dr.expression:dr.expression='('+dr.expression+'+'+str(shift)+')%1.0000'
sc.frame_set(1)
standing=sorted((o for o in sc.objects if o.name.startswith('Parken ')),key=lambda o:o.name)
if len(standing)==172:
 for i in [59,60,155,156,157,158,224,225]:
  bpy.data.objects.remove(standing[i-54],do_unlink=True)
