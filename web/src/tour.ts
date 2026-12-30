import {MathUtils,Vector3,PerspectiveCamera} from 'three'
import {night,festive,type World} from './world'

export const tourId='tour'
const {degToRad,radToDeg,smootherstep}=MathUtils
const house=new Vector3(137,6,-8)
const castle=new Vector3(-395,5,-784)

// Seconds, distance from subject, bearing from south, elevation, horizontal field of view.
// Keep orientation separate from position, so a change of subject can't roll the horizon.
const keys=[
  [0,88,49,32,43],
  [3,124,68,39,46],
  [6,211,91,48,50],
  [8.8,246,117,53,51],
  [11.5,111,143,39,47],
  [13.8,58,154,24,43],
  [16,55,139,19,43],
  [18.2,90,105,34,48],
  [20.8,370,60,54,55],
  [23.5,476,29,53,55],
  [26,305,5,45,51],
  [28.8,124,-13,23,47],
  [31.3,101,-4,16,46],
  [33.7,135,22,32,49],
  [36.5,226,49,49,51],
  [38.5,176,53,53,46],
  [41.3,72,48,46,37],
  [44,63,12,39,35],
  [46,78,-30,29,39],
  [48,114,-65,22,44]
]
// Shape-preserving Hermite interpolation keeps velocity continuous and avoids
// overshooting the close-up distances on either side of the long crossing.
export function rig(t:number){
  let i=0
  while(i<keys.length-2&&t>keys[i+1][0])i++
  const a=keys[i],b=keys[i+1],h=b[0]-a[0],u=(t-a[0])/h
  return [1,2,3,4].map(k=>{
    const slope=(j:number)=>(keys[j+1][k]-keys[j][k])/(keys[j+1][0]-keys[j][0])
    function tangent(j:number){
      if(j===0)return slope(0)
      if(j===keys.length-1)return slope(j-1)
      const l=slope(j-1),r=slope(j)
      return l*r>0?2*l*r/(l+r):0
    }
    return a[k]+(b[k]-a[k])*u*u*(3-2*u)+h*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))
  })
}

// Integrate a smooth velocity ramp. All actors share the same Blender playhead.
function ramp(t:number,start:number){
  const u=MathUtils.clamp((t-start)/6,0,1)
  return 6*u**3*(1-u/2)+Math.max(0,t-start-6)
}
export const sceneTime=(t:number)=>(44.65+.52*t+.135*(ramp(t,5)-ramp(t,30))+.27*ramp(t,39))%48
export const chapter=(t:number)=>t<8?'Regionalbahn':t<21?'Weihnachtshaus':t<37?'Haus Graven':'Platzrunde'
export function tourLight(t:number,brightness:number){
  night.value=smootherstep(t,5,14)*(1-smootherstep(t,30,39))
  festive.value=smootherstep(night.value,.32,.6)*brightness
}
export function frameTour(t:number,world:World,camera:PerspectiveCamera,focus:Vector3){
  const tracked=(id:string)=>world.actors.get(world.cameras.find(c=>c.id===id)!.target!)!.position
  const [radius,bearing,elevation,width]=rig(t)
  const az=degToRad(bearing),el=degToRad(elevation)
  focus.copy(tracked('08')).lerp(house,smootherstep(t,4.6,12.3))
    .lerp(castle,smootherstep(t,18.3,28.2))
    .lerp(tracked('07'),smootherstep(t,34,39.6))
  camera.position.set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el))
    .multiplyScalar(radius).add(focus)
  camera.fov=radToDeg(2*Math.atan(Math.tan(degToRad(width)/2)/Math.min(1.78,camera.aspect)))
  camera.lookAt(focus)
}
