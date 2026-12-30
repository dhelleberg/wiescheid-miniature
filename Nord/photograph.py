import bpy,sys,os
s=bpy.context.scene
shot,filename,width,height,samples,frame=sys.argv[sys.argv.index('--')+1:]
s.frame_set(int(frame))
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(shot))
s.render.resolution_x=int(width);s.render.resolution_y=int(height);s.cycles.samples=int(samples)
s.render.filepath=os.path.abspath(filename+'.png')
c=next(o for o in s.objects if o.name.startswith('00  |'))
print('FRAME',frame,'DUSK',c['Dusk'],s.world.node_tree.nodes.get('Background').inputs[1].default_value,flush=True)
bpy.ops.render.render(write_still=True)
