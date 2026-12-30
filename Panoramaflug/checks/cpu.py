from pathlib import Path
import bpy,time,sys
s=bpy.context.scene
dest=Path(__file__).resolve().parent
print('DEVICES',[(d.name,d.use) for d in bpy.context.preferences.addons['cycles'].preferences.get_devices_for_type('METAL')],flush=True)
args=sys.argv[sys.argv.index('--')+1:]
if not args:
    s.cycles.device='CPU';s.render.resolution_percentage=20;s.cycles.samples=4;s.cycles.adaptive_min_samples=3
    args=['169','701','1511','2081']
for a in args:
    f=int(a)
    s.frame_set(f)
    s.render.filepath=str(dest/f'proof-{s.render.resolution_percentage}-{a}.png')
    t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    print('Saved',f,'seconds',round(time.monotonic()-t,1),flush=True)
