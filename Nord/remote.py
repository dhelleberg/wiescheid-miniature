"""Wiescheid | optional Blender sidebar, session only. Run in the Text Editor."""
import bpy
from bpy.props import StringProperty
def desk(scene):
 return scene.objects.get('00  |  WIESCHEID  •  Control')
class WIESCHEID_OT_stage(bpy.types.Operator):
 bl_idname="wiescheid.stage"
 bl_label="Wiescheid"
 bl_options={'REGISTER'}
 command:StringProperty()
 def execute(self,context):
  sc=context.scene;o=desk(sc);cmd=self.command
  if not o:return {'CANCELLED'}
  if cmd in ('Day','Dusk','Night','Auto'):
   o['Auto cycle']=cmd=='Auto'
   if cmd!='Auto':o['Night']={'Day':0.,'Dusk':.68,'Night':1.}[cmd]
   o.update_tag()
   sc.frame_set(sc.frame_current)
  elif cmd=='Play':
   bpy.ops.screen.animation_play()
  elif cmd=='Reset':
   if context.screen.is_animation_playing:bpy.ops.screen.animation_cancel(restore_frame=False)
   for key in ['Windows','Streets','Vehicles','Landmarks','Cars','Gliders','Train']:o[key]=1.
   o['Auto cycle']=True;o['Night']=0.
   o.update_tag();sc.frame_set(1)
  elif cmd in ('Solid','Rendered'):
   if cmd=='Rendered' and context.screen.is_animation_playing:bpy.ops.screen.animation_cancel(restore_frame=False)
   for area in context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.shading.type='RENDERED' if cmd=='Rendered' else 'SOLID'
  else:
   camera=sc.objects.get(cmd)
   if not camera:return {'CANCELLED'}
   sc.camera=camera
   for area in context.screen.areas:
    if area.type=='VIEW_3D':
     space=area.spaces.active;space.camera=camera
     space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=11;space.region_3d.view_camera_offset=(.08,0)
  for area in context.screen.areas:area.tag_redraw()
  return {'FINISHED'}
class WIESCHEID_PT_console(bpy.types.Panel):
 bl_idname='WIESCHEID_PT_console'
 bl_space_type='VIEW_3D'
 bl_region_type='UI'
 bl_category='Wiescheid'
 bl_label='Wiescheid  /  Regie'
 @classmethod
 def poll(cls,context):return desk(context.scene) is not None
 def draw(self,context):
  sc=context.scene;o=desk(sc);ui=self.layout
  def button(row,text,cmd,active=False):
   b=row.operator('wiescheid.stage',text=text,depress=active);b.command=cmd
  def slider(row,key):row.prop(o,'["'+key+'"]',text=key,slider=True)
  running=context.screen.is_animation_playing
  row=ui.row(align=True);row.scale_y=1.28
  button(row,'Pause' if running else 'Play','Play',running);button(row,'Reset','Reset')
  ui.prop(sc,'frame_current',text='Frame')
  box=ui.box();box.label(text='Preview',icon='SHADING_RENDERED')
  row=box.row(align=True)
  for key in ['Solid','Rendered']:button(row,key,key,context.space_data.shading.type==key.upper())
  box.label(text='Solid for motion • Rendered for light')
  box=ui.box();box.label(text='Time of day',icon='LIGHT_SUN')
  row=box.row(align=True)
  for key in ['Day','Dusk','Night','Auto']:button(row,key,key,key=='Auto' and o['Auto cycle'])
  row=box.row();row.enabled=not o['Auto cycle'];slider(row,'Dusk' if o['Auto cycle'] else 'Night')
  box=ui.box();box.label(text='Light levels',icon='LIGHT')
  for key in ['Windows','Streets','Vehicles','Landmarks']:slider(box,key)
  box=ui.box();box.label(text='Motion ×',icon='TIME')
  for key in ['Cars','Train','Gliders']:slider(box,key)
  box=ui.box();box.label(text='Cameras',icon='CAMERA_DATA')
  grid=box.grid_flow(columns=2,even_columns=True,align=True)
  for cam in sorted((cam for cam in sc.objects if cam.type=='CAMERA'),key=lambda a:a.name):
   name=cam.name.split('•')[-1].strip()
   button(grid,name,cam.name,sc.camera==cam)
for c in [WIESCHEID_OT_stage,WIESCHEID_PT_console]:
 old=getattr(bpy.types,c.__name__,None)
 if old:bpy.utils.unregister_class(old)
 bpy.utils.register_class(c)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.show_region_ui=True
def show_desk():
 import bpy
 for a in bpy.context.screen.areas:
  if a.type=='VIEW_3D':
   for region in a.regions:
    if region.type=='UI':
     try:region.active_panel_category='Wiescheid'
     except (RuntimeError,TypeError):pass
   a.tag_redraw()
 return None
bpy.app.timers.register(show_desk,first_interval=.6)
