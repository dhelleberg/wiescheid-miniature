import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {chromium} from 'playwright-core'
const browser=await chromium.launch({channel:'chrome',headless:true})
const page=await browser.newPage({viewport:{width:1360,height:840},deviceScaleFactor:1})
const prefix=process.argv[2]||'ref'
page.on('pageerror',e=>{console.log('ERROR',e.message);process.exitCode=1})
page.on('console',e=>{if(e.type()==='error')process.exitCode=1;if(['warning','error'].includes(e.type()))console.log(e.type(),e.text().slice(-1100))})
const shot=async n=>{
  await page.waitForTimeout(1000)
  if(prefix!=='ref')await page.waitForFunction(()=>document.querySelector('canvas').dataset.settled==='yes',null,{timeout:60000})
  await page.screenshot({path:'.work/'+prefix+n+'.png',timeout:45000})
  console.log('captured',n)
}
async function bench(){
  await page.locator('#play').click()
  const data=await page.evaluate(()=>new Promise(resolve=>{
    let frames=[],start=performance.now(),prev=start
    function sample(t){
      if(t-start>400)frames.push(t-prev)
      prev=t
      if(t-start>3650)return resolve(frames)
      requestAnimationFrame(sample)
    }
    requestAnimationFrame(sample)
  }))
  console.log('RAF samples',data.length,'fps',Math.round(data.length*1000/data.reduce((s,n)=>s+n,0)))
  await page.locator('#play').click()
  await page.locator('#time').evaluate(e=>{e.value='2.375';e.dispatchEvent(new Event('input'))})
}
async function cam(id){
  await page.locator('#view').click()
  await page.locator('[data-id="'+id+'"]').click()
}
async function lighting(n){
  await page.locator('#light').click()
  await page.locator('#times').getByText(n,{exact:true}).click()
  await page.keyboard.press('Escape')
}
try{
await page.goto('http://127.0.0.1:5196/')
await page.waitForSelector('canvas[data-revision]',{timeout:50000})
await shot('day')
await bench()
if(prefix==='ref')await shot('still')
else{
 await page.locator('#tune').click()
 await page.locator('#profile').selectOption('fast')
 await page.keyboard.press('Escape')
 await bench()
 await page.locator('#tune').click()
 await page.locator('#profile').selectOption('ultra')
 await page.keyboard.press('Escape')
}
await cam('02');await shot('town')
await cam('05');await shot('castle')
await lighting('Night');await shot('moat')
await cam('15');await shot('reflection')
await cam('16');await shot('lights')
if(prefix!=='ref'){
  await page.locator('#tune').click()
  const download=page.waitForEvent('download',{timeout:90000})
  const start=Date.now()
  await page.locator('#still').click()
  const file='.work/'+prefix+'photo.png'
  await (await download).saveAs(file)
  const png=await readFile(file)
  const w=png.readUInt32BE(16),h=png.readUInt32BE(20)
  console.log('Still',w,h,Date.now()-start,'ms')
  assert(Math.abs(h-2160)<=1&&Math.abs(w/h-1360/840)<.001)
  await page.waitForFunction(()=>document.querySelector('canvas').width===1360)
}
await cam('18');await shot('sleigh')
await cam('20');await lighting('Dusk');await shot('wide')
}catch(e){console.error(e);await page.screenshot({path:'.work/quality-error.png'});process.exitCode=1}
finally{await browser.close()}
