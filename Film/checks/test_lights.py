import bpy,numpy as np
s=bpy.data.scenes['01  Cycles  |  Cinema']
bpy.context.window.scene=s
c=s.cycles
print({p.identifier:getattr(c,p.identifier) for p in c.bl_rna.properties if any(k in p.identifier for k in ['adaptive','clamp','tree','denois','samples','seed','threshold','pixel_filter','filter_width'])})
control=s.objects['00  |  WIESCHEID  •  Control']
for a in [345,531,695]:
 out=[]
 for frame in range(a,a+15):
  s.frame_set(frame)
  out.append([control['Dusk'], control['Festive level']]+[l.energy for l in bpy.data.lights])
 print('start',a,'levels',out[0][:2], 'changed',np.count_nonzero(np.ptp(out,axis=0)), 'diff',np.max(np.ptp(out,axis=0)))
