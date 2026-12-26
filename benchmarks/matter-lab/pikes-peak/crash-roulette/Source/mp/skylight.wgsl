// The angular kernel for these 32 x 4 receivers never moves. Prepare it once.
// Store weights by incoming direction to keep each group read contiguous.
struct SkyBasis {
 direction:array<vec4f,128>,
 canopyUV:array<vec4f,128>,
 weight:array<f32,16384>,
 total:array<f32,128>
}
@group(0) @binding(70) var<storage,read_write> basisOut:SkyBasis;
@group(0) @binding(71) var<storage,read> basis:SkyBasis;
@group(0) @binding(72) var probeOut:texture_storage_2d<rgba16float,write>;
var<workgroup> incomingSky:array<vec4f,128>;
@compute @workgroup_size(128)
fn prepareSkyBasis(@builtin(local_invocation_index) k:u32){
 let az=((f32(k%32u)+.5)/32.-.5)*6.2831853;
 let row=f32(k/32u);
 let elevation=min(row,2.)*.78539816;
 let axis=vec3f(sin(az)*cos(elevation),sin(elevation),cos(az)*cos(elevation));
 var total=0.;
 for(var i=0u;i<128u;i++){
  let y=(f32(i)+.5)/128.;
  let t=2.39996323*f32(i);
  let r=sqrt(1.-y*y);
  let d=vec3f(sin(t)*r,y,cos(t)*r);
  let rough=sat(dot(vec3f(sin(az)*.98,.199,cos(az)*.98),d));
  let w=select(max(0.,dot(axis,d)),pow(rough,23.),row==3.);
  let weight=select(0.,w,w>=.0001);
  basisOut.weight[i*128u+k]=weight;
  total+=weight;
  if(i==k){
   basisOut.direction[i]=vec4f(d,1.-smoothstep(.935,.998,y));
   basisOut.canopyUV[i]=vec4f(.5+t*.15915494,.5-.46*(asin(y)-.45),smoothstep(.02,.4,y),0.);
  }
 }
 basisOut.total[k]=max(.0001,total);
}
@compute @workgroup_size(128)
fn integrateSky(@builtin(local_invocation_index) k:u32){
 let dir=basis.direction[k];
 let d=dir.xyz;
 let coord=basis.canopyUV[k];
 let forest=textureSampleLevel(canopy,sm,coord.xy,0.)*dir.w;
 let cloud=weatherSky(domeUV(cloudColumn(C.eye.xyz,d),true));
 let clear=weatherSky(domeUV(d,false)).rgb;
 let air=mix(vec3f(1.),vec3f(.50,.72,.86),smoothstep(2850.,4300.,C.eye.y)*coord.z);
 let sky=(clear*air*(1.-cloud.a)+cloud.rgb)*(1.-forest.a);
 incomingSky[k]=vec4f(sky+forest.rgb,forest.a);
 workgroupBarrier();
 var sum=vec4f(0.);
 for(var i=0u;i<128u;i++){sum+=incomingSky[i]*basis.weight[i*128u+k];}
 textureStore(probeOut,vec2i(i32(k%32u),i32(k/32u)),sum/basis.total[k]);
}
