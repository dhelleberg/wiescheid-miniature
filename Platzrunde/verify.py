import bpy, numpy as np
s=bpy.context.scene
o=s.objects['D-7158 • Platzrunde']
other=s.objects['D-4481 • Thermik']
cam=s.objects['07  •  Platzrunde']
ctrl=s.objects['00  |  WIESCHEID  •  Control']
assert len(bpy.data.scenes)==1 and len([m for m in s.objects if m.type=='CAMERA'])==20
assert all(s.objects[n].visible_get() for n in ('Burg • Bruchstein','Advent • Adventshof'))
assert all(m.packed_file for m in bpy.data.images if m.source=='FILE')
# Upper envelope of the terrain, static mesh vertices and scaled tree instances, 10m cells.
heights=np.full((220,230),-200.,dtype='f')
for item in s.objects:
 if item.type!='MESH' or item.hide_render or item in (o,other) or not item.visible_get():continue
 me=item.data
 pts=np.empty((len(me.vertices),3),'f')
 me.vertices.foreach_get('co',pts.ravel())
 mat=np.array(item.matrix_world,dtype='f')
 if not np.allclose(mat,np.eye(4)):pts=pts@mat[:3,:3].T+mat[:3,3]
 if me.attributes.get('Dimensions'):
  dims=np.empty_like(pts)
  me.attributes['Dimensions'].data.foreach_get('vector',dims.ravel())
  pts[:,2]+=dims[:,2]*1.3
 ix=np.floor((pts[:,0]+1200)/10).astype(int).clip(0,219)
 iy=np.floor((pts[:,1]+600)/10).astype(int).clip(0,229)
 np.maximum.at(heights,(ix,iy),pts[:,2])
def margin(p):
 x,y,z=p
 i,j=int((x+1200)/10),int((y+600)/10)
 return z-heights[i-3:i+4,j-3:j+4].max()
def speed(n):
 ctrl['Gliders']=float(n);ctrl.update_tag()
speed(1)
pos=[];heads=[];clearance=[];gap=[];off=[]
for f in range(1,1154):
 s.frame_set(f)
 a=o.matrix_world.translation
 pos.append(list(a));heads.append(list(o.matrix_world.to_3x3().col[0].normalized()))
 clearance.append(margin(a)-6)
 gap.append((other.matrix_world.translation-a).length)
 off.append((cam.matrix_world.translation-a-cam.location).length)
p=np.array(pos)
d=np.diff(p,axis=0)
dist=np.linalg.norm(d,axis=1)
assert np.allclose(p[-1],p[0],atol=.0002)
assert np.allclose(heads[-1],heads[0],atol=.0002)
forward=np.sum((d/dist[:,None])*np.array(heads[:-1]),axis=1)
print('Metres per frame',dist.min(),dist.max(),'total',dist.sum(),'minimum alignment',min(forward),flush=True)
print('Static margin',min(clearance),'glider separation',min(gap),'camera offset error',max(off),flush=True)
assert min(clearance)>10 and min(gap)>25 and max(off)<.001 and min(forward)>.999
assert np.linalg.norm(p[76,:2]-[137,9])<5 and np.linalg.norm(p[717,:2]-[-426,1225])<5
assert max(np.linalg.norm(d-np.roll(d,1,axis=0),axis=1))<.2
for multiplier,frame,ref in [(0,743,1),(.5,153,77),(2,615,77)]:
 speed(multiplier);s.frame_set(frame)
 assert np.allclose(o.location,p[ref-1],atol=.0002)
assert all(f.driver.is_valid for f in o.animation_data.drivers)
print('Loop, heading, clearance, crossing, tracking and speed control OK',flush=True)
