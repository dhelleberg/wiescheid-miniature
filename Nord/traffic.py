import heapq
adj=collections.defaultdict(dict)
for l,a in roads:
 if a['highway'] not in ['primary','secondary','tertiary','residential','living_street','unclassified','primary_link']:continue
 for A,B in zip(l.coords,list(l.coords)[1:]):
  if a.get('oneway')!='-1':adj[A][B]=dist(A,B)
  if a.get('oneway')!='yes':adj[B][A]=dist(A,B)
def path(A,B):
 Q=[(0,A,[])];seen=set()
 while Q:
  cost,P,prior=heapq.heappop(Q)
  if P==B:return prior
  if P in seen:continue
  seen.add(P)
  for S,delta in adj[P].items():
   if S not in seen:heapq.heappush(Q,(cost+delta,S,prior+[P]))
 raise ValueError([A,B])
paths=[]
for route in [[(-89,-16),(45,4),(221,33),(102,240),(-40,341),(-89,-16)],[(-272,553),(-118,343),(-209,343),(-353,272),(-698,98),(-789,133),(-272,553)],[(454,401),(354,449),(205,680),(152,805),(381,871),(454,401)],[(253,22),(406,215),(366,164),(76,465),(-40,341),(-72,272),(-89,-16),(137,-281),(253,22)]]:
 anchors=[min(adj,key=lambda v:dist(p,v)) for p in route]
 try:XY=sum([path(a,b) for a,b in zip(anchors,anchors[1:])],[])
 except ValueError as ex:print('skipped',ex);continue
 print('Circuit',round(LineString(XY).length),len(XY)-len(set(XY)),np.round(LineString(XY).simplify(7).coords).astype(int).tolist()[:18])
 for coords in [XY,XY[::-1]]:
  ar=np.array(LineString(coords+[coords[0]]).segmentize(1.1).coords[:-1])
  ar=ndi.gaussian_filter1d(ar,2.3,axis=0,mode='wrap')
  delta=np.roll(ar,-1,0)-np.roll(ar,1,0)
  norm=delta/np.maximum(np.linalg.norm(delta,axis=1)[:,None],1e-5)
  ar+=1.35*np.stack([norm[:,1],-norm[:,0]],1)
  paths.append(np.array([(x,y,z(x,y)+.174) for x,y in ar]))
print('Traffic',len(paths),len(parked),len(lamps))
