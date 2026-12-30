import numpy as np
from scipy.spatial import cKDTree
d=np.load('tests/positions.npz');A=d['state'];cars=A[:,:54];p=d['park']
print('ranges',np.ptp(A,axis=0).min(axis=0),np.ptp(A,axis=0)[-3:])
speed=np.linalg.norm(np.diff(cars[:,:,:3],axis=0),axis=-1)*24
print('speed mps',np.percentile(speed,[0,1,50,99,100]),np.argwhere(speed>15)[:20])
def collision(a,b):
 d=b[:2]-a[:2]
 for q in (a,b):
  v=q[3:5];u=np.array([-v[1],v[0]])
  w=b[3:5] if q is a else a[3:5]
  if abs(v@d)>2.24*(1+abs(w@v))+abs(w@u) or abs(u@d)>.97*(1+abs(w@v))+2.24*abs(w@u):return False
 return True
def report(cars):
 conflicts={};mins={}
 for frame,C in enumerate(cars):
  all=np.vstack([C,p]);tree=cKDTree(all[:,:2])
  for i,j in tree.query_pairs(5.1):
   if i>=54:continue
   if collision(all[i],all[j]):
    conflicts.setdefault((i,j),[]).append(frame+1)
 for key,v in conflicts.items():print(key,min(v),max(v),np.round(cars[min(v)-1,key[0],:2],1))
 return conflicts
if __name__=='__main__':report(cars)
