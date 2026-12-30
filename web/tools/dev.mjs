import {createServer} from 'vite'
import {readFile,stat} from 'node:fs/promises'
import {createReadStream} from 'node:fs'
import path from 'node:path'
import {root,store,source,workspace,safeName,signature,build,validate} from './sync.mjs'
let state={phase:'waiting',revision:''},server
let saved='',pending='',since=0,working=false
function status(phase,extra={}){
  state={...state,phase,...extra}
  console.log(new Date().toLocaleTimeString(),phase,state.revision)
  server?.ws.send({type:'custom',event:'village:sync',data:state})
}
async function check(force=false){
  if(working)return
  working=true
  try{
    const stamp=await signature()
    if(!force){
      if(saved===stamp&&state.phase!=='error')return
      if(pending!==stamp){pending=stamp;since=Date.now();status('waiting');return}
      if(Date.now()-since<800||state.phase==='error')return
    }
    status('building')
    const m=await build(stamp)
    if(!m){status('waiting');pending='';return}
    saved=stamp
    status('ready',{revision:m.revision,updated:m.updated})
  }catch(e){
    if(state.phase!=='error')console.error(e)
    state.phase!=='error'&&status('error')
    if(force)process.exitCode=1
  }finally{working=false}
}
if(process.argv.includes('--once')){
  await check(true)
}else{
  try{
    const m=JSON.parse(await readFile(path.join(store,'manifest.json'),'utf8'))
    validate(m)
    const prev=JSON.parse(await readFile(path.join(workspace,'source.json'),'utf8'))
    if(m.revision===prev.revision&&prev.stamp===await signature()){
      await Promise.all(Object.values(m.assets).map(f=>stat(path.join(store,f))))
      saved=prev.stamp
      status('ready',{revision:m.revision,updated:m.updated})
    }
  }catch{}
  console.log('Watching',source)
  server=await createServer({root,server:{host:'127.0.0.1',port:Number(process.env.PORT||5196),strictPort:true,
    fs:{strict:true,allow:[root],deny:['**/.work/**','**/.git/**','**/.env*']},watch:{ignored:['**/.work/**']}},
    plugins:[{name:'village-assets',configureServer(vite){
      vite.middlewares.use('/scene',(req,res)=>{
        const id=(req.url||'').slice(1).split('?')[0]
        if(id==='status'){res.setHeader('Cache-Control','no-store');res.setHeader('Content-Type','application/json');return res.end(JSON.stringify(state))}
        if(id!=='manifest.json'&&!safeName.test(id)){res.statusCode=404;return res.end()}
        res.setHeader('Content-Type',id.endsWith('.json')?'application/json':id.endsWith('.jpg')?'image/jpeg':'application/octet-stream')
        res.setHeader('Cache-Control',id==='manifest.json'?'no-store':'public,max-age=31536000,immutable')
        createReadStream(path.join(store,id)).on('error',()=>{res.statusCode=404;res.end()}).pipe(res)
      })
    }}]})
  await server.listen()
  server.printUrls()
  await check()
  setInterval(()=>check(),550)
}
