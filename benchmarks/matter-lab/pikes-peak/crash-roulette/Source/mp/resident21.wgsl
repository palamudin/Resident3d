// The sign bit selects the paired path. Keep the tree tier in the magnitude.
fn useResident21()->bool {return C.quality.y<0.;}

// Original spine followed by the interpolated ribbon and both crossfall
// profiles. A single binding is sufficient for subsequent render passes.
// Each item writes disjoint rows. The first 20,200 source knots stay intact.
@group(0) @binding(77) var<storage,read_write> rows21:array<RoadFrame>;
@compute @workgroup_size(64)
fn prepareRibbon21(@builtin(global_invocation_id) id:vec3u){
 let k=id.x/12u;
 if(k>=20200u){return;}
 let a=rows21[k];let b=rows21[min(20199u,k+1u)];
 let f=f32(id.x%12u)/12.;
 rows21[20200u+id.x]=RoadFrame(mix(a.pos,b.pos,f),mix(a.x,b.x,f),mix(a.n,b.n,f));
 if(id.x%12u==0u&&k>0u&&k<20198u){
  let l=rows21[k-1u];let r=rows21[k+2u];
  rows21[262600u+k]=RoadFrame(vec4f(l.pos.w,a.pos.w,b.pos.w,r.pos.w),
   vec4f(l.x.w,a.x.w,b.x.w,r.x.w),vec4f(l.n.w,a.n.w,b.n.w,r.n.w));
 }
}
// All pressure, raised banks and weather fronts are sampled from the live
// fields. Only zero-weight texture reads can be omitted.
fn ribbonVertex21(i:u32,tile:u32,x:f32,s:f32,j:u32)->V{
 let row=spine[20200u+tile*12u+j];
 let base=row.pos.xyz+x*row.x.xyz;
 let g=frontAt(base,false).g;
 let lift=roadProfile(s,x,g);
 let n=profileNormal(row.n.xyz,row.x.xyz,lift);
 let near=closeUp(s)*(1.-smoothstep(4.9,6.25,abs(x)));
 var t=0.;var h=0.;
 if(near<1.&&g!=0.){t=-tread(x,s)*g;}
 if(near>0.){h=roadLayer(vec2f(x,s),g).w;}
 let bed=mix(t,h,near);
 let p=base+vec3f(0.,-.012*abs(x)-.17*smoothstep(5.95,6.6,abs(x))+bed*edgeWeight(x)+incomingLift(base,x,s)+lift.x,0.);
 let localS=f32(tile)-24.-roadOrigin()+f32(j)/12.;
 return V(worldClip(p),p,n,vec4f(x,localS,row.x.y,1.));
}
