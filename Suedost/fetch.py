from pathlib import Path
import requests,concurrent.futures as cf
base='https://www.opengeodata.nrw.de/produkte/geobasis/'
jobs=[]
for y in [5665,5666,5667]:
 for ds,name in [('hm/dgm1_tiff',f'dgm1_32_360_{y}_1_nw_2020.tif'),('hm/ndom50_tiff',f'ndom50_32360_{y}_1_nw_2025.tif'),('3dg/lod2_gml',f'LoD2_32_360_{y}_1_NW.gml')]:
  jobs.append((name,base+ds+'/'+ds.split('/')[1]+'/'+name))
for k,bbox,w,h in [('east','359990,5665840,360220,5667800',575,4900),('south','358420,5665380,360220,5665840',4500,1150),('landmarks','359500,5665440,359860,5665790',3600,3500)]:
 jobs.append((k+'.jpg',f'https://www.wms.nrw.de/geobasis/wms_nw_dop?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=nw_dop_rgb&STYLES=&CRS=EPSG:25832&BBOX={bbox}&WIDTH={w}&HEIGHT={h}&FORMAT=image/jpeg'))
for k,bbox in [('south','6.976,51.122,7.0033,51.1276'),('east','6.998,51.1274,7.0033,51.1451')]:
 jobs.append((k+'.json','https://api.openstreetmap.org/api/0.6/map.json?bbox='+bbox))
def get(job):
 name,url=job
 file=Path('data')/name
 if file.exists():return
 try:
  r=requests.get(url,timeout=70,headers={'User-Agent':'WiescheidMiniature/1.0 (Blender local landscape project)'})
  r.raise_for_status()
  if len(r.content)<30000:print(name,r.text[:400]);return
  file.write_bytes(r.content)
  print(name,len(r.content),flush=True)
 except Exception as e: print(name,str(e)[:320])
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(get,jobs))
