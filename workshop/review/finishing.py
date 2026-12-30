p='detail.py'
s=open(p).read().replace('.082*np.sin(t*3.1)+.056*np.sin(t*.52)+.034*np.sin(t*.16)', '.041*np.sin(t*3.1)+.038*np.sin(t*.52)+.027*np.sin(t*.16)').replace('.04*np.sin(t*.83)', '.023*np.sin(t*.83)')
open(p,'w').write(s)
p='prepare.py'
s=open(p).read().replace('   for floor in range','''   if hero and w>5:
    front=(y1+y2-2*y)*(-1 if y>.148*x-2.4 else 1)>3.8
    if front:door=count//2
    for q in [.018,.982]:
     X=x1+(x2-x1)*q;Y=y1+(y2-y1)*q
     hh=min(hi,ar[:,2].min())
     if hh>bot+2:rod(g,'gutter',(X,Y,bot),(X,Y,hh),.092,7)
   for floor in range''').replace("      block(g,'glass',xx,yy,zz+.05,.65,.24,.63,ang);continue","""      block(g,'glass',xx,yy,zz+.05,.65,.24,.63,ang)
      if hero:
       block(g,'gutter',xx,yy,zz+.86,1.97,1.66,.14,ang)
       block(g,'stone',xx,yy,bot+.08,1.88,2.1,.18,ang)
       block(g,'brass',xx+.33*c,yy+.33*s,zz-.54,.14,.29,.08,ang)
       block(g,'trim',xx+.97*c,yy+.97*s,zz+.14,.3,.28,.42,ang)
      continue""")
s=s.replace("   if not home or len(v)<3:continue","""   if hero and not flat:
    for ht in np.arange(v[:,2].min()+.17,v[:,2].max(),.179):
     hits=[]
     for P,Q in zip(v,np.roll(v,-1,axis=0)):
      if (P[2]<ht)!=(Q[2]<ht):hits.append(P+(Q-P)*((ht-P[2])/(Q[2]-P[2])))
     if len(hits)==2:rod(g,m,hits[0],hits[1],.031,5)
   if not home or len(v)<3:continue""")
# preserve random palette at other buildings by not altering the random stream for the new doors
open(p,'w').write(s)
p='atelier.py'
s=open(p).read().replace("chaff='cd994b',stubble='996333'","chaff='c49251',stubble='aa783f'").replace("(405,49,16),57,25,412,160,.022","(401,39,16),57,25,412,145,.019").replace("(70,7,5),-18,33,332,135,.016","(50,5,6),-23,30,296,106,.017").replace("(0,0,-62),25,39","(0,0,-78),25,39")
s=s.replace("sc.camera=wide","""sc.camera=wide
corner=cam('04  •  Gartentor',(45.5,13,5.1),-13,19,122,54,.034)""")
s=s.replace("sc['Sources']=",'''# Street blade on a post next to the junction
def sign(x,y,z,angle):
 for name,mat,w,d,h,H in [('Pfosten','zinc',.085,.085,3.54,z+1.77),('Rahmen','trim',2.45,.11,.52,z+3.18),('Emaille','navy',2.38,.13,.45,z+3.18)]:
  o=block(name,mat,x,y,H,w,d,h,.025);o.rotation_euler.z=angle
 cu=bpy.data.curves.new('Turmstraße','FONT');cu.body='Turmstraße';cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.405;cu.extrude=.004;cu.resolution_u=6
 cu.materials.append(M['trim']);o=obj('Turmstraße • Straßenschild',cu,'Turmstraße');o.location=(x+sin(angle)*.072,y-cos(angle)*.072,z+3.18);o.rotation_euler=(pi/2,0,angle)
sign(41.8,.18,float(D[360,532]),.146)
sign(-83.6,-11.3,float(D[371,406]),.146)
sc['Sources']=''')
s=s.replace("Geobasis NRW • LoD2, DGM1, nDOM50, DOP |", "Geobasis NRW • LoD2, DGM1, nDOM50, DOP | Contains modified Copernicus Sentinel data 2025 |")
open(p,'w').write(s)
