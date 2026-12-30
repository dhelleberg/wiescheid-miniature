import bpy
s=bpy.context.scene
print('window',bpy.context.window.workspace.name,bpy.context.window.screen.name,'s',s.name)
print([(a.type,a.width,a.height) for a in bpy.context.window.screen.areas])
t=s.copy()
print('copy',s.camera==t.camera,s.world==t.world,s.collection==t.collection,s.collection.children[0]==t.collection.children[0],len(t.objects))
for a in bpy.context.window.screen.areas:
 if a.type=='VIEW_3D':
    a.type='SEQUENCE_EDITOR'
    x=a.spaces.active
    print('EDITOR',x,[k for k in dir(x) if k.startswith(('show','view','display'))])
    x.view_type='SEQUENCER_PREVIEW'
    print(x.view_type,[(r.type,r.height) for r in a.regions])
print('all screens',[(a.name,[b.type for b in a.areas if b.type in ('VIEW_3D','NODE_EDITOR','TEXT_EDITOR')]) for a in bpy.data.screens])
