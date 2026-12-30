import * as T from 'three'

// The two mapped ponds have different water levels. Render each from a
// reflected camera, clipping everything below its own waterline.
const pond=()=>({
  projection:{value:new T.Matrix4()},sampler:{value:null as T.Texture|null},
  buffer:new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType})
})
const lower=pond(),upper=pond()
export const water={
  pondLow:lower.sampler,pondHigh:upper.sampler,
  projLow:lower.projection,projHigh:upper.projection,mirrored:{value:false}
}
const reflected=new T.PerspectiveCamera()
const moat=new T.Sphere(new T.Vector3(-401,-3,-793),102)
const frustum=new T.Frustum(),vp=new T.Matrix4()
export function reflectMoat(renderer:T.WebGLRenderer,camera:T.PerspectiveCamera,scene:T.Scene,enable:boolean){
  lower.sampler.value=upper.sampler.value=null
  water.mirrored.value=false
  if(!enable||camera.position.y< -2.35||camera.position.distanceTo(moat.center)>750)return
  camera.updateMatrixWorld()
  frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
  if(!frustum.intersectsSphere(moat))return
  const w=Math.min(1920,renderer.domElement.width)
  function draw(level:number,layer:ReturnType<typeof pond>){
    reflected.copy(camera)
    reflected.position.y=2*level-camera.position.y
    reflected.up.set(0,1,0).applyQuaternion(camera.quaternion)
    reflected.up.y*=-1
    const direction=camera.getWorldDirection(new T.Vector3())
    direction.y*=-1
    reflected.lookAt(direction.add(reflected.position))
    reflected.updateMatrixWorld()
    const projection=reflected.projectionMatrix
    layer.projection.value.multiplyMatrices(projection,reflected.matrixWorldInverse)
    const plane=new T.Plane(new T.Vector3(0,1,0),-level-.015).applyMatrix4(reflected.matrixWorldInverse)
    const clip=new T.Vector4(...plane.normal.toArray(),plane.constant)
    const corner=new T.Vector4(Math.sign(clip.x),Math.sign(clip.y),1,1).applyMatrix4(reflected.projectionMatrixInverse)
    clip.multiplyScalar(2/clip.dot(corner))
    const e=projection.elements
    e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1;e[14]=clip.w
    reflected.projectionMatrixInverse.copy(projection).invert()
    layer.buffer.setSize(w,Math.max(1,Math.min(1920,Math.round(w/camera.aspect))))
    renderer.setRenderTarget(layer.buffer)
    renderer.render(scene,reflected)
  }
  draw(-3.72,lower);draw(-2.37,upper)
  renderer.setRenderTarget(null)
  lower.sampler.value=lower.buffer.texture;upper.sampler.value=upper.buffer.texture
  water.mirrored.value=true
}
