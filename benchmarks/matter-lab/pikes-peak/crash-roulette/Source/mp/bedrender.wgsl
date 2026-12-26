// Each 2.5 mm column adds grain and clast residual to the swept road
// geometry. Its pore and transfer channels come from the active wheel bed.
@group(0) @binding(60) var columnMap:texture_2d<f32>;
@group(0) @binding(61) var<uniform> windowBed:vec4i;
@group(0) @binding(62) var writeColumns:texture_storage_2d<rgba16float,write>;
@group(0) @binding(63) var wheelLedger:texture_2d<f32>;
@group(0) @binding(64) var<storage,read> columnTiles:array<vec2i>;
const tilePitch=vec2i(160,100);
const fieldSize=vec2f(2560.,3200.);
fn bedDice(p:vec2i)->vec4f{
 var q=u32(p.x)*0x9e3779b9u+u32(p.y)*0x85ebca77u;
 q=(q^(q>>16u))*0x7feb352du;q=(q^(q>>15u))*0x846ca68bu;
 return unpack4x8unorm(q^(q>>16u));
}
fn strata(q:vec2i,s:i32)->f32{
 let cell=(q+vec2i(40000*s))/s-vec2i(40000);
 var f=vec2f(q-cell*s)/f32(s);
 f=f*f*(3.-2.*f);
 let a=bedDice(cell).x;let b=bedDice(cell+vec2i(1,0)).x;
 let c=bedDice(cell+vec2i(0,1)).x;let d=bedDice(cell+vec2i(1)).x;
 return mix(mix(a,b,f.x),mix(c,d,f.x),f.y)-.5;
}
fn columnLoad(local:vec2f)->vec4f{
 let uv=(local*vec2f(.1,.03)+vec2f(4.5,2.5))/vec2f(264.,100.);
 return textureSampleLevel(wheelLedger,clampSam,uv,0.);
}
// A deformed, oriented clast has a single shift across its whole footprint.
// Its former seat remains as a hollow after the displaced stone leaves it.
fn clast(p:vec2f,tilt:vec2f)->f32{
 let a=abs(p);
 let e=max(max(a.x,a.y),max(abs(.72*p.x+.8*p.y),abs(.75*p.x-.59*p.y)));
 return max(0.,min(min(1.+dot(p,tilt),2.6*(1.-e)),1.28-.68*e));
}
fn bedChips(q:vec2i,l:vec2f,size:i32,radii:vec2f)->vec3f{
 let k=(q+vec2i(40000*size))/size-vec2i(40000);
 let side=select(vec2i(-1),vec2i(1),q-k*size>=vec2i(size/2));
 var h=0.;var pit=0.;var color=0.;
 for(var j=0;j<4;j++){
  let id=k+side*vec2i(j&1,j>>1u);
  let hash=bedDice(id+vec2i(31*size,87*size));
  let center=(.22+.56*hash.xy)*f32(size);
  let pos=vec2f(q-id*size)-center;
  let a=bedDice(id+vec2i(size*42,7));
  let r=radii.x+radii.y*hash.z;
  if(abs(pos.y)>1.22*r||a.z>.845){continue;}
  let dep=columnLoad(l-pos);
  let movable=r<7.9&&a.x>select(.18,.53,size==32);
  let shift=select(0.,(dep.z*255.-128.)/127.*min(.29*f32(size),16.),movable);
  let axis=normalize(a.yw-vec2f(.5));
  let axes=mat2x2f(axis,vec2f(-axis.y,axis.x));
  let s=vec2f(r,r*(.52+.4*a.y));
  let h0=r*(.43+.54*a.w);
  let tilt=(bedDice(id+vec2i(3,5)*size).xy-.5)*vec2f(.42,.38);
  pit=max(pit,.34*h0*clast(pos*axes/s,tilt));
  let hh=h0*clast((pos-vec2f(shift,0.))*axes/s,tilt);
  if(hh>h){h=hh;color=.37+.62*hash.w;}
 }
 return vec3f(h,color,pit);
}
@compute @workgroup_size(8,4) fn fillColumns(@builtin(global_invocation_id) id:vec3u){
 let q=columnTiles[id.z]*tilePitch+vec2i(id.xy);
 let local=vec2f(q-windowBed.xy*tilePitch);
 let load=columnLoad(local);
 let chip=bedDice(q);
 let dust=chip.x+chip.y-1.;
 let shelf=strata(q,49);let pockets=strata(q,13);let chunks=strata(q,4);
 let kind=windowBed.z;
 let loose=sat(.57+.56*shelf+.4*pockets+.13*chunks+dust*.095);
 let c0=sat(select(select(.58,.21,kind==3),.47,kind==1)-.28*pockets-.11*shelf-.074*dust);
 let c=mix(c0,1.,load.r)*(1.-.62*load.a);
 let textureLoss=sat(.38*load.r+.72*load.g);
 var h=0.;var grain=0.;
 if(kind==1){
  let large=bedChips(q,local,32,vec2f(4.8,6.5));
  let medium=bedChips(q,local,14,vec2f(1.95,2.8));
  let small=bedChips(q,local,7,vec2f(.64,1.5));
  let fine=select(small,medium,medium.x>small.x);
  let rock=select(fine,large,large.x>fine.x);
  let stone=rock.x*(.94+.12*chip.z)-max(max(large.z,medium.z),small.z);
  h=(4.*shelf+6.8*pockets+2.*chunks+1.16*dust)*(.4-.26*textureLoss);
  h+=stone*(.85+.27*loose)*(1.-.61*textureLoss)+load.a*(chunks+1.5*dust);
  grain=rock.y*smoothstep(.12,.81,rock.x);
 }else{
  let bank=load.a*(2.*chunks+dust);
  let crystal=1.6*shelf+1.24*pockets+.35*chunks+.17*dust;
  let powder=12.*shelf+7.8*pockets+4.1*chunks+1.23*dust;
  h=.4*select(crystal,powder,kind==3)*(1.-.81*textureLoss)+bank;
  grain=sat(.91-.71*c+.29*chunks+.43*pockets+.13*dust+.29*load.a);
 }
 let ij=(q+vec2i(256000,320000))%vec2i(fieldSize);
 textureStore(writeColumns,ij,vec4f(h,c,grain,load.r));
}
fn mapBed(p:vec2f)->vec4f{
 return textureSampleLevel(columnMap,sm,(p+.5)/fieldSize,0.);
}
// Intersect a bilinear patch analytically. Traverse towards the surface in
// column units. Solve for the nearer root even if a thin crest is crossed
// *twice* between neighbouring lattice boundaries.
fn bedFirst(o:vec2f,flow:vec2f,top:f32)->vec3f{
 let d=sign(flow);
 let inv=1./max(abs(flow),vec2f(1.e-6));
 let start=o-flow*top;
 var k=floor(start);
 var edge=(.5+(.5-fract(start))*d)*inv;
 var t=0.;
 for(var j=0;j<100;j++){
  let h=textureGather(0,columnMap,sm,(k+1.)/fieldSize).wzxy;
  let stop=min(edge.x,edge.y);
  let y=top-t;
  let uv=start+t*flow-k;
  if(top-stop<=max(max(h.x,h.y),max(h.z,h.w))+.001){
   let g=h.yz-h.xx;let twist=h.x+h.w-h.y-h.z;
   let c=y-h.x-dot(g,uv)-uv.x*uv.y*twist;
   if(c<=0.){return vec3f(k+uv,y);}
   let b=-1.-dot(g+twist*uv.yx,flow);
   let det=b*b+4.*twist*flow.x*flow.y*c;
   if(det>=0.){
    let den=sqrt(det)-b;
    if(den>0.){
     let root=2.*c/den;
     if(t+root<=stop+.00004){return vec3f(k+uv+flow*root,y-root);}
    }
   }
  }
  t=stop;
  if(edge.x<edge.y){k.x+=d.x;edge.x+=inv.x;}
  else{k.y+=d.y;edge.y+=inv.y;}
 }
 return vec3f(o,mapBed(o).x);
}
fn bedShadeLight(hit:vec3f,l:vec3f,steps:i32)->f32{
 var shade=1.;
 for(var i=0;i<steps;i++){
  let j=f32(i);let t=.71+.73*j+.0025*j*j*j;
  let q=hit+l*t;
  shade=min(shade,smoothstep(-.09-.042*t,.09+.042*t,q.z+.09-mapBed(q.xy).x));
  if(shade<.008){break;}
 }
 return shade;
}
// The extra material pass affects only the projected near patch. The scene
// pass and the normal road variant still have ordinary early depth testing.
// Anchor sub-column pigment when the road origin rebases every 128 m.
// The matrix's second column is in cells per 128 m, so integer offsets
// cannot erase the fractional part of a 0.3 mm grain near the summit.
fn grainNoise(q:vec2f,period:vec2i)->f32{
 let p=vec2f(f32(period.y)*q.x+f32(period.x)*q.y,f32(period.y)*q.y-f32(period.x)*q.x)/51200.;
 let id=vec2i(floor(p))+period*i32(roadOrigin()/128.);
 let a=bedDice(id).x;let b=bedDice(id+vec2i(1,0)).x;
 let c=bedDice(id+vec2i(0,1)).x;let d=bedDice(id+vec2i(1)).x;
 let f=fract(p);let u=f*f*(3.-2.*f);
 return mix(mix(a,b,u.x),mix(c,d,u.x),u.y);
}
struct BedLighting{rgb:vec3f,n:vec3f,levels:vec4f,bias:f32,press:f32}
fn sampleColumns(at:vec2f,dir:vec3f,axis:vec3f,orig:vec3f,l:vec3f,foot:f32)->BedLighting{
 let kind=windowBed.z;
 let along=normalize(cross(orig,axis));
 let rise=max(.21,-dot(dir,orig));
 let flow=vec2f(dot(dir,axis),dot(dir,along))/rise;
 let top=select(select(2.4,6.3,kind==3),13.5,kind==1);
 let hit=bedFirst(at,flow,top);
 let h=hit.z;let p=hit.xy;
 let a=mapBed(p-vec2f(.69,0.)).x;let b=mapBed(p+vec2f(.69,0.)).x;
 let c=mapBed(p-vec2f(0.,.69)).x;let d=mapBed(p+vec2f(0.,.69)).x;
 let shape=vec2f(b-a,d-c)/1.38;
 let concave=a+b+c+d-4.*h;
 let pit=sat(concave*.47);let peak=sat(-concave*.46);
 let detail=1.-smoothstep(.00036,.0024,foot);
 let m=mapBed(p);let pack=m.y;let grain=m.z;
 let q=p+.53*vec2f(h,-.36*h);
 let seed=bedDice(vec2i(floor(q*10.1))+vec2i(0,4040*i32(roadOrigin())));
 let fine=grainNoise(q,vec2i(-21230,29518))-.5;
 let speck=grainNoise(q,vec2i(0,158720))-.5;
 let pigment=.92*fine+detail*(.58*speck+.46*(grainNoise(q,vec2i(-260137,361697))-.5)+.25*(seed.x-.5));
 let scar=smoothstep(.659,.892,grainNoise(vec2f(p.x*33.+13.3*grainNoise(p,vec2i(0,3584)),p.y),vec2i(0,1382)))*smoothstep(.56,.82,pack);
 let stone=smoothstep(.065,.56,grain);
 let ice=kind==2;let win=kind==3;
 let rough=select(select(.74-.23*stone,.77-.45*pack,win),(.043+.54*grain)*(1.-.49*pack),ice);
 let grainTilt=(seed.xy-.5)*(.16+.58*rough)*detail*(1.-.63*pack);
 let grad=shape*select(1.,.78-.51*pack,ice)-grainTilt;
 let normal=normalize(orig-grad.x*axis-grad.y*along);
 var shadow=1.;
 if(dot(normal,l)>.0){
  let sun=vec3f(dot(axis,l),dot(along,l),dot(orig,l));
  shadow=bedShadeLight(hit,sun,select(10,25,detail>.05));
 }
 var access=1.;
 for(var j=0;j<6;j++){
  let v=C.spiral[j].zw;
  let horizon=(mapBed(p+3.6*v).x-h)*.25;
  access-=.13*sat(horizon);
 }
 var color=vec3f(0.);
 if(kind==1){
  let sorted=grainNoise(q,vec2i(0,1894))+.31*grainNoise(q,vec2i(0,7834));
  let clay=mix(vec3f(.22,.108,.058),vec3f(.56,.389,.248),sat(sorted-.11+.31*pigment-.22*pack));
  var mineral=mix(vec3f(.134,.119,.102),vec3f(.589,.523,.442),smoothstep(.44,.92,grain));
  mineral=mix(mineral,vec3f(.36,.116,.058),.69*(1.-smoothstep(.0,.058,abs(grain-.71))));
  color=mix(clay*vec3f(.96,.84,.76),mineral,stone*.93)*(1.+.49*pigment+.24*(seed.z-.5)*detail);
  color*=1.-.36*m.w;
  color*=1.-(.32*smoothstep(.32,.79,pack)+.087*scar)*(1.-.74*stone);
 }else{
  let fresh=vec3f(.78,.858,.94)-vec3f(.46,.39,.27)*pack+.071*pigment;
  let sheet=mix(vec3f(.024,.042,.059),vec3f(.35,.46,.55),grain*.96)+.021*pigment;
  color=select(fresh,sheet*(1.-.77*pack)+vec3f(.18,.23,.26)*scar*(.46+.78*speck),ice);
 }
 color*=1.-.39*pit+.16*peak;
 let spot=pow(sat(dot(normal,normalize(l-dir))),mix(670.,18.,sqrt(rough)));
 let flash=smoothstep(.929,.995,seed.x)*smoothstep(.58,.85,seed.w)*detail;
 let spec=spot*(.08+select(.0,.47,ice)+select(.0,.21*pack,win))+flash*select(.14,.42,win);
 return BedLighting(color,normal,vec4f(access,shadow,spec,pack),-.0025*h/rise,m.w);
}
var<private> columnDepth:f32;
struct BedPixel{@location(0) rgb:vec4f,@builtin(frag_depth) depth:f32}
@fragment fn bedShade(v:V)->BedPixel{
 columnDepth=v.clip.z;
 let c=shadeWorld(v,true);
 return BedPixel(c,columnDepth);
}
@fragment fn shade(v:V)->@location(0)vec4f{return shadeWorld(v,false);}
