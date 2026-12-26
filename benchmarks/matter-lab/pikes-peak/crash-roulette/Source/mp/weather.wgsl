fn weatherSky(uv:vec2f)->vec4f{
 let layer=i32(C.detail.z);
 let a=textureSampleLevel(dome,sm,uv,layer,0.);
 let fraction=fract(C.detail.z);
 if(fraction==0.){return a;}
 return mix(a,textureSampleLevel(dome,sm,uv,layer+1,0.),fraction);
}
