"""One continuous model circuit in the existing 1152-frame village timeline."""
import bpy, math, numpy as np
from mathutils import Vector
from math import sin,cos,pi,radians
s=bpy.context.scene
o=s.objects['D-7158 • Platzrunde']
camera=s.objects['07  •  Platzrunde']
ctrl=s.objects['00  |  WIESCHEID  •  Control']
N=1152
assert s.frame_start==1 and s.frame_end==N
# Local metres. Runway 07, eastern village, Turmstraße, western return past the moat.
knots=np.array([
 (-656,1155,60),(-426,1225,47),(-140,1311,66),(85,1195,90),
 (138,929,102),(58,667,99),(119,426,93),(220,191,85),
 (154,-17,78),(-30,-112,77),(-212,14,86),(-178,249,99),
 (-183,594,102),(-329,910,92),(-589,969,84),(-758,1028,76)
],dtype=float)
# Closed cubic B-spline, retimed by distance, easing into turns.
idx=np.arange(len(knots)*800)/800
i=idx.astype(int);t=(idx-i)[:,None]
a,b,c,d=[knots[(i+k)%len(knots)] for k in (-1,0,1,2)]
P=((1-t)**3*a+(3*t**3-6*t*t+4)*b+(-3*t**3+3*t*t+3*t+1)*c+t**3*d)/6
def deriv(x):return (np.roll(x,-1,axis=0)-np.roll(x,1,axis=0))*.5
def norm(x):return np.linalg.norm(x,axis=1)
def curvature(x):
 v=deriv(x[:,:2]);delta=deriv(v)
 return (v[:,0]*delta[:,1]-v[:,1]*delta[:,0])/norm(v)**3
curve=curvature(P)
period=norm(np.roll(P,-1,axis=0)-P)*(1+(161*curve)**2)**.31
clock=np.r_[0,np.cumsum(period)]
clock*=N/clock[-1]
# Arrange for daylight at the village crossing, without changing the village clock.
crossing=np.argmin(norm(P[:,:2]-[137,9]))
phase=clock[crossing]-76
times=(np.arange(N)+phase)%N
xyz=np.array([np.interp(times,clock,np.r_[axis,axis[0]]) for axis in P.T]).T
v=deriv(xyz)
yaw=np.unwrap(np.arctan2(v[:,1],v[:,0]))
pitch=-np.arctan2(v[:,2],norm(v[:,:2]))
# Local +Y is the port wing. Smooth roll in and out of each bend.
bank=-np.arctan(curvature(xyz)*(norm(v[:,:2])*24/2.26)**2/9.81)
bank=sum(np.roll(bank,k)*w for k,w in zip(range(-18,19),np.hanning(37)))/np.hanning(37).sum()
print('Range',xyz.min(axis=0),xyz.max(axis=0),'bank',np.degrees(bank).min(),np.degrees(bank).max(),flush=True)
for target in [(-426,1225),(137,9),(-395,784),(-130,190)]:
 j=norm(xyz[:,:2]-target).argmin()
 print('near',target,j+1,xyz[j],np.degrees([bank[j],pitch[j],yaw[j]]),flush=True)
# Each native driver maps elapsed frames to a sampled channel, including frame 1153.
# Unwrapped heading avoids spins at +/- pi. A full lap restores the same attitude.
def channel(prop,axis,values):
 f=next(fc for fc in o.animation_data.drivers if fc.data_path==prop and fc.array_index==axis)
 assert f.driver.variables[0].name=='s' and f.driver.variables[0].targets[0].id==ctrl
 f.driver.expression='((frame-1)*s)%1152'
 for mod in list(f.modifiers):f.modifiers.remove(mod)
 f.keyframe_points.clear()
 f.keyframe_points.add(N+1)
 last=values[0]
 if prop=='rotation_euler' and axis==2:last+=round((values[-1]-last)/(2*pi))*2*pi
 f.keyframe_points.foreach_set('co',np.column_stack([np.arange(N+1),np.r_[values,last]]).astype('f').ravel())
 for key in f.keyframe_points:key.interpolation='LINEAR'
 f.update()
for j,values in enumerate(xyz.T):channel('location',j,values)
for j,values in enumerate([bank,pitch,yaw]):channel('rotation_euler',j,values)
o.update_tag()
assert camera.constraints[0].target==o and camera.constraints[0].use_offset
# Horizon-stabilised view from above, with enough depth of field to recognise rooftops.
az,el,D,width=map(float,[radians(157),radians(46),102,44])
offset=Vector((D*sin(az)*cos(el),-D*cos(az)*cos(el),D*sin(el)))
camera.location=offset
camera.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
camera.data.lens=36*D/width
camera.data.dof.focus_distance=D
camera.data.dof.aperture_fstop=.35
s.frame_set(s.frame_current)
bpy.context.view_layer.update()
print('Active location',list(o.location),list(o.rotation_euler),flush=True)
for label,focus in [('Weihnachtshaus',(139,8,11)),('Haus Graven',(-395,784,4)),('Runway',(-426,1225,0))]:
 projected=xyz[:,:2]-(xyz[:,2:]-focus[2])*np.array(offset[:2])/offset.z
 closest=norm(projected-np.array(focus[:2])).argmin()
 print('in camera',label,closest+1,projected[closest],flush=True)
