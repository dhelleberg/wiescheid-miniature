import numpy as np, cv2 as cv
from pathlib import Path
p=Path(__file__).parent
def calc(start,regs):
 x=np.load(p/f'tests{start}.npy',mmap_mode='r')
 y=[(np.minimum(a[:,:,1].astype('f'),1)**.45*255).astype('uint8') for a in x]
 for name,(u,v,w,h),sg,lum in regs:
  # Select isolated lights in the middle frame. Follow image motion using a neighbourhood of each.
  crop=x[7,v:v+h,u:u+w,2].astype('f')
  if lum>0:
   a=cv.GaussianBlur(crop,(0,0),.7)
   yy,xx=np.where((a>=cv.dilate(a,np.ones((7,7),np.uint8)))&(a>lum))
   pts=(np.array([xx,yy]).T+[u,v]).astype('f')
  else:
   pts=np.array([(u+i,v+j) for i in range(0,w,10) for j in range(0,h,10)],'f')
  locs={7:pts}
  ok=np.ones(len(pts),bool)
  for step in (1,-1):
   for j in range(7+step,15 if step>0 else -1,step):
    track,good,err=cv.calcOpticalFlowPyrLK(y[j-step],y[j],locs[j-step],None,winSize=(41,41),maxLevel=3)
    ok &= good[:,0].astype(bool) & (err[:,0]<24)
    locs[j]=track
  L=np.stack([locs[i] for i in range(15)])[:,ok,:]
  if not L.size:continue
  q=[]
  for j,pt in enumerate(L):
   r=x[j].astype('f')
   q.append(cv.remap(cv.GaussianBlur(r,(0,0),sg),pt[:,None,:],None,cv.INTER_LINEAR)[:,0,:])
  q=np.stack(q)
  if lum>0:
   ok2=q[:,:,2].min(axis=0)>.5*q[:,:,2].mean(axis=0)
   q=q[:,ok2];L=L[:,ok2]
  print(name,len(q[0]),flush=True)
  if not q.shape[1]:continue
  # relative variation from interpolation of neighbours
  rel=(q[1:-1]-(q[2:]+q[:-2])*.5)/(q.mean(axis=0)+1e-6)
  print('rms percentiles raw / OIDN / emission',np.round(np.percentile(np.mean(rel**2,axis=0)**.5,[25,50,80,95],axis=0)*100,1))
  diff=rel.std(axis=0)
  jj=np.argmin(abs(diff[:,1]-np.percentile(diff[:,1],80)))
  print(L[7,jj],np.round(q[:,jj].T,3))
calc(345,[('roof',(652,305,224,70),1,.4),('white roof',(1150,177,260,95),1,.5),('wall',(570,520,80,35),4,0),('lawn',(375,777,120,40),1,.2)])
calc(695,[('castle wall',(830,778,94,44),3,0),('lights castle',(606,486,225,65),1,.2)])
calc(531,[('town',(450,245,960,550),2,.15)])
