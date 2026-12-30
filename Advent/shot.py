import bpy
sc=bpy.context.scene
print([i for i in dir(sc.render) if 'composit' in i],flush=True)
sc.render.compositor_device='CPU'
exec(open('../Nord/photograph.py').read())
