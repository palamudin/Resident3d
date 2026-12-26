// 8 cubed live cells in each 12 cubed page. Hardware trilinear taps are
// continuous across storage boundaries. R is sqrt(extinction / 12), G is
// premultiplied material tint. No sample reads a neighbouring page.
@group(0) @binding(93) var wakeGrid28:texture_3d<f32>;
struct Section28 {
 @builtin(position) pos:vec4f,
 @location(0) rel:vec3f,
 @location(1) grid:vec3f,
 @location(2) @interpolate(flat) axis:u32
}
fn slice28(i:u32,j:u32,v:u32,dir:vec3f,lighting:bool)->Section28{
 let b=knots[i];
 let ad=abs(dir);
 let d=select(select(2u,1u,ad.y>ad.z),0u,ad.x>=max(ad.y,ad.z));
 let axis1=(d+1u)%3u;
 let axis2=(d+2u)%3u;
 let q=vec2f(f32(v&1u),f32(v>>1u));
 var local=mix(b.life.xyz,b.motion.xyz,vec3f(0.));
 local[axis1]=mix(b.life[axis1],b.motion[axis1],q.x);
 local[axis2]=mix(b.life[axis2],b.motion[axis2],q.y);
 let t=(f32(j)+.5)*select(.5,1.,lighting);
 local[d]=t;
 let offset=b.o.xyz+(local-4.)*.6;
 let idx=u32(b.shape.x);
 let grid=vec3f(f32(idx&7u),f32((idx>>3u)&7u),f32(idx>>6u))*12.+local+2.;
 var clip=relativeClip(offset);
 if(lighting){clip=plateClip(shadeUV(offset+(C.eye.xyz-C.body.xyz)));}
 if(t<b.life[d]||t>b.motion[d]){clip=vec4f(2.,2.,0.,1.);}
 return Section28(clip,offset,grid,d);
}
@vertex fn sun28VS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->Section28{
 return slice28(i>>3u,i&7u,v,C.sun.xyz,true);
}
@vertex fn mass28VS(@builtin(vertex_index) v:u32,@builtin(instance_index) i:u32)->Section28{
 return slice28(i>>4u,i&15u,v,C.aim.xyz,false);
}
fn voxel28(p:vec3f)->vec2f{
 return textureSampleLevel(wakeGrid28,clampSam,p/vec3f(96.,96.,288.),0.).rg;
}
@fragment fn sun28FS(v:Section28)->@location(0) vec4f{
 let a=voxel28(v.grid).x;
 let h=v.rel.y+C.eye.y-C.body.y;
 return (7.2*a*a/max(.5,abs(C.sun[v.axis])))*vec4f(1.,h,h*h+.026,0.);
}
@fragment fn mass28FS(v:Section28)->@location(0) vec4f{
 let uv=v.pos.xy/C.wakeDiag.zw;
 let z=dot(v.rel,C.aim.xyz);
 let ray=normalize(v.rel);
 let width=.3/max(.17,abs(ray[v.axis]));
 let clip=sat(.5+(zView(uv)-z)/(width*dot(ray,C.aim.xyz)));
 if(clip<.0001){discard;}
 let p=C.eye.xyz+v.rel;
 let flow=p-vec3f(.62,.61,-.26)*C.wakeLo.w;
 let curl=curlSample(.013*flow);
 let g=curlSample(.042*flow+.045*curl.zyx);
 let off=clamp(.94*curl.xyz+.68*g.xyz,vec3f(-.87),vec3f(.87));
 let a=voxel28(v.grid+off);
 if(a.x<.002){discard;}
 let near=1.-smoothstep(12.,55.,z);
 let fine=curlSample(.119*flow+.06*g.yzx);
 let grain=curlSample(.32*flow+.05*fine.zxy);
 let fold=dot(g.xyz,vec3f(.71,.98,.6))+.38*curl.w+near*(.77*fine.x+.52*fine.y+.52*grain.z);
 let fringe=clamp(1.+1.18*fold,.11,2.45);
 let extinction=12.*a.x*a.x*width*clip*driverWindow(uv,z)*fringe;
 if(extinction<.00003){discard;}
 // Light comes from the unoccluded world volume. Reconstructed car depth
 // can hide this sample but never cast a shifted silhouette into the light.
 let blocker=voxel28(v.grid+off+.57*C.sun.xyz).x;
 let surface=clamp(1.+1.76*(a.x-blocker)+.42*dot(curl.xyz,C.sun.xyz),.47,1.38);
 let projected=lightPath(v.rel+(C.eye.xyz-C.body.xyz));
 let direct=sunVisibility(p,vec3f(0.,1.,0.),1);
 let light=direct*surface*(.075+.925/(1.+.82*projected));
 return extinction*vec4f(1.,light,clamp(2.*a.y/a.x-1.,-1.,1.),z);
}
