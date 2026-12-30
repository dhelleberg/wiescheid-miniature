exec(open('prepare.py').read().split('# Ground albedo')[0])
_,D,trees,lamps,parked,original=pickle.load(open('data/model.bin','rb'));del _
run=open('traffic.py').read().split('  ar=np.array')[0]
run=run.replace(' for coords in [XY,XY[::-1]]:', ''' while len(set(XY))<len(XY):
  for i,node in enumerate(XY):
   if node in XY[:i]:
    cut=XY.index(node)
    if i-cut<len(XY)/2:XY=XY[:cut]+XY[i:]
    else:XY=XY[cut:i]
    break
 for coords in [XY,XY[::-1]]:''')
exec(run+'''
  l=LineString(coords+[coords[0]])
  ar=np.array([l.interpolate(d).coords[0] for d in np.arange(0,l.length,.5)])
  delta=np.roll(ar,-3,0)-np.roll(ar,3,0)
  norm=delta/np.maximum(np.linalg.norm(delta,axis=1)[:,None],1e-5)
  ar+=1.36*np.stack([norm[:,1],-norm[:,0]],1)
  ar=ndi.gaussian_filter1d(ar,8.35,axis=0,mode='wrap')
  lane=LineString(np.vstack([ar,ar[:1]]))
  ar=np.array([lane.interpolate(d,normalized=True).coords[0] for d in np.arange(len(original[len(paths)]))/len(original[len(paths)])])
  paths.append(np.array([(x,y,z(x,y)+.176) for x,y in ar]))
''')
np.savez('data/lanes.npz',*paths)
