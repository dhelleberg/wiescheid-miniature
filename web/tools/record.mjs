import {chromium} from 'playwright-core'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {writeFile,mkdir} from 'node:fs/promises'
import {performance} from 'node:perf_hooks'

const preview=process.argv.includes('--preview')
const fps=48,total=48*fps
const width=preview?640:1920,height=width*9/16
const browser=await chromium.launch({channel:'chrome',headless:true})
const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1})
const errors=[]
page.on('pageerror',e=>errors.push(e.message))
page.on('console',e=>{if(e.type()==='error')errors.push(e.text())})
let pipe
try{
  await page.goto('http://127.0.0.1:5196/?recordTour')
  await page.waitForSelector('canvas[data-revision]',{timeout:60000})
  const revision=await page.locator('canvas').getAttribute('data-revision')
  await page.locator('#tune').click()
  await page.locator('#profile').selectOption('ultra')
  await page.keyboard.press('Escape')
  const start=performance.now()
  await mkdir('.work/flight',{recursive:true})
  let exit
  if(!preview){
    pipe=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','-',
      '-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:v','libx264','-preset','fast','-crf','16','-movflags','+faststart','-metadata','title=Wiescheid · Panoramaflug','.work/flight/tour.mp4'],{stdio:['pipe','ignore','inherit']})
    exit=once(pipe,'exit')
  }
  for(let f=0;f<total;f+=preview?fps:1){
    const base64=await page.evaluate(async({t,samples,revision,fps})=>{
      if(document.querySelector('canvas').dataset.revision!==revision)throw Error('Scene changed during recording')
      return await window.renderTourFrame(t,samples,fps)
    },{t:f/fps,samples:preview?3:5,revision,fps})
    if(errors.length)throw Error(errors[0])
    const data=Buffer.from(base64,'base64')
    if(preview)await writeFile('.work/flight/shot'+String(f/fps).padStart(2,'0')+'.jpg',data)
    else if(!pipe.stdin.write(data))await once(pipe.stdin,'drain')
    if(f%48===0)console.log(f,total,Math.round((performance.now()-start)/100)/10,'s')
  }
  if(pipe){
    pipe.stdin.end()
    const [code]=await exit
    if(code!==0)throw Error('Encoder failed '+code)
  }
  console.log('Finished',revision)
}finally{
  if(pipe?.exitCode===null)pipe.kill()
  await browser.close()
}
