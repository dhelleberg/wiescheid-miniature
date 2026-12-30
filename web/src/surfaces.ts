import * as T from 'three'
import {water} from './moat'

export const night={value:0},festive={value:0}
const lamps={value:new T.DataTexture()},cells={value:new T.DataTexture()}
const texture=(data:Float32Array,w:number,h:number)=>{
  const t=new T.DataTexture(data,w,h,T.RGBAFormat,T.FloatType)
  t.needsUpdate=true
  return t
}

// Keep the eight strongest local light candidates per five-metre square.
// Each candidate keeps its actual 3D position, spectrum, direction and cone.
export function lightGrid(fixtures:Float32Array){
  const W=360,H=484,N=8
  const indices=new Float32Array(W*H*N),weights=new Float32Array(indices.length)
  for(let i=0;i<fixtures.length;i+=12){
    const x=(fixtures[i]+1080)/5-.5,y=(fixtures[i+2]+1600)/5-.5
    const power=fixtures[i+3],r=Math.ceil(Math.min(64,Math.sqrt(power)*.7+4)/5)
    for(let b=Math.max(0,Math.floor(y-r));b<=Math.min(H-1,y+r);b++){
      for(let a=Math.max(0,Math.floor(x-r));a<=Math.min(W-1,x+r);a++){
        const w=Math.sqrt(power)/(1+(a-x)**2+(b-y)**2)
        const start=(b*W+a)*N
        let k=start+N-1
        if(weights[k]>=w)continue
        while(k>start&&weights[k-1]<w){
          weights[k]=weights[k-1];indices[k]=indices[k-1];k--
        }
        weights[k]=w;indices[k]=1+i/12
      }
    }
  }
  cells.value.dispose();lamps.value.dispose()
  cells.value=texture(indices,W*2,H)
  lamps.value=texture(fixtures,3,fixtures.length/12)
}
const lighting=`
uniform sampler2D lightGrid, lightData;
uniform float uNight,uFestive;
varying vec3 place;
vec3 luminaires(vec3 n){
  if(uNight<.001 && uFestive<.001)return vec3(0.);
  ivec2 cell=ivec2(clamp((place.xz+vec2(1080.,1600.))*.2,vec2(0.),vec2(359.,483.)));
  cell.x*=2;
  vec3 sum=vec3(0.);
  for(int j=0;j<2;j++){
    ivec4 ids=ivec4(texelFetch(lightGrid,cell+ivec2(j,0),0))-1;
    for(int q=0;q<4;q++){
      int id=ids[q];
      if(id<0)return sum;
      vec4 source=texelFetch(lightData,ivec2(0,id),0);
      vec3 ray=source.xyz-place;
      float dist2=dot(ray,ray);
      float reach=min(54.,sqrt(source.w)*.55+3.);
      if(dist2>=reach*reach)continue;
      vec4 color=texelFetch(lightData,ivec2(1,id),0);
      vec4 dir=texelFetch(lightData,ivec2(2,id),0);
      vec3 unitRay=ray*inversesqrt(max(dist2,.001));
      float cone=color.w < -1.?1.:smoothstep(color.w,mix(color.w,1.,.75),dot(-unitRay,dir.xyz));
      float falloff=(1.-smoothstep(.26,1.,dist2/(reach*reach)))/(1.5+dist2);
      float dim=dir.w>.5?.79*uFestive:uNight*uNight;
      sum+=color.rgb*source.w*.028*falloff*dim*cone*(.07+.93*max(0.,dot(n,unitRay)));
    }
  }
  return sum;
}
float hash21(vec2 p){
 vec3 s=fract(p.xyx*vec3(.1031,.1030,.0973));
 s+=dot(s,s.yzx+33.33);
 return fract((s.x+s.y)*s.z);
}
float grain2(vec2 uv){
 vec2 a=floor(uv),t=fract(uv);t=t*t*(3.-2.*t);
 return mix(mix(hash21(a),hash21(a+vec2(1,0)),t.x),mix(hash21(a+vec2(0,1)),hash21(a+1.),t.x),t.y);
}
`
function base(shader:T.WebGLProgramParametersWithUniforms){
  Object.assign(shader.uniforms,{uNight:night,uFestive:festive,lightGrid:cells,lightData:lamps})
  shader.vertexShader='varying vec3 place;\n'+shader.vertexShader.replace('#include <project_vertex>',`
    #include <project_vertex>
    place=(modelMatrix*vec4(transformed,1.)).xyz;
  `)
  shader.fragmentShader=lighting+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 nWorld=normalize(vec3(vec4(normal,0.)*viewMatrix));
    outgoingLight+=luminaires(nWorld)*diffuseColor.rgb;
    #include <opaque_fragment>
  `)
}
export function groundPaint(map:T.Texture){
  const mat=new T.MeshLambertMaterial({map})
  mat.onBeforeCompile=shader=>{
    base(shader)
    shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
      #include <map_fragment>
      float lawn=smoothstep(.0,.065,diffuseColor.g-diffuseColor.b);
      float grain=grain2(place.xz*12.)*.55+grain2(place.xz*3.1)*.32+grain2(place.xz*.58)*.13;
      diffuseColor.rgb*=1.+(grain-.5)*mix(.19,.62,lawn);
    `)
  }
  return mat
}
export const modelPaint=new T.MeshStandardMaterial({flatShading:true,side:T.DoubleSide})
modelPaint.shadowSide=T.DoubleSide
modelPaint.onBeforeCompile=shader=>{
  base(shader)
  Object.assign(shader.uniforms,water)
  shader.fragmentShader='uniform sampler2D pondLow,pondHigh; uniform mat4 projLow,projHigh; uniform bool mirrored;\n'+shader.fragmentShader
  shader.vertexShader='attribute vec4 _paint; varying vec4 pigment; varying vec3 localP;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n pigment=_paint;localP=position;')
  shader.fragmentShader='varying vec4 pigment; varying vec3 localP;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
    int kind=int(pigment.a*255.+.5);
    vec3 paint=pigment.rgb*pigment.rgb;
    vec3 surface=normalize(cross(dFdx(localP),dFdy(localP)));
    vec3 an=abs(surface);
    vec2 uv=an.y>.78?localP.xz:vec2(an.x>an.z?localP.z:localP.x,localP.y);
    float footprint=max(length(dFdx(place)),length(dFdy(place)));
    float closeup=1.-smoothstep(.035,.38,footprint);
    float noise=grain2(uv*1.6)*.32+grain2(uv*7.7)*.28+grain2(uv*24.)*.40;
    float variation=.18;
    if(kind==4 && an.y>.22){
      vec2 side=normalize(surface.xz+vec2(.0001));
      vec2 tile=vec2(dot(localP.xz,vec2(-side.y,side.x))/.255,localP.y/.187);
      tile.x+=mod(floor(tile.y),2.)*.5;
      float wear=hash21(floor(tile));
      float shadow=smoothstep(.0,.14,fract(tile.y));
      float rib=cos(tile.x*6.28318);
      paint*=1.+closeup*((wear-.5)*.17+(shadow-1.)*.39+rib*.065);
      variation=.295;
    }
    if(kind==10){
      vec2 brick=uv*vec2(4.,12.);
      brick.x+=floor(brick.y)*.5;
      vec2 edge=abs(fract(brick)-.5);
      float grout=smoothstep(.422,.49,max(edge.y,edge.x*.93));
      paint=mix(paint,paint*(.86+.25*hash21(floor(brick)))+grout*.081,closeup);
    }
    if(kind==5)variation=.5;
    if(kind==7)paint*=.82+.36*grain2(vec2(uv.x*.7+noise*.1,uv.y*19.));
    diffuseColor.rgb=paint*(1.+variation*(noise-.5)*closeup);
    if(kind==1){
      diffuseColor.rgb=mix(vec3(.032,.068,.088)+paint*.026,paint,uNight*uNight);
      totalEmissiveRadiance+=paint*2.3*uNight*uNight;
    }
    if(kind==2)totalEmissiveRadiance+=paint*1.82*uFestive;
    if(kind==3)totalEmissiveRadiance+=paint*4.5*uNight*uNight;
  `).replace('#include <roughnessmap_fragment>',`
    #include <roughnessmap_fragment>
    roughnessFactor=kind==6?.16:kind==8?.19:kind==9?.27:kind==11?.32:.84;
  `).replace('#include <metalnessmap_fragment>',`
    #include <metalnessmap_fragment>
    metalnessFactor=kind==9?.58:kind==6?.18:.015;
  `).replace('#include <opaque_fragment>',`
    if(kind==1||kind==6||kind==8||kind==9||kind==11){
      vec3 ray=normalize(place-cameraPosition);
      vec3 N=nWorld;
      if(kind==8)N=normalize(N+.057*vec3(grain2(uv*vec2(1.,10.))-.5,0.,grain2(uv*vec2(.35,2.1))-.5));
      vec3 reflected=reflect(ray,N);
      float f=.055+.68*pow(1.-clamp(dot(N,-ray),0.,1.),4.);
      vec3 env=mix(vec3(.085,.12,.064),vec3(.56,.72,.90),smoothstep(-.05,.26,reflected.y));
      env+=vec3(.42,.29,.12)*pow(max(0.,1.-abs(reflected.y)),8.);
      env*=mix(1.,.08,uNight);
      if(kind==8 && mirrored){
        bool low=place.y < -3.;
        vec4 projected=(low?projLow:projHigh)*vec4(place,1.);
        vec2 st=.5+.5*projected.xy/projected.w;
        float ripples=grain2(place.xz*vec2(1.7,7.))-.5;
        float breeze=grain2(place.xz*vec2(.4,2.4))-.5;
        st+=vec2(.004*breeze,.012*ripples+.009*breeze);
        vec3 reflection=low?texture2D(pondLow,st).rgb:texture2D(pondHigh,st).rgb;
        outgoingLight=outgoingLight*.61+reflection*(.31+.64*f)+env*(.018+.016*ripples);
      }else outgoingLight+=env*(kind==9?.39:kind==11?.035:kind==8?.13+f:f+.072);
    }
    #include <opaque_fragment>
  `)
}
