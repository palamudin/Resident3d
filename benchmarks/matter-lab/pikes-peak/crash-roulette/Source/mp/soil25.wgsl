// Like the root nursery, the ring follows the eye in world space. Each
// workgroup owns one 2 m patch. No two patches inside an N by N dispatch
// share the same slot. Only immutable terrain samples live in this ring.
struct SoilRing25 {used:atomic<u32>,epoch:u32,table:array<u32>}
@group(0) @binding(90) var<storage,read_write> ring25:SoilRing25;
fn findPlot25(g:vec3u,v:vec3u,grid:vec3u)->Plot{
 let base=vec2i(floor(C.eye.xz*.5))+vec2i(g.xy)-vec2i(grid.xy)/2;
 let center=vec2f(base*2+1);
 let key2=vec2u(base+vec2i(1048576))%grid.xy;
 let tile=key2.x+key2.y*grid.x;
 // Each centre is odd on both axes. Zero is reserved for a fresh slot.
 let id2=base*2+1;
 let tag=(u32(id2.x)&65535u)|(u32(id2.y)<<16u);
 let reach=fieldReach();
 if(v.x+v.y==0u){
  let live=ring25.table[tile*2u]==tag;
  var altitude=0.;
  if(live){
   altitude=bitcast<f32>(ring25.table[tile*2u+1u]);
  }else{
   let b=bedAt(center);
   if(b.y<4220.&&b.span>3.42){altitude=b.y;}
  }
  tileActive=0u;
  if(altitude!=0.&&inLens(vec3f(center.x,altitude,center.y),5.,reach+5.)){
   tileActive=select(1u,2u,live);
   atomicAdd(&ranges[15u+tileActive],1u);
  }
  if(!live&&(altitude==0.||tileActive!=0u)){
   ring25.table[tile*2u]=tag;
   ring25.table[tile*2u+1u]=bitcast<u32>(altitude);
  }
 }
 workgroupBarrier();
 if(tileActive==0u){return Plot();}
 let id=base*8+vec2i(v.xy);
 let climate=vec2f(id)*.25+vec2f(.125);
 let slot=grid.x*grid.x*2u+tile*64u+8u*v.y+v.x;
 var bed=BedSample();
 if(tileActive==2u){
  bed.y=bitcast<f32>(ring25.table[slot]);
  if(bed.y==0.){return Plot();}
 }else{
  bed=bedAt(climate);
  ring25.table[slot]=select(bitcast<u32>(bed.y),0u,bed.span<5.33);
  if(bed.span<5.33){return Plot();}
 }
 let p=vec3f(climate.x,bed.y,climate.y);
 if(!inLens(p,1.25,reach)){return Plot();}
 let key=fieldHash((u32(id.x)*1836311903u)^(u32(id.y)*2971215073u));
 let u=fieldRnd(key);
