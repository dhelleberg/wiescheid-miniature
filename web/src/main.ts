import {tourId,sceneTime,chapter,frameTour,tourLight} from './tour'
import * as T from 'three'
import {Lens} from './lens'
import {reflectMoat} from './moat'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {World,night,pointScale,type Bookmark,type Manifest} from './world'
const el=(id:string)=>document.getElementById(id)!
const input=(id:string)=>el(id) as HTMLInputElement
const paths:Record<string,string>={
  full:'M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5',close:'M6 6l12 12M6 18 18 6',
  plane:'M21 3c-1-1-3 0-5 2l-4 4-9-2-2 2 8 4-3 4H3l-1 1 4 2 1 3 2-1v-3l4-4 4 8 2-2-2-10 3-4c1-1 2-3 1-4Z',
  home:'M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10',plus:'M4 12h16M12 4v16',minus:'M4 12h16',
  up:'M6 15l6-6 6 6',play:'M6 3.8v16.4c0 .9 1 1.4 1.8.9L21 12.9c.7-.4.7-1.4 0-1.8L7.8 2.9c-.8-.5-1.8 0-1.8.9Z',
  pause:'M6 4h4v16H6zM14 4h4v16h-4z',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l1.5 1.5m13 13L20 20M4 20l1.5-1.5m13-13L20 4',
  tune:'M3 6h4m4 0h10M3 12h10m4 0h4M3 18h4m4 0h10M11 6a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0M11 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
  night:'M20 15A9 9 0 0 1 9 3a9 9 0 1 0 11 12Z',dusk:'M2 17h20M6 21h12M6 17a6 6 0 0 1 12 0M12 4v3M3 8l2 2m16-2-2 2',
  auto:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 6v6l4 2',
  camera:'M3 6h5l2-3h4l2 3h5v14H3zM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
}
function icon(name:string){
  return '<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 24 24" fill="'+(['play','pause'].includes(name)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="'+paths[name]+'"/></svg>'
}
document.querySelectorAll<HTMLElement>('[data-icon]').forEach(x=>x.innerHTML=icon(x.dataset.icon!))
const canvas=el('village') as HTMLCanvasElement
const world=new World()
function createRenderer(){
  try{return new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'})}
  catch(error){
    el('loadText').textContent='This view needs WebGL 2. Try Chrome or Safari with hardware acceleration enabled.'
    document.querySelector<HTMLElement>('.line')!.hidden=true
    throw error
  }
}
const renderer=createRenderer()
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap
const scene=new T.Scene(),camera=new T.PerspectiveCamera(36,1,.25,16000)
const sunlight=new T.DirectionalLight(0xffebc3,2.4)
const lens=new Lens(renderer,scene,camera,sunlight)
renderer.shadowMap.autoUpdate=false
const profile=el('profile') as HTMLSelectElement
profile.value=lens.supported?(innerWidth<700?'balanced':'ultra'):'fast'
let capturing=false
const quality=()=>capturing?'ultra':profile.value
const controls=new OrbitControls(camera,canvas)
controls.maxPolarAngle=Math.PI*.49;controls.minDistance=2;controls.maxDistance=10800
const sky=new T.HemisphereLight(0xfff8ee,0x948979,1.8)
sunlight.castShadow=true;sunlight.shadow.mapSize.set(2048,2048)
sunlight.shadow.bias=-.00015;sunlight.shadow.normalBias=.09;sunlight.shadow.radius=2
scene.add(sunlight,sky,sunlight.target,world.root)
const floor=new T.Mesh(new T.PlaneGeometry(60000,60000),new T.MeshLambertMaterial({color:0x9a9c8b}))
floor.rotation.x=-Math.PI/2;floor.position.y=-76;floor.receiveShadow=true;scene.add(floor)
scene.background=new T.Color(0xe4ddca)
scene.fog=new T.Fog(0xe5e8dc,600,3000)
let time=57/24,running=false,rate=1,flight=1,day='day',brightness=1,dirty=true,mode='07',orbit=false
const params=new URLSearchParams(location.search)
let launchTour=params.has('tour'),savedDay='day',savedTime=0,savedRate=1,savedRunning=false
let preset:Bookmark
const touring=()=>mode===tourId
let lastActivity=performance.now()
function reveal(){
  lastActivity=performance.now()
  el('viewer').classList.remove('cinema')
}
for(const event of ['pointermove','pointerdown','keydown','focusin'])
  window.addEventListener(event,reveal,{capture:true,passive:true})
const previous=new T.Vector3(),delta=new T.Vector3()
const invalidate=()=>{dirty=true;canvas.dataset.settled='no'}
world.invalidate=invalidate
controls.addEventListener('change',invalidate)
function manual(){
  if(touring()&&running)play()
  orbit=true
}
controls.addEventListener('start',manual)
const changeTime=(v:number)=>{
  if(touring())orbit=false
  time=v;input('time').value=String(time)
  const seconds=touring()&&time>=47.999?48:Math.floor(time)
  el('elapsed').textContent='00:'+String(seconds).padStart(2,'0')
  input('time').setAttribute('aria-valuetext',touring()?chapter(time)+', '+seconds+' seconds':'Frame '+(1+Math.floor(time*24)))
  fill(input('time'));invalidate()
}
function fill(elem:HTMLInputElement){elem.style.setProperty('--value',String(100*Number(elem.value)/Number(elem.max))+'%')}
function project(){
  const ratio=innerWidth/innerHeight
  const factor=mode==='07'?1.26:1
  const angle=T.MathUtils.degToRad(preset.fov)
  camera.aspect=ratio
  camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(angle/2)*factor/Math.min(1.48,ratio)))
  camera.updateProjectionMatrix()
}
function resize(){
  const high=quality()==='ultra',fast=quality()==='fast'
  const budget=high?5200000:fast?1300000:2300000
  const ratio=capturing?Math.min(3840/Math.max(innerWidth,innerHeight),2160/Math.min(innerWidth,innerHeight)):
    Math.min(devicePixelRatio,high?2:fast?.9:1.35,Math.sqrt(budget/(innerWidth*innerHeight)))
  renderer.setDrawingBufferSize(innerWidth,innerHeight,ratio)
  pointScale.value=canvas.height/840
  const size=Math.min(renderer.capabilities.maxTextureSize,high?4096:fast?1024:2048)
  if(sunlight.shadow.mapSize.x!==size){
    sunlight.shadow.map?.dispose();sunlight.shadow.map=null
    sunlight.shadow.mapSize.set(size,size)
  }
  input('focus').disabled=fast||!lens.supported
  el('refine').textContent=!lens.supported?'HDR unavailable on this device.':fast?'Fast uses a single exposure.':'Pause to refine the focus and fine detail.'
  fill(input('focus'))
  if(preset)project()
  invalidate()
}
window.addEventListener('resize',resize);resize()
function applyLight(v:string){
  day=v
  for(const c of el('times').children)c.classList.toggle('active',c.textContent?.toLowerCase()===v)
  el('mode').textContent=v[0].toUpperCase()+v.slice(1)
  el('lightIcon').innerHTML=icon(v);invalidate()
}
function startTour(){
  if(!touring()){
    savedTime=time;savedDay=day;savedRate=rate;savedRunning=running
  }
  reveal();mode=tourId;orbit=false
  rate=1;el('speed').textContent='1×'
  input('flight').disabled=true
  el('flightValue').textContent='Tour timing'
  el('tour').classList.add('active')
  el('choices').querySelector('.active')?.classList.remove('active')
  el('symbol').innerHTML=icon('camera')
  applyLight('auto');changeTime(0);closePanels()
  if(!running)play()
  then=performance.now()
}
el('tour').onclick=startTour
function select(id:string){
  if(touring()){
    reveal();mode=id
    rate=savedRate;el('speed').textContent=rate+'×'
    input('flight').disabled=false
    el('flightValue').textContent=flight+'×'
    el('tour').classList.remove('active')
    changeTime(savedTime);applyLight(savedDay)
    if(savedRunning!==running)play()
  }
  mode=id;orbit=false
  preset=world.cameras.find(x=>x.id===id)??world.cameras[0]
  world.update(time,day,brightness,flight)
  previous.copy(world.actors.get(preset.target||'')?.position??new T.Vector3())
  camera.position.fromArray(preset.pos).add(previous)
  camera.quaternion.fromArray(preset.rotation)
  const focus=mode==='20'?1680:preset.focus
  controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(delta),focus)
  project();controls.update()
  el('shot').textContent='CAMERA '+preset.id
  el('name').textContent=preset.name
  el('symbol').innerHTML=icon(mode==='07'?'plane':'camera')
  for(const b of el('choices').querySelectorAll('button'))b.classList.toggle('active',b.dataset.id===mode)
  closePanels();invalidate()
}
const aim=new T.Vector3(),along=new T.Vector3()
function render(exportSamples=0,subframe=false){
  if(touring()){
    world.update(sceneTime(time),day,brightness,1)
    if(day==='auto')tourLight(time,brightness)
    if(!orbit)frameTour(time,world,camera,controls.target)
    const title=chapter(time)
    if(el('name').textContent!==title)el('name').textContent=title
    el('shot').textContent='PANORAMA'
  }else{
    world.update(time,day,brightness,flight)
    const obj=world.actors.get(preset.target||'')
    if(obj){
      delta.subVectors(obj.position,previous);camera.position.add(delta);controls.target.add(delta)
      previous.copy(obj.position)
    }
  }
  controls.update()
  const dist=camera.position.distanceTo(controls.target)
  const span=dist*2*Math.tan(camera.fov*Math.PI/360)*camera.aspect
  camera.near=Math.max(.06,Math.min(10,dist/235));camera.updateProjectionMatrix()
  aim.copy(controls.target)
  if((touring()||preset.id==='07')&&aim.y>20){
    camera.getWorldDirection(along)
    if(along.y<-.12)aim.addScaledVector(along,T.MathUtils.smootherstep(aim.y,20,50)*(aim.y-5)/(-along.y))
  }
  if(!subframe)world.tiles(aim,span,camera,quality())
  const d=night.value
  sunlight.intensity=3.05*(1-d)**2+.23
  sunlight.color.set(0xffebc2).lerp(new T.Color(0x9cb6ff),d)
  sky.intensity=1.48*(1-d)**2+.35;sky.color.set(0xe0edff).lerp(new T.Color(0x91abed),d)
  sky.groundColor.set(0xb9a892).lerp(new T.Color(0x404567),d)
  scene.fog!.color.set(0xe9e5d7).lerp(new T.Color(0x1d2b41),d)
  ;(scene.background as T.Color).copy(scene.fog!.color)
  const fog=scene.fog as T.Fog
  fog.near=dist*.96+Math.max(120,span*.38);fog.far=fog.near+Math.max(530,span*1.6)
  const area=Math.max(68,Math.min(1750,span*.82))
  sunlight.target.position.copy(aim);sunlight.position.copy(aim).addScaledVector(new T.Vector3(-.92,.81,.62),area+240)
  const sc=sunlight.shadow.camera
  Object.assign(sc,{left:-area,right:area,bottom:-area,top:area,near:.5,far:area*3.4+620})
  sc.updateProjectionMatrix()
  const texel=2*area/sunlight.shadow.mapSize.x
  sunlight.shadow.normalBias=Math.min(.38,texel*.78)
  sunlight.shadow.bias=-Math.min(.22,texel*.34)/(sc.far-sc.near)
  const samples=quality()==='fast'?0:world.pending.size?1:exportSamples||(running?1:capturing?64:quality()==='ultra'?32:8)
  renderer.shadowMap.needsUpdate=true
  if(subframe)lens.step()
  else{
    reflectMoat(renderer,camera,scene,lens.supported&&quality()==='ultra')
    lens.begin(samples,dist,Number(input('focus').value),d)
  }
  dirty=false
}
let then=performance.now()
function animate(now:number){
  const dt=Math.min(.25,(now-then)/1000);then=now
  if(preset){
    if(running){
      if(touring()&&now-lastActivity>2500&&!dialog.open&&!document.querySelector('.panel:not([hidden])')){
        el('viewer').classList.add('cinema')
      }
      const next=time+dt*rate
      if(touring()&&next>=47.999){changeTime(47.999);play()}
      else changeTime(next%48)
    }
    if(dirty)render()
    else if(!lens.complete)lens.step()
    if(capturing)el('toast').textContent=world.pending.size?'Loading scenery…':'Rendering still · '+Math.round(100*lens.progress)+'%'
    if(lens.complete&&!running&&!world.pending.size&&canvas.dataset.settled!=='yes'){
      canvas.dataset.settled='yes'
      if(capturing)savePhoto()
    }
  }
  requestAnimationFrame(animate)
}
requestAnimationFrame(animate)
function closePanels(){
  document.querySelectorAll<HTMLElement>('.panel').forEach(p=>p.hidden=true)
  document.querySelectorAll('[aria-expanded]').forEach(b=>b.setAttribute('aria-expanded','false'))
}
for(const btn of document.querySelectorAll<HTMLButtonElement>('[aria-controls]')){
  btn.onclick=()=>{
    const panel=el(btn.getAttribute('aria-controls')!),show=panel.hidden
    closePanels();panel.hidden=!show;btn.setAttribute('aria-expanded',String(show))
  }
}
const dialog=el('info') as HTMLDialogElement
el('about').onclick=el('sources').onclick=()=>{
  closePanels()
  dialog.showModal()
  dialog.scrollTop=0
}
document.querySelectorAll<HTMLButtonElement>('[data-close]').forEach(b=>b.onclick=()=>{dialog.close();closePanels()})
canvas.addEventListener('pointerdown',closePanels)
el('full').onclick=async()=>{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}
el('reset').onclick=()=>touring()?startTour():select(mode)
function zoom(value:number){
  manual()
  camera.position.sub(controls.target).multiplyScalar(value).add(controls.target)
  controls.update();invalidate()
}
el('closer').onclick=()=>zoom(.76)
el('farther').onclick=()=>zoom(1/.76)
function play(){
  if(capturing)endPhoto()
  reveal()
  if(touring()&&!running&&time>=47.999)changeTime(0)
  running=!running;then=performance.now();invalidate()
  el('play').innerHTML=icon(running?'pause':'play');el('play').setAttribute('aria-label',running?'Pause':'Play')
}
el('play').onclick=play
window.addEventListener('keydown',e=>{
  if(e.key==='Escape')closePanels()
  if(dialog.open||!preset||e.target instanceof HTMLInputElement||e.target instanceof HTMLSelectElement)return
  if(e.code==='Space'&&!(e.target instanceof HTMLButtonElement)){e.preventDefault();play()}
  if(e.key==='r')el('reset').click()
})
input('time').oninput=e=>changeTime(Number((e.target as HTMLInputElement).value))
el('speed').onclick=()=>{
  const rates=[1,1.5,2,.25,.5]
  rate=rates[(rates.indexOf(rate)+1)%rates.length]
  el('speed').textContent=rate+'×'
}
for(const label of ['Day','Dusk','Night','Auto']){
  const b=document.createElement('button'),v=label.toLowerCase(),sym=icon(v==='day'?'sun':v)
  b.innerHTML=sym+label;b.classList.toggle('active',v===day)
  b.onclick=()=>applyLight(v)
  el('times').append(b)
}
for(const id of ['bulbs','flight']){
  const e=input(id);fill(e)
  e.oninput=()=>{
    const value=Number(e.value);fill(e)
    if(id==='bulbs'){brightness=value;el('bulbValue').textContent=Math.round(value*100)+'%'}
    else{flight=value;el('flightValue').textContent=value+'×'}
    invalidate()
  }
}
input('shadows').onchange=()=>{sunlight.castShadow=input('shadows').checked;invalidate()}
profile.onchange=resize
input('focus').oninput=()=>{
  fill(input('focus'));el('blurValue').textContent=Math.round(+input('focus').value*100)+'%';invalidate()
}
function endPhoto(){
  capturing=false;el('toast').hidden=true;resize()
}
function savePhoto(){
  const name='Wiescheid-'+mode+'-'+day+'.png'
  canvas.toBlob(blob=>{
    if(!blob){el('toast').textContent='Could not save this view';el('toast').hidden=false;return}
    const link=document.createElement('a')
    link.href=URL.createObjectURL(blob);link.download=name;link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),30000)
  })
  endPhoto()
}
el('still').onclick=()=>{
  if(running)play()
  closePanels();capturing=true;el('toast').hidden=false;resize()
}
window.addEventListener('keydown',e=>{if(capturing&&e.key==='Escape')endPhoto()})
type Status={phase:string,revision:string,updated?:number}
let updating=false,latest:Status|undefined
function syncMessage(text:string,phase=''){
  el('sync').textContent=text;el('sync').parentElement!.className='paper status '+phase
  el('loadText').textContent=phase==='fail'?text:'Preparing the landscape…'
}
async function refresh(status:Status){
  latest=status
  if(updating)return
  updating=true
  try{
    if(status.phase==='error'&&(!status.revision||world.manifest)){syncMessage('Sync failed','fail');return}
    if(!status.revision){syncMessage('Exporting…','busy');return}
    if(world.manifest?.revision!==status.revision){
      syncMessage('Updating…','busy')
      const r=await fetch('/scene/manifest.json',{cache:'no-store'})
      if(!r.ok)throw Error('Preview unavailable')
      const m:Manifest=await r.json()
      const free=orbit
      await world.refresh(m)
      el('choices').replaceChildren()
      for(const c of world.cameras){
        const b=document.createElement('button')
        b.dataset.id=c.id
        const n=document.createElement('span');n.textContent=c.id;b.append(n,document.createTextNode(c.name))
        b.onclick=()=>select(c.id)
        el('choices').append(b)
      }
      if(touring()){invalidate()}
      else if(!free||!world.cameras.some(c=>c.id===mode))select(mode)
      else{
        preset=world.cameras.find(c=>c.id===mode)!
        world.update(time,day,brightness,flight)
        if(preset.target)previous.copy(world.actors.get(preset.target)!.position)
        el('name').textContent=preset.name
        el('choices').querySelector('[data-id="'+mode+'"]')?.classList.add('active')
      }
      if(launchTour){launchTour=false;startTour()}
      changeTime(time);render()
      el('loading').hidden=true
      canvas.dataset.revision=m.revision
      canvas.dataset.changed=JSON.stringify(world.root.userData.changed)
    }
    const ready=status.phase==='ready'
    syncMessage(ready?(import.meta.env.DEV?'Blender synced':'Wiescheid 3D'):'Exporting…',ready?'':'busy')
    el('sync').title='Exported '+new Date(status.updated||world.manifest.updated).toLocaleTimeString()
  }catch(e){console.error(e);syncMessage('Sync failed','fail')}
  finally{updating=false;if(latest&&latest!==status&&(latest.revision!==status.revision||latest.phase!==status.phase))void refresh(latest)}
}
if(import.meta.hot){
  import.meta.hot.on('village:sync',refresh)
  const poll=async()=>{
    try{const r=await fetch('/scene/status',{cache:'no-store'});await refresh(await r.json())}
    catch{syncMessage('Sync offline','fail')}
  }
  void poll();setInterval(poll,2300)
}else void refresh({phase:'ready',revision:'release'})

// The local recorder advances by frame number, independent of browser timing.
// Wait for streaming before accumulating exposures and reading the canvas.
if(import.meta.env.DEV&&params.has('recordTour')){
  Object.assign(window,{async renderTourFrame(t:number,samples:number,fps:number){
    if(!touring())startTour()
    if(running)play()
    // Sample a half-frame shutter. Move both the camera and actors so the
    // tracked subject stays sharp while fast foreground detail softens.
    const exposure=(i:number)=>Math.max(0,t+((i+.5)/samples-.5)*.5/fps)
    changeTime(exposure(0))
    for(;;){
      render(samples)
      if(!world.pending.size)break
      await new Promise(resolve=>setTimeout(resolve,12))
    }
    for(let i=1;!lens.complete;i++){
      time=exposure(i)
      render(samples,true)
    }
    return canvas.toDataURL('image/jpeg',.965).split(',')[1]
  }})
}
