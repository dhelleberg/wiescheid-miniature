import {chromium} from 'playwright-core'
const browser=await chromium.launch({channel:'chrome',headless:true})
const page=await browser.newPage({viewport:{width:1440,height:810},deviceScaleFactor:1})
page.on('pageerror',e=>{console.error(e.message);process.exitCode=1})
page.on('console',e=>{if(e.type()==='error'){console.error(e.text().slice(-1100));process.exitCode=1}})
try{
await page.goto('http://127.0.0.1:5196/')
await page.waitForSelector('canvas[data-revision]',{timeout:50000})
for(const id of ['01','08','09','14','04','03','07','11']){
 await page.locator('#view').click()
 await page.locator('[data-id="'+id+'"]').click()
 if(id==='07')await page.locator('#time').evaluate(e=>{e.value='18';e.dispatchEvent(new Event('input'))})
 await page.waitForFunction(()=>document.querySelector('canvas').dataset.settled==='yes',null,{timeout:60000})
 await page.screenshot({path:'.work/check-'+id+'.png'})
 console.log(id)
}
}finally{await browser.close()}
