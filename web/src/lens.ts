import * as T from 'three'
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js'

const vertexShader=`
varying vec2 coord;
void main(){
  coord=uv;
  gl_Position=vec4(position.xy,0.,1.);
}`

// Reconstruct view-space positions from the depth buffer. Rotating the sample
// spiral between lens exposures fills in contact shading without a normal pass.
const gather=`
varying vec2 coord;
uniform sampler2D hdr,depthMap;
uniform vec2 pixel,extent,clipRange;
uniform float angle,weight,previewBlur,focusDepth;
vec3 positionAt(vec2 uv){
  float d=texture2D(depthMap,uv).r;
  float z=clipRange.x/(1.-d*(1.-clipRange.x/clipRange.y));
  return vec3((2.*uv-1.)*extent,-1.)*z;
}
void main(){
  vec3 p=positionAt(coord);
  vec3 n=normalize(cross(dFdx(p),dFdy(p))+vec3(0.,0.,1.e-12));
  float worldPixel=-p.z*2.*extent.y*pixel.y;
  float radius=clamp(35.*worldPixel,.2,4.5);
  float size=clamp(radius/worldPixel,4.,48.);
  float a=angle+6.283185*fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  vec2 dir=vec2(cos(a),sin(a));
  float occlusion=0.;
  for(int j=0;j<12;j++){
    float s=(float(j)+.7)/12.;
    vec2 sampleUV=coord+dir*pixel*(1.5+size*s*s);
    vec3 v=positionAt(sampleUV)-p;
    float dist=max(.00001,length(v));
    occlusion+=max(0.,dot(n,v)/dist-.10)*(1.-smoothstep(.0,radius*1.6,dist));
    dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
  }
  vec3 color=texture2D(hdr,coord).rgb;
  // While moving, approximate the lens with a depth-aware disk. Reject
  // foreground taps on distant pixels to protect the glider's silhouette.
  if(previewBlur>0.){
    float coc=clamp(abs(1.+focusDepth/p.z)*previewBlur,0.,.012);
    vec2 tap=vec2(1.,0.);
    float mass=1.;
    if(coc>pixel.y*.4){
      for(int j=0;j<12;j++){
        vec2 uv=coord+tap*pixel/pixel.y*coc*sqrt((float(j)+.5)/12.);
        float dz=positionAt(uv).z-p.z;
        float gain=1.-smoothstep(.0,-p.z*.14,dz);
        color+=texture2D(hdr,uv).rgb*gain;
        mass+=gain;
        tap=mat2(-.73737,.67549,-.67549,-.73737)*tap;
      }
      color/=mass;
    }
  }
  gl_FragColor=vec4(color*max(.48,1.-occlusion*.155),weight);
}`

const develop=`
varying vec2 coord;
uniform sampler2D history;
uniform float dusk;
uniform vec2 pixel;
vec3 glow(float level){
  level+=max(0.,log2(1./(840.*pixel.y)));
  vec2 u=exp2(level)*pixel*.56;
  vec3 c=textureLod(history,coord+u,level).rgb+textureLod(history,coord-u,level).rgb
        +textureLod(history,coord+vec2(-u.x,u.y),level).rgb+textureLod(history,coord+vec2(u.x,-u.y),level).rgb;
  return max(c*.25-mix(.78,.087,dusk),vec3(0.));
}
void main(){
  vec3 color=textureLod(history,coord,0.).rgb;
  vec3 bloom=.31*glow(1.)+.26*glow(2.)+.2*glow(3.)+.15*glow(4.)+.08*glow(5.);
  color+=bloom*(.085+.32*dusk);
  float y=dot(color,vec3(.2126,.7152,.0722));
  color=mix(vec3(y),color,1.04);
  color=max(vec3(0.),color*mix(1.11,1.27,dusk));
  color*=mix(vec3(.94,.99,1.07),vec3(1.035,1.,.945),smoothstep(.0,.45,y));
  // Smooth shoulder with a linear midrange. Preserve the white sailplane's markings.
  vec3 bright=max(color-.56,vec3(0.));
  color=min(color,vec3(.56))+.44*(1.-exp(-bright/.44));
  vec2 r=coord-.5;
  color*=1.-.22*dot(r,r);
  gl_FragColor=vec4(color,1.);
  #include <colorspace_fragment>
}`
function halton(i:number,base:number){
  let x=0,f=1
  while(i>0){f/=base;x+=f*(i%base);i=Math.floor(i/base)}
  return x
}
export class Lens{
  private shot=new T.PerspectiveCamera()
  private pixel={value:new T.Vector2()}
  private extent={value:new T.Vector2()}
  private clipRange={value:new T.Vector2()}
  private angle={value:0}
  private previewBlur={value:0}
  private focusDepth={value:1}
  private weight={value:1}
  private dusk={value:0}
  private raw=new T.WebGLRenderTarget(1,1,{
    type:T.HalfFloatType,depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)
  })
  private film=new T.WebGLRenderTarget(1,1,{
    type:T.HalfFloatType,depthBuffer:false,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter
  })
  private blend=new FullScreenQuad(new T.ShaderMaterial({
    uniforms:{previewBlur:this.previewBlur,focusDepth:this.focusDepth,pixel:this.pixel,extent:this.extent,clipRange:this.clipRange,angle:this.angle,weight:this.weight,
      hdr:{value:this.raw.texture},depthMap:{value:this.raw.depthTexture}},
    vertexShader,fragmentShader:gather,transparent:true,depthWrite:false,depthTest:false
  }))
  private print=new FullScreenQuad(new T.ShaderMaterial({
    uniforms:{pixel:this.pixel,history:{value:this.film.texture},dusk:this.dusk},
    vertexShader,fragmentShader:develop,depthWrite:false,depthTest:false
  }))
  private sunPos=new T.Vector3()
  private count=0
  private samples=1
  private focus=1
  private aperture=0
  readonly supported:boolean
  constructor(private renderer:T.WebGLRenderer,private scene:T.Scene,private camera:T.PerspectiveCamera,private sun:T.DirectionalLight){
    this.supported=renderer.extensions.has('EXT_color_buffer_float')
  }
  get complete(){return this.count>=this.samples}
  get progress(){return this.count/this.samples}
  begin(samples:number,focus:number,aperture:number,dusk:number){
    this.sunPos.copy(this.sun.position)
    this.count=0;this.samples=this.supported?samples:0
    this.focusDepth.value=focus;this.previewBlur.value=samples===1?aperture*.006:0
    this.focus=focus;this.aperture=aperture;this.dusk.value=dusk
    this.renderer.shadowMap.needsUpdate=true
    if(!this.samples){
      this.raw.setSize(1,1);this.film.setSize(1,1)
      this.renderer.render(this.scene,this.camera)
    }else this.step()
  }
  step(){
    const {renderer,raw,shot,film,count:i}=this
    const w=renderer.domElement.width,h=renderer.domElement.height
    raw.setSize(w,h);film.setSize(w,h)
    shot.copy(this.camera)
    const m=shot.projectionMatrix.elements
    this.pixel.value.set(1/w,1/h);this.extent.value.set(1/m[0],1/m[5])
    this.clipRange.value.set(shot.near,shot.far)
    if(i>0){
      // Move the entrance pupil and shift the sensor so the focus plane stays fixed.
      const r=.012*this.aperture*this.focus*Math.sqrt(halton(i,5))/m[5]
      const theta=2*Math.PI*halton(i,7)
      const x=r*Math.cos(theta),y=r*Math.sin(theta)
      shot.translateX(x);shot.translateY(y)
      m[8]-=m[0]*x/this.focus+(halton(i,2)-.5)*2/w
      m[9]-=m[5]*y/this.focus+(halton(i,3)-.5)*2/h
      shot.projectionMatrixInverse.copy(shot.projectionMatrix).invert()
    }
    this.angle.value=i*2.39996;this.weight.value=1/(i+1)
    if(i>0&&this.samples>=32&&this.sun.castShadow){
      // Integrate an area light over the exposures for contact-hardening shadows.
      const offset=this.sunPos.distanceTo(this.sun.target.position)*.013*Math.sqrt(halton(i,11))
      const a=halton(i,13)*Math.PI*2
      this.sun.position.copy(this.sunPos)
      this.sun.position.x+=Math.cos(a)*offset
      this.sun.position.z+=Math.sin(a)*offset
      renderer.shadowMap.needsUpdate=true
    }
    renderer.setRenderTarget(raw)
    renderer.render(this.scene,shot)
    renderer.setRenderTarget(film)
    renderer.autoClear=false
    this.blend.render(renderer)
    renderer.autoClear=true
    renderer.setRenderTarget(null)
    this.print.render(renderer)
    this.sun.position.copy(this.sunPos)
    this.count++
  }
}
