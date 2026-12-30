import {readFile,copyFile,mkdir} from 'node:fs/promises'
import {store,validate} from './tools/sync.mjs'
export default {base:'./',plugins:[{name:'village-release',apply:'build',async writeBundle(options){
 const manifest=JSON.parse(await readFile(store+'/manifest.json','utf8'))
 validate(manifest)
 const dest=options.dir+'/scene'
 await mkdir(dest,{recursive:true})
 for(const file of [...Object.values(manifest.assets),'manifest.json'])await copyFile(store+'/'+file,dest+'/'+file)
}}]}
