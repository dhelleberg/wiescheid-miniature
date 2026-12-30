import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'

export type Bookmark={id:string,name:string,pos:number[],rotation:number[],focus:number,fov:number,target?:string}
type Actor={id:string,axles?:number[][],spin?:number,mesh?:string,group:'air'|'cars'|'rail',track:string}
export type Manifest={frames:number,fps:number,revision:string,updated:number,assets:Record<string,string>,actors:Actor[],tileSize:number}
import {modelPaint,night,festive,lightGrid,groundPaint} from './surfaces'
export {night,festive}
const loader=new GLTFLoader()
const detailedLeaf=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
detailedLeaf.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec3 twig;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n twig=(instanceMatrix*vec4(position,1.)).xyz;')
  shader.fragmentShader='varying vec3 twig;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    float moss=sin(twig.x*22.+twig.y*30.)*cos(twig.z*28.-twig.x*14.);
    float speck=fract(sin(dot(floor(twig*22.),vec3(13.13,7.823,5.51)))*1734.);
    diffuseColor.rgb*=1.02+.14*moss+.28*(speck-.5);
  `)
}
function mesh(g:T.BufferGeometry,mat:T.Material=modelPaint){
  const m=new T.Mesh(g,mat)
  m.receiveShadow=true;m.castShadow=true
  return m
}
const leafPaint=new T.MeshLambertMaterial()
leafPaint.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec3 crown;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncrown=position;')
  shader.fragmentShader='varying vec3 crown;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    float fleck=sin(crown.x*51.+crown.y*22.)*cos(crown.z*44.-crown.x*29.);
    diffuseColor.rgb*=.91+.2*crown.y+fleck*.082;
  `)
}
function foliage(a:Float32Array,assets:Map<string,Asset>){
  const yaw=assets.get('yaw') as Float32Array
  const refs:{canopy:T.InstancedMesh,stems:T.InstancedMesh,n:number}[]=[]
  const detail=new Map<number,T.InstancedMesh>()
  for(const [key,g] of assets){
    if(!key.startsWith('nursery/')||!(g instanceof T.BufferGeometry))continue
    if(!g.attributes.normal){
      g.computeVertexNormals()
      const pigment=g.attributes._paint
      const color=new T.BufferAttribute(new Float32Array(pigment.count*3),3)
      for(let j=0;j<pigment.count;j++)color.setXYZ(j,pigment.getX(j)**2,pigment.getY(j)**2,pigment.getZ(j)**2)
      g.setAttribute('color',color)
    }
    const model=new T.InstancedMesh(g,detailedLeaf,280)
    model.castShadow=model.receiveShadow=true
    model.frustumCulled=model.visible=false
    detail.set(Number(key.split('/')[1]),model)
  }
  const group=new T.Group()
  const buckets=new Map<string,number[]>()
  for(let i=0;i<a.length;i+=9){
    const type=a[i+8]
    const key=[Math.floor(a[i]/180),Math.floor(a[i+2]/180),type>=26&&type<32?'fir':'leaf'].join('/')
    if(!buckets.has(key))buckets.set(key,[])
    buckets.get(key)!.push(i)
  }
  const broad=new T.IcosahedronGeometry(1,1)
  const p=broad.attributes.position
  for(let i=0;i<p.count;i++){
    const v=new T.Vector3().fromBufferAttribute(p,i)
    v.multiplyScalar(1+Math.sin(v.x*9+v.y*23+v.z*18)*.085)
    p.setXYZ(i,v.x,v.y,v.z)
  }
  broad.computeBoundingSphere()
  const fir=new T.ConeGeometry(1,2,8)
  const trunk=new T.CylinderGeometry(.065,.11,1,5)
  const dummy=new T.Object3D(),c=new T.Color()
  for(const [key,indices] of buckets){
    const pine=key.endsWith('fir')
    const canopy=new T.InstancedMesh(pine?fir:broad,leafPaint,indices.length)
    const stems=new T.InstancedMesh(trunk,leafPaint,indices.length)
    indices.forEach((i,n)=>{
      refs[i/9]={canopy,stems,n}
      const x=a[i],y=a[i+1],z=a[i+2],r=a[i+3],h=a[i+4],bush=a[i+8]>=32
      dummy.rotation.y=i*1.826
      dummy.position.set(x,y+h*(bush?.44:.61),z)
      dummy.scale.set(r*.96,h*(bush?.53:.46),r*.9)
      dummy.updateMatrix();canopy.setMatrixAt(n,dummy.matrix)
      c.setRGB(a[i+5]/255,a[i+6]/255,a[i+7]/255).multiply(c).multiplyScalar(.92+.14*Math.sin(i))
      canopy.setColorAt(n,c)
      dummy.position.y=y+h*.21;dummy.scale.set(r,h*.50,r)
      dummy.updateMatrix();stems.setMatrixAt(n,dummy.matrix);stems.setColorAt(n,c.set(0x655038))
    })
    for(const obj of [canopy,stems]){obj.castShadow=obj.receiveShadow=true;group.add(obj)}
  }
  if(detail.size)group.add(...Array.from(detail.values()))
  const hidden=new T.Matrix4().makeScale(0,0,0)
  const saved=new Map<number,T.Matrix4[]>()
  const pos=new T.Vector3(),clip=new T.Frustum(),vp=new T.Matrix4()
  let last=''
  group.userData.refine=(camera:T.PerspectiveCamera,aim:T.Vector3,span:number,profile:string)=>{
    if(!detail.size)return
    const limit=span>680||profile==='fast'?0:profile==='ultra'?280:80
    const key=[...camera.position.toArray(),...aim.toArray(),span].map(x=>Math.round(x/4)).join('/')+'/'+limit
    if(last===key)return
    last=key
    for(const [i,pair] of saved){
      const {canopy,stems,n}=refs[i/9]
      canopy.setMatrixAt(n,pair[0]);stems.setMatrixAt(n,pair[1])
      canopy.instanceMatrix.needsUpdate=stems.instanceMatrix.needsUpdate=true
    }
    saved.clear()
    for(const model of detail.values()){model.count=0;model.visible=false}
    if(!limit)return
    camera.updateMatrixWorld()
    clip.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
    const candidates:[number,number][]=[]
    const radius=Math.min(440,Math.max(100,span*1.65))
    const sphere=new T.Sphere(pos)
    for(let i=0;i<a.length;i+=9){
      if(Math.abs(a[i]-aim.x)>radius||Math.abs(a[i+2]-aim.z)>radius)continue
      pos.set(a[i],a[i+1]+a[i+4]*.55,a[i+2])
      sphere.radius=a[i+4]*.7+3
      if(!clip.intersectsSphere(sphere))continue
      const dist=pos.distanceTo(camera.position)
      const score=(dist+.5*pos.distanceTo(aim))/Math.max(.7,a[i+3])**.72
      candidates.push([i,score])
    }
    for(const [i] of candidates.sort((a,b)=>a[1]-b[1]).slice(0,limit)){
      const model=detail.get(a[i+8])
      if(!model)continue
      const {canopy,stems,n}=refs[i/9]
      const pair=[new T.Matrix4(),new T.Matrix4()]
      canopy.getMatrixAt(n,pair[0]);stems.getMatrixAt(n,pair[1]);saved.set(i,pair)
      canopy.setMatrixAt(n,hidden);stems.setMatrixAt(n,hidden)
      canopy.instanceMatrix.needsUpdate=stems.instanceMatrix.needsUpdate=true
      dummy.position.fromArray(a,i);dummy.rotation.y=yaw[i/9]
      dummy.scale.set(a[i+3],a[i+4],a[i+3]);dummy.updateMatrix()
      model.setMatrixAt(model.count++,dummy.matrix)
      model.visible=true;model.instanceMatrix.needsUpdate=true
    }
  }
  return group
}

export const pointScale={value:1}
function sparkles(a:Float32Array,isXmas:boolean){
  const pos=[],tint=[],scale=[]
  for(let i=0;i<a.length;i+=7){
    pos.push(a[i],a[i+1],a[i+2])
    if(isXmas){
      scale.push(a[i+3]);tint.push(...Array.from(a.slice(i+4,i+7),c=>(c/255)**2))
    }else{
      scale.push(.18);tint.push(a[i+3],a[i+4],a[i+5])
    }
  }
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  geometry.setAttribute('lampColor',new T.Float32BufferAttribute(tint,3))
  geometry.setAttribute('radius',new T.Float32BufferAttribute(scale,1))
  const mat=new T.ShaderMaterial({
    uniforms:{pointScale,power:isXmas?festive:night},transparent:true,depthWrite:false,blending:T.AdditiveBlending,
    vertexShader:`uniform float pointScale;attribute float radius;attribute vec3 lampColor;varying vec3 tint; varying float intensity;
    void main(){vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;
      float sz=radius*projectionMatrix[1][1]*3600./max(1.,-v.z);
      gl_PointSize=clamp(sz,2.,28.)*pointScale;intensity=clamp(sz*.53,0.,1.);tint=lampColor;}`,
    fragmentShader:`varying vec3 tint; varying float intensity;uniform float power;
    void main(){float d=distance(gl_PointCoord,vec2(.5));float b=exp(-92.*d*d)+.32*exp(-16.*d*d);
    gl_FragColor=vec4(tint*1.45,b*intensity*power);}`
  })
  const o=new T.Points(geometry,mat);o.renderOrder=2
  return o
}
async function get(url:string){
  const r=await fetch('/scene/'+url)
  if(!r.ok)throw Error('Could not load '+url)
  return r
}
async function geometry(url:string){
  const gltf=await loader.parseAsync(await (await get(url)).arrayBuffer(),'')
  const m=gltf.scene.children[0] as T.Mesh
  if(!m.geometry.getAttribute('_paint'))throw Error('Missing palette')
  return m.geometry
}
function dispose(obj:T.Object3D){
  obj.traverse(child=>{
    if(child instanceof T.InstancedMesh)child.dispose()
    if(child instanceof T.Mesh||child instanceof T.Points){
      child.geometry.dispose()
      if(child.material!==detailedLeaf&&child.material!==modelPaint&&child.material!==leafPaint){
        child.material.map?.dispose();child.material.dispose()
      }
    }
  })
}
type Asset=T.Object3D|T.BufferGeometry|Float32Array|Bookmark[]
async function load(m:Manifest,key:string):Promise<Asset>{
  const url=m.assets[key]
  if(key==='cameras')return (await get(url)).json()
  if(url.endsWith('.glb')){
    const g=await geometry(url)
    return (key==='axle'||key.startsWith('nursery/')||key.startsWith('actor/'))?g:mesh(g)
  }
  const fine=key.startsWith('land/')
  if(fine||key==='heights'){
    const [image,elevation]=await Promise.all([
      new T.TextureLoader().loadAsync('/scene/'+(fine?url:m.assets.texture)),
      get(fine?m.assets[key.replace('land/','relief/')]:url).then(r=>r.arrayBuffer())
    ])
    image.colorSpace=T.SRGBColorSpace;image.anisotropy=16
    const h=new Int16Array(elevation),material=groundPaint(image)
    const group=new T.Group()
    for(let row=0;row<11;row++)for(let col=0;col<9;col++){
      const name='land/'+col+'/'+row
      if(fine&&key!==name)continue
      const nx=fine?200:50,ny=fine?220:55
      const g=new T.PlaneGeometry(200,220,nx,ny)
      g.rotateX(-Math.PI/2);g.translate(-980+col*200,0,-1490+row*220)
      for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
        const k=j*(nx+1)+i,u=i/nx,v=1-j/ny
        let z=h[(row*55+j)*451+col*50+i]*.01-.18
        if(fine){
          // Blend to the 4 m mesh along the perimeter to avoid cracks as tiles stream in.
          const x=Math.min(196,i-i%4),y=Math.min(216,j-j%4),t=y*201+x
          const mix=T.MathUtils.lerp
          const edge=mix(mix(h[t],h[t+4],(i-x)/4),mix(h[t+804],h[t+808],(i-x)/4),(j-y)/4)
          z=mix(edge*.01-.18,h[k]*.01-.055,Math.min(1,i/4,j/4,(nx-i)/4,(ny-j)/4))
          g.attributes.uv.setXY(k,(4+1000*u)/1008,(4+1100*v)/1108)
        }else g.attributes.uv.setXY(k,(col+u)/9,(10-row+v)/11)
        g.attributes.position.setY(k,z)
      }
      g.computeVertexNormals()
      const ground=mesh(g,material);ground.name=name;ground.castShadow=false
      group.add(ground)
    }
    return group
  }
  const raw=await (await get(url)).arrayBuffer()
  const a=new Float32Array(raw)
  if(key==='leds'||key==='lights')return sparkles(a,key==='leds')
  return a
}
export class World{
  root=new T.Group()
  forest=new T.Group()
  cache=new Map<string,Asset>()
  actors=new Map<string,T.Object3D>()
  manifest!:Manifest
  cameras:Bookmark[]=[]
  pending=new Set<string>()
  private failed=new Set<string>()
  private frameQ=new T.Quaternion()
  private point=new T.Vector3()
  async refresh(m:Manifest){
    const old=this.manifest
    const items=new Map<string,Asset>()
    const keys=Object.keys(m.assets).filter(k=>k!=='texture'&&!k.startsWith('relief/')&&(!(k.startsWith('tile/')||k.startsWith('land/'))||this.cache.has(k)))
    const changed:string[]=[]
    const queue=keys.slice()
    await Promise.all(Array.from({length:8},async()=>{
      while(queue.length){
        const k=queue.shift()!,prev=this.cache.get(k)
        if(prev&&old?.assets[k]===m.assets[k]&&(!k.startsWith('land/')||old.assets[k.replace('land/','relief/')]===m.assets[k.replace('land/','relief/')])&&(k!=='heights'||old.assets.texture===m.assets.texture))items.set(k,prev)
        else{items.set(k,await load(m,k));changed.push(k)}
      }
    }))
    for(const [k,obj] of this.cache){
      if(items.get(k)===obj)continue
      if(obj instanceof T.Object3D){this.root.remove(obj);dispose(obj)}
      if(obj instanceof T.BufferGeometry)obj.dispose()
    }
    for(const value of items.values())if(value instanceof T.Object3D&&!value.parent)this.root.add(value)
    if(!old||items.get('fixtures')!==this.cache.get('fixtures'))lightGrid(items.get('fixtures') as Float32Array||new Float32Array(12))
    if(!old||changed.some(k=>k==='trees'||k==='yaw'||k.startsWith('nursery/'))){
      this.root.remove(this.forest);dispose(this.forest)
      this.forest=foliage(items.get('trees') as Float32Array,items);this.root.add(this.forest)
    }
    this.failed.clear();this.cache=items;this.manifest=m;this.cameras=items.get('cameras') as Bookmark[]
    for(const a of this.actors.values())this.root.remove(a)
    this.actors.clear()
    for(const item of m.actors){
      const o=item.mesh?mesh(items.get(item.mesh) as T.BufferGeometry):new T.Group()
      for(const location of item.axles||[]){
        const wheels=mesh(items.get('axle') as T.BufferGeometry)
        wheels.position.fromArray(location);o.add(wheels)
      }
      o.name=item.id;this.root.add(o);this.actors.set(item.id,o)
    }
    this.root.userData.changed=changed
    this.root.userData.revision=m.revision
  }
  update(time:number,day:string,brightness:number,speed:number){
    const m=this.manifest
    const frame=time*m.fps
    const curve=this.cache.get('dusk') as Float32Array
    const f=Math.floor(frame)%m.frames
    night.value=day==='auto'?curve[f*2]:day==='day'?0:day==='dusk'?.64:1
    festive.value=(day==='auto'?curve[f*2+1]:day==='day'?0:1)*brightness
    for(const item of m.actors){
      const t=frame*(item.group==='air'?speed:1)%m.frames
      const a=this.cache.get(item.track) as Float32Array
      const i=Math.floor(t)*7,u=t%1
      const o=this.actors.get(item.id)!
      if(item.spin)for(const wheels of o.children)wheels.rotation.z=-item.spin*t
      o.position.fromArray(a,i).lerp(this.point.fromArray(a,i+7),u)
      o.quaternion.fromArray(a,i+3).slerp(this.frameQ.fromArray(a,i+10),u)
    }
  }
  tiles(target:T.Vector3,span:number,camera:T.PerspectiveCamera,profile:string){
    this.forest.userData.refine(camera,target,span,profile)
    const m=this.manifest,w=m.tileSize
    const x=target.x/w,y=-target.z/w
    const radius=span>1500?0:Math.min(3.4,1.28+span/350)
    let available=4-this.pending.size
    const needs:Array<[string,number]>=[]
    for(const k in m.assets){
      const land=k.startsWith('land/')
      if(!land&&!k.startsWith('tile/'))continue
      const [,ix,iy]=k.split('/')
      const d=land?Math.hypot(+ix+.5-(target.x+1080)/200,+iy+.5-(target.z+1600)/220):Math.hypot(+ix+.5-x,+iy+.5-y)
      const reach=land?(span>740||profile==='fast'?-2:profile==='ultra'?1.72:1.15):radius
      const held=this.cache.get(k)
      if(held instanceof T.Object3D){
        held.visible=d<=reach+.15
        if(d>reach+(land?.45:1.3)){this.root.remove(held);dispose(held);this.cache.delete(k)}
      }else if(d<=reach&&!this.pending.has(k)&&!this.failed.has(k))needs.push([k,d])
    }
    for(const low of (this.cache.get('heights') as T.Group).children){
      low.visible=!(this.cache.get(low.name) as T.Group|undefined)?.visible
    }
    for(const [key] of needs.sort((a,b)=>a[1]-b[1])){
      if(available--<=0)break
      this.pending.add(key)
      load(m,key).then(asset=>{
        if(!(asset instanceof T.Object3D))return
        if(m!==this.manifest||this.cache.has(key)){dispose(asset);return}
        this.root.add(asset);this.cache.set(key,asset);this.invalidate()
      }).catch(e=>{if(m===this.manifest)this.failed.add(key);console.warn(e)}).finally(()=>{this.pending.delete(key);this.invalidate()})
    }
  }
  invalidate=()=>{}
}
