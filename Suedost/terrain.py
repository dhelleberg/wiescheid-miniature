from pathlib import Path
src=Path('../Nord/prepare.py').read_text()
exec(src[:src.index('def ras')])
def raster(pat,x,y):
 f=next(p for base in [Path('data'),Path('../Nord/data'),Path('../workshop/data')] for p in base.glob(pat+'*%d_%d_*.tif'%(x,y)))
 with rasterio.open(f) as ds:return ds.read(1)
def ras(pat,s):
 a=np.block([[raster(pat,x,y) for x in (358,359,360)] for y in (5667,5666,5665)])
 return a[200*s:2620*s,420*s:2220*s].copy()
exec(src[src.index('D=ndi'):src.index('# Ground albedo')].replace('1569.999','1799.999').replace('1959.999','2419.999').replace('490-gap','720-gap').replace('-360+gap','-820+gap').replace('-360,490','-820,720'))
old=pickle.load(open('../Nord/data/model.bin','rb'))[1]
D[:1961,:1571]=old
exec(src[src.index('rails=sh.'):src.index('def railz')])
lines=sorted(sh.get_parts(rails),key=lambda l:l.centroid.x)
lines=[l if l.coords[0][1]<0 else l.reverse() for l in lines]
if __name__=='__main__':
 for y in range(-820,1601,60):
  x=np.interp(y,*np.array(lines[1].coords).T[::-1])
  print(y,round(x,1),round(z(x,y),2),round(14.77+.00694*y,2),round(z(x-3,y),2))
 print('pitch',[[round(z(x,y),2) for x in (200,235,272)] for y in [-701,-647,-593]])
 for b in ET.parse('../workshop/data/359_5665.gml').iter('{*}Building'):
  pts=b.findall('.//{*}RoofSurface//{*}exterior//{*}posList')
  if not pts:continue
  ar=np.vstack([np.fromstring(p.text,sep=' ').reshape(-1,3) for p in pts])-[359500,5666200,80]
  x,y,h=ar.mean(0)
  if (75<x<180 and -566<y<-466) or (175<x<200 and -711<y<-565):
   print(b.findtext('.//{*}ThoroughfareNumber',''),ar.min(0).round(1),ar.max(0).round(1),round(z(x,y),1),len(pts))
