// One advected point describes a compact support in space. In scaled
// coordinates the signed distance is length(q)-1. Project the whole chord
// analytically, even when the eye or the opaque scene cuts through it.
struct FieldKnot { o:vec4f, shape:vec4f, bounds:vec4f, life:vec4f, motion:vec4f }
@group(0) @binding(65) var<storage,read> knots:array<FieldKnot>;
@group(0) @binding(66) var moments:texture_2d<f32>;
@group(0) @binding(67) var<storage,read> runs:array<vec4f>;
@group(0) @binding(68) var curls:texture_3d<f32>;
// Project the visible cloud once toward the sun. Each texel accumulates
// optical depth and two height moments along the light. Height is local to
// the car to preserve precision. This texture can light any number of grains.
@group(0) @binding(69) var airSun:texture_2d<f32>;
fn shadeUV(delta:vec3f)->vec2f{
 let right=normalize(vec3f(C.sun.z,0.,-C.sun.x));
 let top=cross(C.sun.xyz,right);
 return vec2f(dot(delta,right),dot(delta,top))/vec2f(112.,80.)+.5;
}
struct SunQuad {
 @builtin(position) clip:vec4f,
 @location(0) xy:vec2f,
 @location(1) @interpolate(flat) profile:vec4f
}
@vertex fn tauVS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->SunQuad{
 let a=knots[i];
 let origin=(C.eye.xyz-C.body.xyz)+a.o.xyz;
 let r=max(.185,a.o.w);
 let ry=max(.145,a.shape.x);
 let sy=C.sun.y;
 let height=sqrt(ry*ry*(1.-sy*sy)+r*r*sy*sy);
 let t=r*ry/height;
 let q=rectCorner(vec4f(-1.,-1.,1.,1.),v);
 let uv=shadeUV(origin)+q*vec2f(r,height)/vec2f(112.,80.);
 let slope=ry*ry*sqrt(1.-sy*sy)/height;
 return SunQuad(plateClip(uv),q,vec4f(origin.y,slope,sy*t,t*a.shape.y*1.06667));
}
@fragment fn tauFS(v:SunQuad)->@location(0) vec4f{
 let k=max(0.,1.-dot(v.xy,v.xy));
 let h=v.profile.x+v.xy.y*v.profile.y;
 let width=v.profile.z;
 let depth=k*k*sqrt(k)*v.profile.w;
 return depth*vec4f(1.,h,h*h+width*width*k/7.,0.);
}
fn lightPath(p:vec3f)->f32{
 let uv=shadeUV(p);
 let m=textureSampleLevel(airSun,clampSam,uv,0.).xyz;
 let inv=1./max(.0001,m.x);
 let height=m.y*inv;
 let variance=max(.012,m.z*inv-height*height);
 let x=(height-p.y)*inverseSqrt(variance+.023);
 let fraction=smoothstep(-1.75,1.75,x);
 let edge=max(abs(uv.x-.5),abs(uv.y-.5));
 return m.x*fraction*(1.-smoothstep(.451,.499,edge));
}
struct FieldOut {
 @builtin(position) pos:vec4f,
 @location(0) uv:vec2f,
 @location(1) @interpolate(flat) centre:vec4f,
 @location(2) @interpolate(flat) scales:vec4f,
 @location(3) @interpolate(flat) tint:vec4f,
}
fn rectCorner(r:vec4f,i:u32)->vec2f{
 return mix(r.xy,r.zw,vec2f(f32(i&1u),f32(i>>1u)));
}
fn plateClip(uv:vec2f)->vec4f{
 return vec4f(uv*vec2f(2.,-2.)+vec2f(-1.,1.),0.,1.);
}
fn curlSample(p:vec3f)->vec4f{
 return textureSampleLevel(curls,sm,p,0.)-.5;
}
@vertex fn fieldVS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->FieldOut{
 let a=knots[i];
 let uv=rectCorner(a.bounds,v);
 let inv=1./vec3f(a.o.w,a.shape.x,a.o.w);
 let s=sunVisibility(C.eye.xyz+a.o.xyz,vec3f(0,1,0),1);
 let low=1.-smoothstep(.07,1.48,a.shape.w);
 let study=C.wakeLo.x>.5;
 let smoke=select(0.,1.,a.shape.z==select(2.,4.,study));
 let jet=select(0.,1.,a.shape.z==1.);
 let lit=s*(1.-.47*low*(1.-.8*smoke));
 return FieldOut(plateClip(uv),uv,vec4f(a.o.xyz*inv,a.shape.y),vec4f(inv,a.life.z),vec4f(lit,select(smoke,mediumTint(a.shape.z),study),jet,a.life.x));
}
// Antiderivative of (1 - u²)². It vanishes with zero slope at both
// boundaries, so there is no hard card edge at the camera or the road.
fn chordF(x:f32)->f32{
 let x2=x*x;
 return x*(1.+x2*(-.66666667+.2*x2));
}
fn eyeSlope(uv:vec2f)->vec3f{
 let xy=(uv*2.-1.)*C.aim.w;
 return C.aim.xyz+C.right.xyz*(xy.x*C.right.w)-C.up.xyz*xy.y;
}
@fragment fn fieldFS(v:FieldOut)->@location(0) vec4f{
 let ray=eyeSlope(v.uv);
 let dr=ray*v.scales.xyz;
 let inv=inverseSqrt(dot(dr,dr));
 let axis=dr*inv;
 let at=dot(v.centre.xyz,axis);
 let crossSection=axis*at-v.centre.xyz;
 let radial2=dot(crossSection,crossSection);
 if(radial2>=1.){discard;}
 let sd=sqrt(radial2)-1.;
 let h2=-sd*(2.+sd);
 let h=sqrt(h2);
 let z=at*inv;
 let tube=h*inv;
 let stop=zView(v.uv);
 let lo=max(viewNear(),z-tube);
 let hi=min(stop,z+tube);
 if(hi<=lo){discard;}
 let a=(lo-z)/tube;
 let b=(hi-z)/tube;
 let integral=max(0.,chordF(b)-chordF(a));
 let zc=clamp(z,lo,hi);
 let centre=zc*.65+.175*(lo+hi);
 let p=C.eye.xyz+centre*ray;
 let flow=p-vec3f(.59,.68,-.28)*C.wakeLo.w;
 let fold=curlSample(flow*.057);
 var loft=clamp(1.+dot(fold.xyz,vec3f(1.43,.86,.7)),.19,1.94);
 // Turbulence belongs to the intersected material, before summing the
 // optical moments. An average of two depths is not a position in either
 // cloud. It can sweep through many metres as their coverage changes.
 var lightDetail=1.;
 if(C.wakeLo.x>.5){
  let roll=curlSample(flow*.013+.023*fold.zyx);
  loft=clamp(loft+dot(roll.xyz,vec3f(1.15,.88,.94)),.09,2.37);
  // Use the actual chord footprint to band-limit the small eddies. Keep
  // this sample stable even as a second layer crosses the same pixel.
  let footprint=centre*(2.*C.aim.w/C.wakeDiag.w);
  let fine=1.-smoothstep(.061,.22,footprint);
  let swirl=.67*fold+.33*roll;
  var filament=vec4f(0.);
  if(fine>.001){filament=fine*curlSample(.125*flow+.029*swirl.yzx);}
  let micro=(1.-smoothstep(.017,.071,footprint))*(1.-smoothstep(13.,62.,centre));
  var grain=0.;
  if(micro>.001){grain=micro*curlSample(.42*flow+.034*filament.xzy).x;}
  let wisp=dot(swirl.xyz,vec3f(.78,.44,.63))+.49*filament.y+.33*filament.z;
  loft*=clamp(.89+1.32*wisp+.34*grain,.21,1.84)*driverWindow(v.uv,centre);
  lightDetail=clamp(1.+.38*swirl.w+.24*filament.w+.18*grain,.48,1.49);
 }
 let mass=v.centre.w*h2*h2*tube*length(ray)*integral;
 let nearFine=v.scales.w;
 let extinction=mass*loft*mix(1.04,.9,nearFine);
 let normal=crossSection*v.scales.xyz;
 let facing=dot(normal,C.sun.xyz)*inverseSqrt(dot(normal,normal)+.32);
 let front=(p-C.body.xyz)-ray*(.24*(hi-lo));
 let shade=lightPath(front);
 let sunThrough=1./(1.+.74*shade);
 let light=v.tint.x*clamp(.96+.45*facing+.47*fold.w,.29,1.22)*(.065+.935*sunThrough);
 // Commutative accumulation. Last channel is the first depth moment.
 return extinction*vec4f(1.,light*lightDetail,v.tint.y,centre);
}
@vertex fn runsVS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->SkyV{
 let uv=rectCorner(runs[i],v);
 return SkyV(plateClip(uv),uv);
}
fn airColour(kind:f32,smoke:f32)->vec3f{
 let colors=array<vec3f,5>(vec3f(.855,.664,.497),vec3f(.61,.739,.84),vec3f(.78,.85,.916),vec3f(.94,.976,1.),vec3f(.404,.256,.147));
 return mix(colors[u32(clamp(kind,0.,4.))],vec3f(.732,.794,.88),smoke);
}
fn driverWindow(uv:vec2f,z:f32)->f32{
 let follow=(C.extra.z==0.||C.extra.z==3.)&&C.wakeHi.w>.5;
 let wheel=C.extra.z==5.||C.extra.z==6.;
 if(follow){
  let cone=1.-smoothstep(.035,.234,length((uv-vec2f(.5,.6))*vec2f(C.right.w,.78)));
  return smoothstep(.06,1.75,z)*(1.-.87*cone*(1.-smoothstep(6.,11.,z)));
 }
 if(wheel){return smoothstep(.09,1.28,z)*mix(.21,.84,smoothstep(.8,4.2,z));}
 return smoothstep(.09,.57,z);
}
fn momentAt(uv:vec2f)->vec4f{
 return textureSampleLevel(moments,clampSam,uv,0.);
}
@fragment fn scatterFS(v:SkyV)->@location(0) vec4f{
 let m=momentAt(v.uv);
 let ray=eyeSlope(v.uv);
 let stop=zView(v.uv);
 let z=m.w/max(.00026,m.x);
 let variation=fwidth(z);
 // Reuse the light projection at opaque receivers. A limited range avoids
 // a distant shadow on the mountain when a wake crosses the horizon.
 var shade=0.;
 if(stop<54.&&m.x>.00018){
  let receiver=C.eye.xyz-C.body.xyz+ray*stop;
  let shadeTau=lightPath(receiver);
  shade=.41*shadeTau/(.82+shadeTau)*smoothstep(.00018,.018,m.x)*(1.-smoothstep(33.,54.,stop));
 }
 if(m.x<.00026){return vec4f(0.,0.,0.,shade);}
 let study=C.wakeLo.x>.5;
 let mass=select(m.x*driverWindow(v.uv,z),m.x,study);
 // A quarter-pixel footprint may straddle the car's silhouette. Reject
 // background light on the near face instead of letting it paint the car.
 let clip=1.-smoothstep(.025,.11+stop*.037,z-stop);
 if(clip*mass<.0003){return vec4f(0.,0.,0.,shade);}
 let dir=normalize(ray);
 // R18.1 already accumulated colour, illumination and extinction per
 // chord. Reserve the mixed depth for testing opaque visibility.
 var reflectance=cloudTint(m.z/m.x);
 var tau=mass*clip;
 var lightNoise=0.;
 if(!study){
  // Keep the R17 benchmark path unchanged.
  let pos=C.eye.xyz+ray*z;
  let local=frontAt(pos,false);
  reflectance=airColour(local.wx.x,m.z/m.x);
  let base=pos-vec3f(.59,.68,-.28)*C.wakeLo.w;
  // Where many metres project onto one pixel a depth moment changes
  // rapidly. Band-limit the fine flow there to prevent radial streaks.
  let flowLOD=1.-smoothstep(.032,.38,variation);
  let detail=(1.-smoothstep(13.,62.,z))*flowLOD;
  let swirl=curlSample(.036*base);
  let filaments=curlSample(.125*base+.029*swirl.yzx);
  let wisp=dot(swirl.xyz,vec3f(.78,.44,.63))+.49*filaments.y+.33*filaments.z;
  var grain=0.;
  if(detail>.01){grain=detail*curlSample(.42*base+.034*filaments.xzy).x;}
  let billow=clamp(.89+flowLOD*1.32*wisp+.34*grain,.21,1.84);
  tau=mass*billow*clip;
  lightNoise=flowLOD*(.38*swirl.w+.24*filaments.w)+.18*grain;
 }
 // Directional thickness change at a sunward offset in the same
 // resolved field. Constant tap count, independent of plume length.
 let toward=vec2f(dot(C.right.xyz,C.sun.xyz)/C.right.w,-dot(C.up.xyz,C.sun.xyz));
 // A fixed angular sunward tap keeps the light gradient independent
 // of how the depth weights of overlapping layers are distributed.
 let du=toward*(.154/(C.aim.w*select(max(z,2.),13.,study)));
 let outside=momentAt(v.uv+du);
 let block=select(outside.x*(1.-smoothstep(.63,4.6,abs(outside.w/max(.002,outside.x)-z))),outside.x,study);
 let rim=(mass-block)/(.58+mass+block);
 let ambient=vec3f(.108,.132,.17)+C.fill.xyz*.082;
 let sun=sat(m.y/m.x);
 let mu=sat(dot(dir,C.sun.xyz));
 let stepLight=clamp(.88+.49*rim+lightNoise,.32,1.33);
 let thin=1./(1.+.46*mass);
 let direct=sun*stepLight*(.82+.18*thin);
 let beam=C.beam.xyz*(.13+.62*forwardLobe(mu));
 let scatter=ambient*(.86+.22*thin)+beam*(.027+.89*direct);
 var rgb=reflectance*scatter;
 rgb+=beam*(.072+.25*mu*mu)*thin*direct*(.45+max(rim,0.));
 let alpha=1.-exp(-tau);
 return vec4f(rgb*alpha,alpha+shade*(1.-alpha));
}
// Near individual grains and wind-stretched fragments. Their offsets
// live in the source's 3-D frame, independent of draw order or camera.
struct FineOut {
 @builtin(position) clip:vec4f,
 @location(0) q:vec2f,
 @location(1) @interpolate(flat) shade:vec4f,
 @location(2) @interpolate(flat) size:vec2f,
}
fn cloudHash(key:u32)->vec4f{
 var n=key*vec4u(2246822519u,3266489917u,374761393u,668265263u);
 n=(n^(n>>vec4u(15u)))*vec4u(0x85ebca6bu);
 return vec4f(n^(n>>vec4u(16u)))*(1./4294967296.);
}
@vertex fn finesVS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->FineOut{
 let a=knots[i>>4u];
 let id=i&15u;
 let rand=cloudHash(bitcast<u32>(a.life.x)^(id*2654435761u+218u));
 let seed=rand.xyz*2.-1.;
 let jet=a.shape.z==1.;
 let smoke=a.shape.z==2.;
 let fleck=id>=9u&&!smoke;
 let age=a.life.y;
 let turn=age*(.87+.58*rand.w);
 let drift=rot(seed.xy,turn*.73);
 let offset=vec3f(drift.x,drift.y,seed.z);
 let radius=vec3f(a.o.w,a.shape.x,a.o.w);
 let delta=offset*inverseSqrt(.73+dot(seed,seed))*radius;
 let gravity=select(0.,min(.27*age*age,.43*a.shape.w),fleck);
 let p=a.o.xyz+delta-vec3f(0.,gravity,0.);
 let z=dot(p,C.aim.xyz);
 var result:FineOut;
 result.clip=vec4f(2.,2.,0.,1.);
 if(z<=viewNear()){return result;}
 let uv=vec2f(dot(p,C.right.xyz)/C.right.w,-dot(p,C.up.xyz))*(.5/(C.aim.w*z))+.5;
 let roll=vec2f(dot(C.right.xyz,a.motion.xyz),-dot(C.up.xyz,a.motion.xyz));
 let axis=normalize(roll+seed.xz*2.5+vec2f(.0001));
 let q=rectCorner(vec4f(-1.,-1.,1.,1.),v);
 let s=min(.19,a.o.w*(.053+.146*rand.w));
 let pixel=(2.*C.aim.w*z)/C.wakeDiag.y;
 let grit=.0017+.008*rand.w*rand.w;
 let size=select(s,max(.83*pixel,grit),fleck);
 let ratio=select(1.25+.55*rand.z,1.+min(2.9,length(roll)*.14),fleck);
 let xy=(axis*q.x*ratio+vec2f(-axis.y,axis.x)*q.y)*size;
 let rayUV=uv+xy*vec2f(1./C.right.w,1.)*(.5/(z*C.aim.w));
 let strength=a.shape.y*a.o.w;
 let dose=select(.24*strength,(.13+.33*rand.y)*min(1.,strength)*min(1.,grit/pixel),fleck);
 let edge=1.-smoothstep(.01,.85,a.life.w);
 let light=momentAt(uv);
 let sun=light.y/max(.012,light.x);
 let color=airColour(frontAt(C.eye.xyz+p,false).wx.x,select(0.,1.,smoke));
 let bright=select(.88+.37*rand.w,.38+1.23*rand.w,fleck);
 let radiance=color*(vec3f(.156,.19,.233)+C.beam.xyz*(.044+.65*sun))*bright;
 let alpha=driverWindow(uv,z)*a.life.z*min(dose,.34)*select(1.,edge,fleck)*select(.84,1.18,jet);
 result.clip=plateClip(rayUV);result.q=q;
 result.shade=vec4f(radiance,alpha);
 result.size=vec2f(z,size);
 return result;
}
@fragment fn finesFS(v:FineOut)->@location(0) vec4f{
 let d=1.-dot(v.q,v.q);
 if(d<=0.){discard;}
 let uv=v.clip.xy/C.wakeDiag.xy;
 let contact=smoothstep(-v.size.y,v.size.y,zView(uv)-v.size.x);
 let opacity=v.shade.a*d*d*contact;
 return vec4f(v.shade.rgb*opacity,opacity);
}

// A single colour coordinate is accumulated with extinction. This keeps
// old spray cool when the front behind it changes to mud or gravel.
fn mediumTint(id:f32)->f32{
 let palette=array<f32,5>(0.,.6,1.,-1.,.76);
 return palette[u32(id)];
}
fn cloudTint(t:f32)->vec3f{
 let earth=mix(vec3f(.344,.203,.107),vec3f(.855,.641,.441),sat(t+1.));
 let cool=mix(vec3f(.57,.715,.825),vec3f(.96,.98,1.),sat((t-.6)*2.5));
 return mix(earth,cool,sat(t/.6));
}
// The first eight samples of each nearby cell are advected fines. Remaining
// samples reconstruct tyre spray analytically from a compact launch record.
// No particle readback. All positions and directions remain world-anchored.
@vertex fn shardsVS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->FineOut{
 var result:FineOut;
 result.clip=vec4f(2.,2.,0.,1.);
 let grains=u32(C.wakeLo.z)*8u;
 let flying=i>=grains;
 let n=select(i>>3u,u32(C.wakeLo.y)+((i-grains)>>4u),flying);
 let a=knots[n];
 let id=i&select(7u,15u,flying);
 let key=bitcast<u32>(a.life.x)^(id*2654435761u+271u);
 let rnd=cloudHash(key);
 let spin=cloudHash(key^19349663u);
 let seed=rnd.xyz*2.-1.;
 let alt=spin.xyz*2.-1.;
 let mat=a.shape.z;
 let water=mat==1.;
 let snow=mat==2.;
 let mud=mat==3.;
 var p=a.o.xyz;
 var vel=a.motion.xyz;
 var size=.002;
 var dose=0.;
 var sheet=false;
 var age=a.life.y;
 if(flying){
  age+=.01667*(spin.x-.5);
  if(age<=0.){return result;}
  let dir=a.shape.xy;
  let axle=vec2f(-dir.y,dir.x);
  let rad=a.o.w;
  let carried=spin.y<a.bounds.w;
  let side=select(-1.,1.,spin.z<a.life.w);
  let speed=a.shape.w;
  let tip=a.bounds.z*rad;
  let theta=select(0.,.16+.53*rnd.x,carried);
  let sx=sin(theta);
  let cx=cos(theta);
  let axis=.1*side*(.63+.49*rnd.z);
  let foot=axle*axis-dir*(sign(speed)*rad*sx+speed*(.01667*(spin.x-.5)));
  let drag=select(1.7,4.7,water);
  let dt=age/(1.+age*drag*.52);
  let hop=select(a.motion.y*(.44+1.02*rnd.y),abs(tip)*sx*(.39+.27*spin.w),carried);
  let outward=side*a.motion.z*(.31+1.18*rnd.z)-.45*a.motion.w;
  let back=a.motion.x*(.47+rnd.x)+select(.78*alt.x,tip*(1.-cx)*.44,carried);
  let planar=dir*back+axle*outward;
  let offset=foot+dt*planar;
  let height=.021+rad*(1.-cx)+dt*hop-4.91*age*dt;
  if(height<.001){return result;}
  p+=vec3f(offset.x,height+dot(offset,a.bounds.xy),offset.y);
  vel=vec3f(planar.x,hop-9.81*age,planar.y)/(1.+drag*age);
  sheet=water&&id<4u&&age<.108;
  size=select(select(.0017,.0031,snow||mud)+.008*rnd.w*rnd.w,.013+.03*age+.014*rnd.w,sheet);
  let energy=sat(a.life.z*select(153.,65.,snow||water||mud));
  let life=select(.73,.49,water);
  dose=energy*select(.86,.28,sheet)*smoothstep(0.,.012,age)*(1.-smoothstep(.45*life,life,age));
  if(sheet){dose*=1.-smoothstep(.06,.108,age);}
 }else{
  let drift=rot(seed.xy,age*(.67+.74*spin.w));
  let jitter=vec3f(drift.x,drift.y,seed.z)*inverseSqrt(.49+dot(seed,seed));
  let offset=jitter*vec3f(a.o.w,a.shape.x,a.o.w);
  if(offset.y< -a.shape.w){return result;}
  p+=offset;
  vel+=vec3f(-offset.y,offset.x,0.)*(.67+.74*spin.w);
  sheet=id<2u||mat==4.;
  size=select(.00085+select(.0035,.0067,snow)*rnd.w*rnd.w,min(.15,a.o.w*(.057+.136*spin.y)),sheet);
  dose=a.life.z*min(1.,a.shape.y*a.o.w*2.1)*select(.6,.14,sheet)*(1.-smoothstep(.41,.91,a.life.w));
 }
 let z=dot(p,C.aim.xyz);
 if(z<=viewNear()||dose<.001){return result;}
 let uv=vec2f(dot(p,C.right.xyz)/C.right.w,-dot(p,C.up.xyz))*(.5/(C.aim.w*z))+.5;
 let pixel=2.*C.aim.w*z/C.wakeDiag.y;
 let width=max(pixel*.83,size);
 let flow=vec2f(dot(vel,C.right.xyz),-dot(vel,C.up.xyz));
 let tangent=normalize(flow+alt.yz*.21+vec2f(.0001));
 let extent=width+min(width*select(3.4,5.1,water),length(flow)*select(.0021,.007,sheet&&water));
 let q=rectCorner(vec4f(-1.,-1.,1.,1.),v);
 let xy=tangent*q.x*extent+vec2f(-tangent.y,tangent.x)*q.y*width;
 let rayUV=uv+xy*vec2f(1./C.right.w,1.)*(.5/(z*C.aim.w));
 let m=momentAt(uv);
 let foreground=m.x*smoothstep(-1.6,2.5,z-m.w/max(.0001,m.x));
 let shadeDepth=lightPath(p+C.eye.xyz-C.body.xyz);
 let sun=mix(.86,sat(m.y/max(.0002,m.x)),smoothstep(.01,.2,m.x))/(1.+shadeDepth*.63);
 let wobble=.5+.5*sin(age*(11.+25.*spin.x)+rnd.y*50.);
 let normal=normalize(vec3f(seed.x,alt.z+.41,seed.z)+vec3f(.001));
 let glint=pow(sat(dot(normal,normalize(C.sun.xyz-normalize(p)))),12.);
 let flare=select(glint,.15+.85*wobble,water)*(1.+2.*rnd.z);
 let colour=cloudTint(mediumTint(mat));
 let direct=select(.22+.68*wobble,.58,sheet);
 let value=colour*(vec3f(.151,.19,.245)+C.beam.xyz*sun*direct)+C.beam.xyz*sun*flare*select(.79,.26,sheet);
 let alpha=driverWindow(uv,z)*dose*sat(1.36*size/pixel)*(1.-smoothstep(18.,31.,length(p)))/(1.+foreground*1.4);
 result.clip=plateClip(rayUV);
 result.q=q;result.shade=vec4f(value,alpha);result.size=vec2f(z,width);
 return result;
}
@fragment fn shardsFS(v:FineOut)->@location(0) vec4f{
 let d=1.-dot(v.q,v.q);
 if(d<=0.){discard;}
 let z=zView(v.clip.xy/C.wakeDiag.xy);
 let contact=smoothstep(-v.size.y,v.size.y,z-v.size.x);
 let alpha=contact*v.shade.w*d*(1.5-.5*d);
 return vec4f(v.shade.xyz*alpha,alpha);
}
