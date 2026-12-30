import {test} from 'node:test'
import assert from 'node:assert/strict'
import {validate,safeName,hash} from './sync.mjs'
const fixture=()=>({version:1,frames:1152,fps:24,actors:[{id:'D-7158 • Platzrunde',track:'flight'}],
  assets:Object.fromEntries('village heights texture cameras turm advent trees leds castle dusk wood lights flight'.split(' ').map(k=>[k,hash(k)+'.bin']))})
test('well-formed local export',()=>validate(fixture()))
test('require all core layers and motion tracks',()=>{
  for(const k of ['flight','turm','heights','advent']){const m=fixture();delete m.assets[k];assert.throws(()=>validate(m))}
})
test('only content-addressed asset paths are served',()=>{
  const m=fixture()
  for(const k of ['../Wiescheid-Platzrunde.blend','../manifest.json','export.py','/etc/passwd','x.glb']) {
    assert(!safeName.test(k));m.assets.village=k;assert.throws(()=>validate(m))
  }
})
