from pathlib import Path
import numpy as np, cv2 as cv, sys
p=Path(__file__).parent
sys.path.insert(0,str(p/'exrmodules'))
import OpenEXR as ex
def get(i):
 im=ex.File(str(p.parent/f'Cinema/EXR/Plate-{i:04d}.exr'))
 def lum(j):
  rgb=next(iter(im.parts[j].channels.values())).pixels[:,:,:3].astype('f')
  return cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
 return np.dstack([lum(4),lum(0),lum(2)])
if __name__=='__main__':
 for start in [345,695,531]:
  imgs=[]
  for i in range(start,start+15):
   x=get(i)
   if i==start+7:
    shot=cv.imread(str(p.parent/f'Cinema/Grade/Shot-{i:04d}.png'))
    cv.imwrite(str(p/f'test{i}.jpg'),cv.resize(shot,(960,540),interpolation=cv.INTER_AREA))
   def describe(a):
    return [round(float(z),5) for z in a]
   print(i,describe(x.mean((0,1),dtype='d')),describe(x.max((0,1))),describe((x[:,:,:2]>1).mean((0,1))),flush=True)
   imgs.append(x)
  np.save(p/f'tests{start}.npy',np.stack(imgs).astype('e'))
