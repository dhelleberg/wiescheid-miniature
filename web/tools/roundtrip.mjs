import {chromium} from 'playwright-core'
import {spawn} from 'node:child_process'
import {mkdir,copyFile,stat,readFile,writeFile} from 'node:fs/promises'
import path from 'node:path'
import {setTimeout as delay} from 'node:timers/promises'
import assert from 'node:assert/strict'
import {blender,root,source,run} from './sync.mjs'
const folder=path.join(root,'.work/sandbox'),file=path.join(folder,'copy.blend')
const port='5197',url='http://127.0.0.1:'+port
const original=await stat(source)
await mkdir(folder,{recursive:true})
assert.notEqual(file,source)
await copyFile(source,file)
const dev=spawn(process.execPath,['tools/dev.mjs'],{env:{...process.env,WIESCHEID_BLEND:file,WIESCHEID_TEST:'1',PORT:port},stdio:'inherit'})
let browser
async function ready(prev,recovering=false){
  for(let i=0;i<180;i++){
    if(dev.exitCode!==null)throw Error('Test server stopped')
    const s=await fetch(url+'/scene/status').then(r=>r.json()).catch(()=>null)
    if(s?.phase==='building')recovering=false
    if(!recovering&&s?.phase==='error')throw Error('Test export failed')
    if(s?.phase==='ready'&&s.revision!==prev)return s.revision
    await delay(500)
  }
  throw Error('Timed out waiting for a new revision')
}
try{
  const baseline=await ready('')
  browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
  const page=await browser.newPage({viewport:{width:980,height:720}})
  page.on('pageerror',e=>console.error(e.message))
  await page.goto(url)
  await page.waitForSelector('canvas[data-revision="'+baseline+'"]',{timeout:60000})
  const a=await fetch(url+'/scene/manifest.json').then(r=>r.json())
  await page.locator('#time').evaluate(e=>{e.value='3.125';e.dispatchEvent(new Event('input'))})
  await page.locator('#light').click()
  await page.locator('#times').getByText('Dusk',{exact:true}).click()
  await page.keyboard.press('Escape')
  await page.mouse.move(380,310);await page.mouse.down();await page.mouse.move(433,350,{steps:5});await page.mouse.up()
  await page.evaluate(()=>window.sessionProbe='same page')
  const seen=[]
  page.on('request',req=>seen.push(req.url()))
  await run(blender,['-b','--factory-startup','--disable-autoexec','-t','5',file,'--python-exit-code','1','-P','tools/fixture.py'])
  const after=await ready(baseline)
  await page.waitForSelector('canvas[data-revision="'+after+'"]',{timeout:30000})
  const b=await fetch(url+'/scene/manifest.json').then(r=>r.json())
  const diff=Object.keys(b.assets).filter(k=>a.assets[k]!==b.assets[k])
  console.log('Changed files',diff)
  const track='motion/D-7158 • Platzrunde'
  assert(diff.includes(track))
  for(const key of ['village','texture','heights','castle','advent','trees']){
    assert.equal(a.assets[key],b.assets[key])
    assert(!seen.some(u=>u.includes(a.assets[key])))
  }
  const positions=async m=>new Float32Array(await (await fetch(url+'/scene/'+m.assets[track])).arrayBuffer())
  const dx=(await positions(b))[75*7]-(await positions(a))[75*7]
  assert(Math.abs(dx-16*Math.sin(Math.PI*75/288)**2)<.001)
  assert.equal(await page.evaluate(()=>window.sessionProbe),'same page')
  assert.equal(await page.locator('#time').inputValue(),'3.125')
  assert.equal(await page.locator('#mode').textContent(),'Dusk')
  assert.equal(await page.locator('#name').textContent(),'Platzrunde')
  console.log('Verified same tab, time, view, light and route change',dx)
  await run(blender,['-b','--factory-startup','--disable-autoexec','-t','5',file,'--python-exit-code','1','-P','tools/fixture.py','--','roof'])
  const roof=await ready(after)
  await page.waitForSelector('canvas[data-revision="'+roof+'"]',{timeout:30000})
  const c=await fetch(url+'/scene/manifest.json').then(r=>r.json())
  const changes=Object.keys(c.assets).filter(k=>c.assets[k]!==b.assets[k])
  console.log('Geometry change',changes)
  assert.deepEqual(changes,['advent'])
  assert.equal(await page.evaluate(()=>window.sessionProbe),'same page')
  assert.equal(await page.locator('#time').inputValue(),'3.125')
  assert.equal(await page.locator('#mode').textContent(),'Dusk')
  await writeFile(file,'TEST: incomplete Blender save')
  await page.waitForFunction(()=>document.querySelector('#sync').textContent==='Sync failed',null,{timeout:30000})
  assert.equal(await page.locator('canvas').getAttribute('data-revision'),roof)
  assert.equal(JSON.parse(await readFile(path.join(folder,'scene/manifest.json'))).revision,roof)
  console.log('Last working preview retained')
  await copyFile(source,file)
  const restored=await ready(roof,true)
  assert.equal(restored,baseline)
  await page.waitForSelector('canvas[data-revision="'+baseline+'"]',{timeout:30000})
  assert.equal(original.mtimeMs,(await stat(source)).mtimeMs)
  console.log('Recovery successful. Authoring file unchanged.')
}finally{
  await browser?.close()
  dev.kill('SIGTERM')
}
