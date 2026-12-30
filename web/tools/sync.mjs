import {createHash} from 'node:crypto'
import {spawn} from 'node:child_process'
import {readFile,writeFile,mkdir,mkdtemp,rm,rename,stat,access,copyFile} from 'node:fs/promises'
import path from 'node:path'
import {fileURLToPath} from 'node:url'

export const root=fileURLToPath(new URL('../',import.meta.url))
export const source=path.resolve(root,process.env.WIESCHEID_BLEND||'../Wiescheid-Platzrunde.blend')
export const workspace=path.resolve(root,'.work',process.env.WIESCHEID_TEST==='1'?'sandbox':'local')
export const store=path.join(workspace,'scene')
export const blender=process.env.BLENDER||'/Applications/Blender.app/Contents/MacOS/Blender'
const exporter=path.join(root,'tools/export.py')
export function run(cmd,args){
  return new Promise((resolve,reject)=>{
    const child=spawn(cmd,args,{stdio:['ignore','inherit','inherit'],cwd:root})
    child.on('error',reject)
    child.on('exit',code=>code===0?resolve():reject(new Error(path.basename(cmd)+' exited '+code)))
  })
}
export async function signature(){
  return JSON.stringify([source,...await Promise.all([source,exporter,path.join(root,'tools/terrain.py'),fileURLToPath(import.meta.url)].map(async p=>{
    const f=await stat(p,{bigint:true})
    return [String(f.ino),String(f.size),String(f.mtimeNs)]
  }))])
}
export const hash=b=>createHash('sha256').update(b).digest('hex').slice(0,24)
export const safeName=/^[a-f0-9]{24}\.(bin|json|jpg|glb)$/
export function validate(m){
  if(m.version!==1||m.frames!==1152||m.fps!==24) throw Error('Unsupported village timeline')
  for(const name of Object.values(m.assets)) if(!safeName.test(name))throw Error('Invalid asset name')
  for(const key of ['village','heights','texture','cameras','turm','advent','trees','leds','castle','dusk','wood','lights'])
    if(!m.assets[key])throw Error('Missing layer '+key)
  if(!m.actors.some(a=>a.id.includes('Platzrunde')))throw Error('Missing glider')
  for(const a of m.actors)if(!m.assets[a.track]||(a.mesh&&!m.assets[a.mesh]))throw Error('Missing track or mesh for '+a.id)
}
export async function publish(folder,stamp){
  const m=JSON.parse(await readFile(path.join(folder,'draft.json'),'utf8'))
  const raw=path.join(folder,'aerial.jpg'),jpg=path.join(folder,'terrain.jpg')
  if(!m.assets['land/0/0']){
    if(process.platform!=='darwin')throw Error('Terrain export requires Pillow in the repository .venv')
    await run('/usr/bin/sips',['-Z','4096','-s','format','jpeg','-s','formatOptions','90',raw,'--out',jpg])
  }
  m.assets.texture=hash(await readFile(jpg))+'.jpg'
  await rename(jpg,path.join(folder,m.assets.texture))
  validate(m)
  const cams=JSON.parse(await readFile(path.join(folder,m.assets.cameras),'utf8'))
  if(!cams.some(c=>c.id==='07')||cams.some(c=>c.target&&!m.actors.some(a=>a.id===c.target)))throw Error('Incomplete tracking camera')
  for(const [key,file] of Object.entries(m.assets)){
    const p=path.join(folder,file)
    const b=await readFile(p)
    if(!b.length||hash(b)!==file.split('.')[0])throw Error('Corrupt '+key)
    if(file.endsWith('.glb')&&(b.toString('ascii',0,4)!=='glTF'||b.readUInt32LE(8)!==b.length))throw Error('Broken model '+key)
    if(key.startsWith('motion/')&&(b.length!==(m.frames+1)*28||!new Float32Array(b.buffer,b.byteOffset,b.length/4).every(Number.isFinite)))throw Error('Broken motion '+key)
    const dest=path.join(store,file)
    try{await access(dest)}catch{await copyFile(p,dest)}
  }
  m.revision=hash(JSON.stringify(m))
  m.updated=Date.now()
  if(stamp!==await signature())return null
  const tmp=path.join(folder,'manifest.json')
  await writeFile(tmp,JSON.stringify(m))
  await rename(tmp,path.join(store,'manifest.json'))
  await writeFile(path.join(workspace,'source.json'),JSON.stringify({stamp,revision:m.revision}))
  return m
}
export async function build(stamp){
  await mkdir(store,{recursive:true})
  const folder=await mkdtemp(path.join(workspace,'stage-'))
  try{
    await run(blender,['-b','--factory-startup','--disable-autoexec','-t','6',source,'--python-exit-code','1','-P',exporter,'--',folder])
    return await publish(folder,stamp)
  }finally{await rm(folder,{recursive:true,force:true})}
}
