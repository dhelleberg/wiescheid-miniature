"""Read-only background Blender export for Wiescheid. All output goes to a private staging directory."""
import bpy, sys, json, struct, hashlib, math, subprocess
from pathlib import Path
import numpy as np
from mathutils import Quaternion
from collections import defaultdict

out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
ctrl=scene.objects['00  |  WIESCHEID  •  Control']
N=scene.frame_end
assert N==1152 and scene.frame_start==1
assets={}
def data(obj): return json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def write(key,body,ext='bin'):
    digest=hashlib.sha256(body).hexdigest()[:24]+'.'+ext
    (out/digest).write_bytes(body)
    assets[key]=digest
def array(items,prop,n,dtype='f'):
    a=np.empty((len(items),n),dtype)
    items.foreach_get(prop,a.ravel())
    return a
def basis(p): return [p[0],p[2],-p[1]]
def convert(a): return np.ascontiguousarray(a[:,[0,2,1]]*[1,1,-1],dtype='<f')
def quaternion(q):return [q.x,q.z,-q.y,q.w]
def pose(ob):
    p,q,scale=ob.matrix_world.decompose()
    return basis(p)+quaternion(q)
def matcolor(mat):
    if not mat:return [190,190,190,0]
    bs=mat.node_tree.nodes.get('Principled BSDF') if mat.node_tree else None
    color=bs.inputs['Base Color'].default_value[:3] if bs else mat.diffuse_color[:3]
    if bs and bs.inputs['Base Color'].is_linked:
        src=bs.inputs['Base Color'].links[0].from_node
        if src.type=='VALTORGB':color=src.color_ramp.evaluate(.5)[:3]
    # The fourth byte tags the lighting circuit, exported as a custom vertex attribute.
    kind=0
    if mat.name.startswith('LED • '):kind=2
    elif mat.name in ('sheen','amber','hearth','tv','coach'):kind=1
    elif mat.name in ('headlamp','taillamp','locofront','locoback','lamp','LED') or (bs and bs.inputs['Emission Strength'].default_value>0):kind=3
    if kind and bs and max(bs.inputs['Emission Color'].default_value[:3])>0:color=bs.inputs['Emission Color'].default_value[:3]
    if not kind:
        label=mat.name.split('.')[0]
        if label in ('tile','slate','graphite','Burgdach','Schiefer','pewter','umber','castleTile','Biber'):kind=4
        if label in ('asphalt','paving','ballast','grit','concrete','Platten'):kind=5
        if label in ('glass','Nachtglas','Haube','carGlass','solar'):kind=6
        if label in ('walnut','ebony','wood','Kakao'):kind=7
        if label in ('moat',):kind=8
        if label in ('brass','chrome','zinc','silver','steel','copper'):kind=9
        if label in ('masonry','clinker','Fuge','Klinker','Zimt'):kind=10
        if label in ('GFK','Dayglow','sapphire','cranberry','pearl','lagoon','merlot','sport','metallic'):kind=11
    return np.r_[np.clip(np.sqrt(np.maximum(0,color))*255+.5,0,255),kind].astype('u1').tolist()

# One indexed primitive per tile. Preserve different colours across shared edges.
def glb(key,parts):
    if not parts:return
    P=[];C=[];F=[];base=0
    for v,tri,mi,pal in parts:
        if not len(tri):continue
        n=len(pal)
        ids,idx=np.unique(tri.ravel().astype('int64')*n+np.repeat(mi,3),return_inverse=True)
        P.append(v[ids//n]);C.append(pal[ids%n]);F.append(idx+base);base+=len(ids)
    if not base:return
    p=convert(np.vstack(P)); colors=np.vstack(C).astype('u1')
    f=np.concatenate(F).astype('<H' if base<65536 else '<I')
    b=bytearray();views=[];access=[]
    def stream(a,kind,typ,**extra):
        views.append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes))
        b.extend(a.tobytes());b.extend(bytes(-len(b)%4))
        access.append(dict(bufferView=len(views)-1,componentType=kind,count=len(a),type=typ,**extra))
        return len(access)-1
    pos=stream(p,5126,'VEC3',min=p.min(0).tolist(),max=p.max(0).tolist())
    col=stream(colors,5121,'VEC4',normalized=True)
    index=stream(f,5123 if base<65536 else 5125,'SCALAR')
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],
             meshes=[dict(primitives=[dict(attributes={'POSITION':pos,'_PAINT':col},indices=index)])],
             buffers=[dict(byteLength=len(b))],bufferViews=views,accessors=access)
    js=data(doc);js+=b' '*(-len(js)%4)
    write(key,struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(b),len(js),0x4e4f534a)+js+struct.pack('<II',len(b),0x004e4942)+b,'glb')

for name in ['Gliders','Train','Cars','Weihnachtshaus','Garden lights','Roof lights','Snowflakes','Courtyard lights']:
    ctrl[name]=1.
ctrl['Auto cycle']=True;ctrl.update_tag();scene.frame_set(577)
objects=sorted([o for o in scene.objects if not o.hide_render],key=lambda o:o.name)
actors=[o for o in objects if o.name.startswith(('D-7158','D-4481','Regionalbahn / Wagen','Fahrt ','Bahn / Roter Regionalzug'))]
meta={o.name:dict(id=o.name,group='air' if o.name.startswith('D-') else 'cars' if o.name.startswith('Fahrt ') else 'rail') for o in actors}
cameras=[]
for o in objects:
    if o.type!='CAMERA':continue
    c=o.data
    target=next((x.target for x in o.constraints if x.type=='COPY_LOCATION' and x.target),None)
    q=Quaternion((1,0,0),-math.pi/2)@o.matrix_world.to_quaternion()
    pos=o.matrix_world.translation.copy()
    if target:pos-=target.matrix_world.translation
    cameras.append(dict(id=o.name.split()[0],name=o.name.split('•')[-1].strip(),pos=basis(pos),rotation=[q.x,q.y,q.z,q.w],fov=math.degrees(c.angle_x),focus=c.dof.focus_distance,target=target.name if target else None))
write('cameras',data(cameras),'json')
groups=defaultdict(list);tiles=defaultdict(list);trees=[];leds=[];prototypes={};lights=[]
deps=bpy.context.evaluated_depsgraph_get()
tileSize=200
# Use the actual Blender tree nursery at close range. These meshes are normally hidden instancing sources.
for form in sorted(bpy.data.collections['Baumschule'].objects,key=lambda f:f.name):
    if not form.name.startswith('Form '):continue
    index=int(form.name.split()[-1])
    me=form.data
    me.calc_loop_triangles()
    glb(f'nursery/{index}',[(array(me.vertices,'co',3),array(me.loop_triangles,'vertices',3,'i'),
        array(me.loop_triangles,'material_index',1,'i').ravel(),np.array([matcolor(m) for m in me.materials],'u1'))])
fixtures=[];treeYaw=[]
for ob in objects:
    name=ob.name
    if ob.type=='LIGHT':
        l=ob.data
        if l.type in ('POINT','SPOT') and l.energy>0 and not ob.parent:
            direction=basis(-ob.matrix_world.to_3x3().col[2].normalized())
            fixtures.append(basis(ob.matrix_world.translation)+[float(l.energy)]+list(l.color)+
                [math.cos(l.spot_size/2) if l.type=='SPOT' else -2]+direction+[float(name.startswith('Schein •'))])
        if ob.data.type=='POINT' and ob.data.energy>0:
            lights.append(basis(ob.matrix_world.translation)+list(ob.data.color)+[float(ob.data.energy)])
        continue
    if ob.type not in ('MESH','FONT','CURVE') or name.startswith('Ateliertisch'):continue
    axle=name.startswith('Antrieb ') and ob.parent and ob.parent.name in meta
    if axle:
        size=ob.parent.scale
        meta[ob.parent.name].setdefault('axles',[]).append(basis([p*s for p,s in zip(ob.location,size)]))
        if 'axle' in assets:continue
    if name=='Geobasis NRW • DGM1 & DOP':
        heights=array(ob.data.vertices,'co',3)[:,2].reshape(2421,1801)
        write('heights',np.round(heights[::4,::4]*100).astype('<i2').tobytes())
        img=next(n.image for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        (out/'aerial.jpg').write_bytes(img.packed_file.data if img.packed_file else Path(bpy.path.abspath(img.filepath)).read_bytes())
        py=Path(__file__).resolve().parents[2]/'.venv/bin/python'
        if py.exists():
            subprocess.run([str(py),'-I',str(Path(__file__).with_name('terrain.py')),str(out)],check=True)
            for row in range(11):
                for col in range(9):
                    key=f'{col}/{row}'
                    y,x=row*220,col*200
                    write('land/'+key,(out/f'land-{col}-{row}.jpg').read_bytes(),'jpg')
                    write('relief/'+key,np.round(heights[y:y+221,x:x+201]*100).astype('<i2').tobytes())
        continue
    if ob.type=='MESH' and ob.data.attributes.get('Dimensions'):
        m=ob.data;v=array(m.vertices,'co',3)
        dims=array(m.attributes['Dimensions'].data,'vector',3)
        treeYaw.append(array(m.attributes['Yaw'].data,'vector',3)[dims[:,2]>.05,2])
        idx=int(name.split()[-1].split('.')[0])
        rgb=matcolor(bpy.data.materials.get('Laub %02d'%idx))[:3]
        trees.append(np.column_stack([convert(v),dims[:,0],dims[:,2],np.tile(rgb+[idx],(len(v),1))])[dims[:,2]>.05])
        continue
    moving=name in meta
    if moving and not len(ob.data.vertices):continue
    if moving:
        proto=ob.data.name+'-'+'-'.join(f'{v:.4f}' for v in ob.matrix_world.to_scale())
        if proto in prototypes:
            meta[name]['mesh']=prototypes[proto];continue
    ev=ob.evaluated_get(deps)
    me=ev.to_mesh() if ob.type!='MESH' or ob.modifiers else ob.data
    if me is None or not len(me.vertices):continue
    v=array(me.vertices,'co',3)
    if axle:pass
    elif moving:v*=np.asarray(ob.matrix_world.to_scale(),'f')
    else:
        mx=np.array(ob.matrix_world,'f')
        if not np.allclose(mx,np.eye(4)):v=v@mx[:3,:3].T+mx[:3,3]
    pal=np.array([matcolor(m) for m in me.materials] or [[162,155,136,0]],'u1')
    if ob.get('LEDs') and len(v)==ob['LEDs']*6:
        beads=v.reshape(-1,6,3)
        leds.append(np.column_stack([convert(beads.mean(1)),(beads[:,4,2]-beads[:,5,2])*.5,np.tile(pal[0,:3],(len(beads),1))]))
        continue
    me.calc_loop_triangles()
    tri=array(me.loop_triangles,'vertices',3,'i')
    if not len(tri):continue
    mi=array(me.loop_triangles,'material_index',1,'i').ravel().clip(0,len(pal)-1)
    if me!=ob.data:ev.to_mesh_clear()
    part=(v,tri,mi,pal)
    if axle:
        glb('axle',[part]);continue
    if moving:
        key='actor/'+proto
        meta[name]['mesh']=prototypes[proto]=key
        glb(key,[part]);continue
    collection=ob.users_collection[0].name if ob.users_collection else ''
    special={'Haus Graven':'castle','Weihnachtshaus':'advent','Turmstraße':'turm','Manufaktur':'wood'}
    if collection in special or name=='Schnittkante':
        groups[special.get(collection,'wood')].append(part);continue
    # Keep principal faces in a permanent overview mesh, and small details in local tiles.
    center=v[tri[:,0],:2]
    big=np.sum((v[tri[:,0]]-v[tri[:,1]])**2,axis=1)>5
    if collection in ['Straßen','Bahn']:
        big=np.abs(np.cross(v[tri[:,1]]-v[tri[:,0]],v[tri[:,2]]-v[tri[:,0]])[:,2])>2.0
    if collection=='Verkehr / Parken':big[:]=False
    ids=np.floor(center[:,0]/tileSize).astype('i')*100+np.floor(center[:,1]/tileSize).astype('i')
    ids[big]=99999
    order=np.argsort(ids,kind='stable')
    for ix in np.split(order,np.flatnonzero(np.diff(ids[order]))+1):
        key=ids[ix[0]]
        if key==99999:groups['village'].append((v,tri[ix],mi[ix],pal))
        else:
            x=(key+50)//100;y=key-x*100
            tiles[f'tile/{x}/{y}'].append((v,tri[ix],mi[ix],pal))
print('meshes gathered',len(tiles),flush=True)
for k,parts in list(groups.items())+list(tiles.items()):glb(k,parts)
for k,values in [('trees',trees),('leds',leds),('lights',lights)]:
    write(k,np.vstack(values).astype('<f').tobytes())
write('yaw',np.concatenate(treeYaw).astype('<f').tobytes())
write('fixtures',np.asarray(fixtures,dtype='<f').tobytes())
print('geometry ready',len(assets),flush=True)
tracks=np.empty((len(actors),N+1,7),dtype='<f')
dusk=[]
for child in objects:
    if child.name.startswith('Antrieb ') and child.parent and child.parent.name in meta:
        meta[child.parent.name]['spin']=float(child.rotation_euler.y)/(scene.frame_current-1)
for frame in range(1,N+2):
    scene.frame_set(frame)
    dusk.append([ctrl['Dusk'],ctrl['Festive level']])
    for j,o in enumerate(actors):tracks[j,frame-1]=pose(o)
for j,o in enumerate(actors):
    key='motion/'+o.name
    write(key,tracks[j].tobytes())
    meta[o.name]['track']=key
write('dusk',np.asarray(dusk,dtype='<f').tobytes())
result=dict(version=1,scene=scene.name,frames=N,fps=scene.render.fps,tileSize=tileSize,actors=list(meta.values()),assets=assets)
(out/'draft.json').write_bytes(data(result))
print('exported',len(actors),'actors',len(assets),'assets',flush=True)
