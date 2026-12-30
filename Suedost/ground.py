from terrain import *
Image.MAX_IMAGE_PIXELS=150000000
im=np.vstack([np.hstack([np.asarray(Image.open('../Nord/data/DOP.jpg')),np.asarray(Image.open('data/east.jpg'))]),np.asarray(Image.open('data/south.jpg'))])
exec(src[src.index('gray=cv2'):src.index('Image.fromarray(albedo)')])
for e in osm:
 if e['id']==161423217:
  cv2.fillPoly(fieldmask,[px([tr(p) for p in e['geometry']],2.5)],1)
  paint(fieldmask>0,[156,165,84],.83,.07)
  fieldmask[:]=0
tiled=cv2.resize(albedo,(9000,12100),interpolation=cv2.INTER_CUBIC)
tiled[:9800,:7850]=np.asarray(Image.open('../Nord/data/pasture.jpg'))
Image.fromarray(tiled).save('data/pasture.jpg',quality=94)
np.save('data/green.npy',cv2.resize(turf.astype('float32'),(3600,4840),interpolation=cv2.INTER_AREA))
