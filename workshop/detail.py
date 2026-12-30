# The ground material also carries broad seasonal tones and furrows
sat=cv2.resize(np.asarray(Image.open('data/S2.png')),(4900,3600),interpolation=cv2.INTER_CUBIC)
for n,(p,k) in enumerate(fields):
 cv2.fillPoly(fieldmask,[px(p.exterior.coords,5)],1)
 J,I=np.nonzero(fieldmask)
 fieldmask[:]=0
 if len(J)<10:continue
 crop=k=='farmland'
 sample=sat[J,I].astype('float32')
 col=sample.mean(0)
 shades=np.clip((sample.mean(1)-col.mean())/320,-.14,.12)
 a={0:-.66,2:2.021,4:-.93,12:.43}.get(n,.41 if n!=1 else .94)
 t=(-I*sin(a)-J*cos(a))*.2
 if crop:
  # combine the 10 m colour signal with 20 cm local detail
  shades+=.041*np.sin(t*3.1)+.038*np.sin(t*.52)+.027*np.sin(t*.16)
  shades-=.18*(abs(abs((t+12)%24-12)-1.12)<.31)
  factor=np.array([.78,.76,.65])
 else:
  shades+=.023*np.sin(t*.83)+.025*np.sin(t*.19)
  factor=np.array([.71,.83,.66])
 A=albedo[J,I]*factor+.31*sample
 albedo[J,I]=np.clip(A*(1+shades[:,None]),0,255)
Image.fromarray(albedo).save('data/pasture.jpg',quality=96)
