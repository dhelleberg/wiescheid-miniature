import cv2,numpy as np
from pathlib import Path
p=Path(__file__).parent
cap=cv2.VideoCapture(str(next((p.parent/'Movies').glob('*Cinema*.mp4'))))
print(cap.get(cv2.CAP_PROP_FPS),cap.get(cv2.CAP_PROP_FRAME_COUNT))
out=[]
frames=[]
for i in range(1,1153):
 ok,im=cap.read()
 if not ok:break
 small=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA)
 y=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
 out.append([i,y.mean(),np.mean(y>150)*100,np.mean(y>210)*100, np.mean(y>235)*100,np.percentile(y,99.8), np.mean(np.abs(y.astype(float)-prev)) if i>1 else 0])
 prev=y
 if i in (100,200,270,300,330,350,380,420,460,510,550,600,650,700,750,800,860,920,970,1080):
  cv2.putText(small,str(i),(10,22),0,.6,(10,230,255),1)
  frames.append(small)
data=np.array(out)
np.savetxt(p/'luma.txt',data,fmt='%.5f')
cv2.imwrite(str(p/'cinema-montage.jpg'),np.vstack([np.hstack(frames[i:i+4]) for i in range(0,len(frames),4)]))
for j in [1,2,3,6]:
 ix=np.argsort(abs(np.diff(data[:,j])))[-12:]
 print(j,[(i+2,round(data[i+1,j]-data[i,j],3)) for i in ix])
