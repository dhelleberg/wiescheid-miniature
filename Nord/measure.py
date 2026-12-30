import bpy,sys,numpy as np
s=bpy.context.scene
cars=sorted([o for o in s.objects if o.name.startswith('Fahrt ')],key=lambda o:o.name)
air=sorted([o for o in s.objects if o.name.startswith('D-')],key=lambda o:o.name)
park=sorted([o for o in s.objects if o.name.startswith('Parken ')],key=lambda o:o.name)
train=s.objects['Bahn / Roter Regionalzug']
def pos(o):return list(o.matrix_world.translation)+list(o.matrix_world.col[0][:3])
state=[]
for f in range(1,1153,1):
 s.frame_set(f)
 state.append([pos(o) for o in cars+[train]+air])
 if f%75==1:print(f,flush=True)
np.savez('tests/positions.npz',state=state,park=[pos(o) for o in park])
print('errors',[o.name for o in s.objects if o.animation_data and any(not fc.driver.is_valid for fc in o.animation_data.drivers)])
