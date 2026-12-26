// Wet wheel packet. Twelve quads join successive times and launch angles on
// two sides of the patch. Forty samples follow eight breaking ligaments. Twelve are loose drops.
// The world space coordinate of emission travels with the thinning sheet.
fn liquidLight(p:vec3f,uv:vec2f,z:f32)->vec2f{
 let m=momentAt(uv);
 let haze=m.x*smoothstep(-1.6,2.5,z-m.w/max(.0001,m.x));
 let shade=lightPath(p+C.eye.xyz-C.body.xyz);
 let sun=mix(.84,sat(m.y/max(.0002,m.x)),smoothstep(.01,.2,m.x))/(1.+shade*.63);
 // The near-wheel view masks dense fog to keep the road readable. Allow
 // the thin contact sheets through while still fading at the lens.
 let wheelCam=C.extra.z==5.||C.extra.z==6.;
 let lens=mix(driverWindow(uv,z),smoothstep(.09,.74,z),select(.28,.72,wheelCam));
 let opacity=lens*(1.-smoothstep(18.,31.,length(p)))/(1.+haze*1.4);
 return vec2f(sun,opacity);
}
// Signed envelope at the instant this parcel left the wheel. Inputs
// interpolate over the 60 Hz sweep and stay frozen throughout its flight.
fn breakup(packedEdges:f32,side:f32,launch:f32)->f32{
 let q=u32(packedEdges)>>select(0u,6u,side>0.);
 let ends=vec2f(f32(q&63u),f32((q>>12u)&63u));
 return mix(ends.x,ends.y,sat(.5+60.*launch))*(2./63.)-1.;
}
// Integrals of linear drag and gravity. The relaxation time increases
// with drop size. Ground intersection is measured on the local bank.
fn liquidVS(a:FieldKnot,v:u32,id:u32)->FineOut{
 var result:FineOut;
 result.clip=vec4f(2.,2.,0.,1.);
 let axis=a.shape.xy;
 let right=vec2f(-axis.y,axis.x);
 let speed=a.shape.w;
 let lateral=a.motion.w;
 let center=axis*speed+right*lateral;
 let mass=a.life.z;
 let halfWidth=a.motion.x;
 let rim=a.o.w;
 let carried=sat(a.bounds.w);
 let toe=sign(speed);
 let spread=a.motion.z;
 let volume=mass/(.019+mass);
 let flight=a.life.y-1./120.;
 let approach=length(center);
 let thickness=smoothstep(.146,.377,spread/max(.3,approach));
 if(id<12u){
  let bulk=mass*(1.-carried);
  if(flight>.139||bulk<.00013||spread<.37){return result;}
  let side=select(-1.,1.,id>=6u);
  let share=select(1.-a.life.w,a.life.w,side>0.);
  let u=(f32(id%3u)+f32(v&1u))/3.;
  let time=(f32((id%6u)/3u)+f32(v>>1u)-1.)/120.;
  // Clip the leading edge at the displayed tyre, including interpolated
  // frames between the 60 Hz launches and odd 120 Hz transport steps.
  let launch=min(time,flight);
  let age=max(0.,flight-launch);
  let entrained=center*launch;
  let edgePulse=breakup(a.motion.y,side,launch);
  let origin=(a.o.xz+entrained+right*(side*halfWidth))+C.eye.xz;
  let ripple=sin(dot(origin,vec2f(19.7,12.4))+side*3.6+u*2.1)
       +.49*cos(dot(origin,vec2f(33.8,-49.3))+u*3.4);
  let deflect=side*spread*(.16+u*(.98+.26*edgePulse+.077*ripple))+.24*lateral;
  let drift=speed*(.035+.144*u+.048*ripple*u);
  let planar=axis*drift+right*deflect;
  let travel=.36*(1.-exp(-age/.36));
  let off=entrained+right*(side*halfWidth)+axis*toe*(.025+.099*u)+planar*travel;
  let lift=spread*(.022+u*(.473-.226*u+.107*edgePulse+.073*ripple));
  let height=.009+travel*lift-9.81*.36*(age-travel);
  let p=a.o.xyz+vec3f(off.x,height+dot(off,a.bounds.xy),off.y);
  let z=dot(p,C.aim.xyz);
  let xy=vec2f(dot(p,C.right.xyz)/C.right.w,dot(p,C.up.xyz))/C.aim.w;
  let uv=xy*vec2f(.5,-.5)/max(.05,z)+.5;
  let light=liquidLight(p,uv,z);
  let life=(.051+.064*thickness)*(1.+.24*edgePulse);
  let density=bulk*share/(bulk*share+.012)*(1.+.35*edgePulse);
  let alpha=light.y*density*(1.-smoothstep(life*.24,life,age))*smoothstep(-.005,.009,height);
  result.clip=vec4f(xy,0.,z);
  result.q=vec2f(u,age);
  result.liquid=vec4f(z,alpha,origin);
  result.size=vec2f(light.x,-1.);
  return result;
 }

 let key=bitcast<u32>(a.life.x)^(id*2654435761u+271u);
 let rnd=cloudHash(key);
 let spin=cloudHash(key^19349663u);
 // Sample the jet first. The head and four satellites share its side,
 // birth interval and initial velocity, with small variations in breakup
 // and drag. Independent outriders keep the gaps from becoming stripes.
 let k=id-12u;
 let linked=k<40u;
 let head=linked&&k%5u==0u;
 let root=bitcast<u32>(a.life.x)^((k/5u+1u)*0x9e3779b9u);
 let group=cloudHash(root^0x3d75327bu);
 let band=cloudHash(root^0xa24460cdu);
 let launch=select(spin.x-.5,.86*(group.x-.5)+.14*(spin.x-.5),linked)/60.;
 let age=flight-launch;
 if(age<=0.||age>=.472){return result;}
 let tread=select(spin.y,group.y,linked)<carried;
 let side=select(-1.,1.,select(spin.z,group.z,linked)<a.life.w);
 let pulse=breakup(a.motion.y,side,launch);
 let shape=mix(rnd.xyz,band.xyz,select(0.,.81,linked));
 let stream=select(1.,.67+.68*group.w,linked);
 let tip=clamp(a.bounds.z*rim,-67.,67.);
 let angle=.095+.464*shape.x*shape.x+.31*pow(select(spin.w,band.w,linked),11.);
 let cs=cos(angle);
 let sn=sin(angle);
 // In the wheel frame a tread blob leaves along the instantaneous tangent.
 // Bulk pressure jets are driven by the advancing patch, even under lockup.
 let treadSpeed=(speed-tip*cs)*(.38+.39*rnd.w);
 let splashSpeed=speed*(.014+.243*shape.x);
 let across=side*spread*(1.+.22*pulse)*select(.35+1.09*shape.z,.036+.23*shape.z,tread)
             +lateral*select(.24,.43,tread);
 let planar=axis*select(splashSpeed,treadSpeed,tread)+right*across;
 let h0=select(.009,rim*(1.-cs)+.01,tread);
 let dy=(1.+.34*pulse)*select(spread*(.069+.32*shape.y+.18*pow(shape.z,6.)),abs(tip)*sn*(.22+.33*shape.y),tread);
 let along=select(toe*(.021+.11*shape.x),-sign(tip)*rim*sn,tread);
 let transverse=side*halfWidth*select(.86+.24*spin.w,.18+.85*spin.w,tread);
 let classSize=select(1.,select(.74+.22*group.w,1.37,head),linked);
 let diam=classSize*(.00062+.0036*rnd.w*rnd.w)*(1.+.35*thickness)/(1.+.018*abs(tip));
 let relax=.034+diam*111.;
 let drag=exp(-age/relax);
 let travel=relax*(1.-drag);
 let height=h0+dy*travel-9.81*relax*(age-travel);
 if(height<=0.){return result;}
 let off=center*launch+axis*along+right*transverse+planar*travel;
 let p=a.o.xyz+vec3f(off.x,height+dot(off,a.bounds.xy),off.y);
 let z=dot(p,C.aim.xyz);
 if(z<=viewNear()){return result;}
 let uv=vec2f(dot(p,C.right.xyz)/C.right.w,-dot(p,C.up.xyz))*(.5/(C.aim.w*z))+.5;
 let pixel=2.*C.aim.w*z/C.wakeDiag.y;
 // A sample represents a small packet. Preserve subpixel highlights by
 // reducing opacity in proportion to the unresolved streak width.
 let size=diam*(.82+1.27*volume)*select(1.15,1.,tread);
 let width=max(.67*pixel,size*.73);
 let vel=vec3f(planar.x,dy+dot(planar,a.bounds.xy),planar.y)*drag-vec3f(0.,9.81*travel,0.);
 let screen=vec2f(dot(vel,C.right.xyz),-dot(vel,C.up.xyz));
 let tangent=normalize(screen+vec2f(.0001));
 let extent=width+min(6.*width,length(screen)*.0019);
 let q=rectCorner(vec4f(-1.,-1.,1.,1.),v);
 let xy=tangent*q.x*extent+vec2f(-tangent.y,tangent.x)*q.y*width;
 let rayUV=uv+xy*vec2f(1./C.right.w,1.)*(.5/(z*C.aim.w));
 let light=liquidLight(p,uv,z);
 let facing=sat(dot(normalize(p),C.sun.xyz));
 let flicker=.5+.5*sin(18.*age+80.*rnd.z);
 let highlight=light.x*(.37+.67*flicker+.81*facing*facing);
 let shade=vec3f(.226,.278,.345)+.103*C.fill.xyz+C.beam.xyz*highlight;
 let alpha=light.y*volume*stream*(1.+.28*pulse)*(.48+.38*spin.w)*sat(1.52*size/pixel)*smoothstep(0.,.004,age)*
           (1.-smoothstep(.33,.472,age))*smoothstep(.0,.016,height);
 result.clip=plateClip(rayUV);
 result.q=q;
 result.shade=vec4f(shade,alpha);
 result.size=vec2f(z,width);
 return result;
}
fn liquidFilm(v:FineOut)->vec4f{
 let z=v.liquid.x;
 if(z<=viewNear()||v.liquid.y<.0005){discard;}
 let stop=zView(v.clip.xy/C.wakeDiag.xy);
 let contact=smoothstep(-.009,.027,stop-z);
 if(contact<=0.){discard;}
 // The lip thins into ligaments and then breaks up. Both the centimetre
 // details and the holes follow the emitted patch rather than screen UVs.
 let u=v.q.x;
 let age=v.q.y;
 let parcel=vec3f(v.liquid.zw*.63,u*.212+age*.91);
 let broad=curlSample(parcel);
 let detail=curlSample(parcel*2.34+.027*broad.yzx);
 let erosion=1.56*broad.x+.58*detail.z+.33*detail.x;
 let wet=smoothstep(-.31,.36,1.19-.71*u-11.6*age+erosion);
 let rim=smoothstep(.63,.91,u+.16*broad.z);
 let edge=smoothstep(0.,.26+.14*broad.y,u)*(1.-smoothstep(.91,1.,u));
 let opacity=contact*v.liquid.y*wet*edge*(.32+.37*rim+.22*detail.y);
 let shade=vec3f(.219,.272,.338)+.16*C.fill.xyz+C.beam.xyz*v.size.x*(.51+.32*rim+.44*detail.w);
 return vec4f(shade*opacity,opacity);
}

