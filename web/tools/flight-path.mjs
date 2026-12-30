// Sample the actual web camera and the two exported Blender tracking targets.
// Run from web/ after an up-to-date sync of the master.
import {createServer} from 'vite'
import {readFile,writeFile} from 'node:fs/promises'
import path from 'node:path'
import {Vector3,PerspectiveCamera} from 'three'
import {root,store,workspace,signature} from './sync.mjs'
const json=async file=>JSON.parse(await readFile(file,'utf8'))
const meta=await json(path.join(workspace,'source.json'))
const manifest=await json(path.join(store,'manifest.json'))
if(meta.stamp!==await signature()||manifest.revision!==meta.revision)throw Error('Refresh the web export before sampling')
const cameras=await json(path.join(store,manifest.assets.cameras))
const actors=new Map(),tracks=new Map()
for(const id of ['07','08']){
  const name=cameras.find(c=>c.id===id).target
  const key=manifest.actors.find(a=>a.id===name).track
  const bytes=await readFile(path.join(store,manifest.assets[key]))
  tracks.set(name,new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4))
  actors.set(name,{position:new Vector3()})
}
const server=await createServer({root,configFile:false,server:{middlewareMode:true,ws:false,hmr:false,watch:null},optimizeDeps:{noDiscovery:true}})
try{
  const {sceneTime,tourLight,rig,frameTour}=await server.ssrLoadModule('/src/tour.ts')
  const {night,festive}=await server.ssrLoadModule('/src/world.ts')
  const camera=new PerspectiveCamera(35,16/9),focus=new Vector3()
  const xyz=p=>[p.x,-p.z,p.y]
  const fps=48,rows=[]
  for(let i=0;i<=fps*48;i++){
    const t=i/fps,f=sceneTime(t)*manifest.fps
    for(const [name,data] of tracks){
      const offset=7*Math.floor(f)
      actors.get(name).position.fromArray(data,offset).lerp(new Vector3().fromArray(data,offset+7),f%1)
    }
    tourLight(t,1)
    frameTour(t,{actors,cameras},camera,focus)
    const [distance,az,el,width]=rig(t)
    rows.push({position:xyz(camera.position),focus:xyz(focus),az,el,distance,width,
      clock:f>1000?f-manifest.frames:f,dusk:night.value,led:festive.value,
      glider:xyz(actors.get(cameras.find(c=>c.id==='07').target).position),
      train:xyz(actors.get(cameras.find(c=>c.id==='08').target).position)})
  }
  if(rows.some((r,i)=>i>0&&!(r.clock>rows[i-1].clock&&r.clock-rows[i-1].clock<1)))throw Error('Discontinuous clock')
  await writeFile(path.join(root,'../Panoramaflug/camera.json'),JSON.stringify({revision:meta.revision,fps,rows}))
  console.log(rows.length,rows[0],rows[720])
}finally{await server.close()}
