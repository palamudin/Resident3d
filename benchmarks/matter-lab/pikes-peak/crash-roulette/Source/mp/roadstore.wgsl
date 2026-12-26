// Shared by both road substrates. Each texture mip has its own wrapped
// dilations. Building a mip from averaged maxima could lose narrow peaks.
@group(0) @binding(73) var stoneSearch:texture_2d_array<f32>;
@group(0) @binding(74) var stoneOut:texture_storage_2d_array<rgba8unorm,write>;
@group(0) @binding(75) var<storage,read> roadFrames:array<vec4f>;
@group(0) @binding(76) var<storage,read_write> frameOut:array<vec4f>;
var<workgroup> bedA:array<f32,1024>;
var<workgroup> bedB:array<f32,1024>;

// Each invocation imports four texels, including an eight-texel halo.
// The three successive neighbourhoods have support 1, 3 and 7.
@compute @workgroup_size(16,16)
fn buildCeilings(@builtin(workgroup_id) block:vec3u,@builtin(local_invocation_id) lane:vec3u){
 let size=textureDimensions(stoneOut).x;
 let mip=10u-firstLeadingBit(size);
 let dest=block.xy*16u+lane.xy;
 let base=block.xy*16u-vec2u(8);
 let index=lane.y*16u+lane.x;
 for(var n=index;n<1024u;n+=256u){
  let q=(base+vec2u(n%32u,n/32u))&vec2u(size-1u);
  bedA[n]=textureLoad(material,q,block.z,mip).x;
 }
 workgroupBarrier();
 let outIndex=(lane.y+8u)*32u+lane.x+8u;
 let exact=bedA[outIndex];
 for(var n=index;n<900u;n+=256u){
  let i=(n/30u+1u)*32u+n%30u+1u;
  var h=0.;
  for(var j=i-32u;j<=i+32u;j+=32u){h=max(h,max(bedA[j-1u],max(bedA[j],bedA[j+1u])));}
  bedB[i]=h;
 }
 workgroupBarrier();
 let r1=bedB[outIndex];
 for(var n=index;n<676u;n+=256u){
  let i=(n/26u+3u)*32u+n%26u+3u;
  var h=0.;
  for(var j=i-64u;j<=i+64u;j+=64u){h=max(h,max(bedB[j-2u],max(bedB[j],bedB[j+2u])));}
  bedA[i]=h;
 }
 workgroupBarrier();
 var r7=0.;
 for(var j=outIndex-128u;j<=outIndex+128u;j+=128u){
  r7=max(r7,max(bedA[j-4u],max(bedA[j],bedA[j+4u])));
 }
 if(all(dest<vec2u(size))){textureStore(stoneOut,dest,block.z,vec4f(exact,r1,bedA[outIndex],r7));}
}

// Both scales of the triangular lattice use the same integer keys.
// Store just the diagonal strip that intersects the whole 20 km course.
@compute @workgroup_size(64)
fn buildFrames(@builtin(global_invocation_id) id:vec3u){
 let y=i32(id.x/20u)-64;
 let x=i32(id.x%20u)-10-(y>>1u);
 frameOut[id.x]=mineralFrame(vec2f(f32(x),f32(y)));
}
fn lookupFrame(key:vec2f)->vec4f{
 let p=vec2i(key);
 let col=p.x+(p.y>>1u)+10;
 if(u32(col)>=20u||u32(p.y+64)>=18432u){return mineralFrame(key);}
 return roadFrames[(p.y+64)*20+col];
}
fn roadMosaic(t:vec2f)->Seamless{
 let skew=vec2f(t.x-t.y*.57735027,t.y*1.15470054);
 let cell=floor(skew);let f=fract(skew);let flip=f.x+f.y>1.;
 let p=select(f,1.-f,flip);
 let a=cell+select(vec2f(0),vec2f(1),flip);
 let s=select(1.,-1.,flip);
 let w=max(vec3f(0),vec3f(1.-p.x-p.y,p));
 let cubic=w*w*(3.-2.*w);
 return Seamless(lookupFrame(a),lookupFrame(a+vec2f(s,0)),lookupFrame(a+vec2f(0,s)),cubic/dot(cubic,vec3f(1)));
}
fn roadCell(t:vec2f)->Seamless{
 if(C.quality.z<0.){return roadMosaic(t);}
 return mosaic(t);
}

fn searchTap(p:vec2f,r:vec4f,l:i32,lod:f32)->vec4f{
 let t=mat2x2f(r.xy,vec2f(-r.y,r.x));
 return textureSampleLevel(stoneSearch,sm,fract(t*p+r.zw),l,lod);
}
fn searchEnvelope(p:vec2f,cell:Seamless,l:i32,lod:f32)->vec4f{
 let g=cell.gain;
 let v=searchTap(p,cell.a,l,lod)*g.x+searchTap(p,cell.b,l,lod)*g.y+searchTap(p,cell.c,l,lod)*g.z;
 return clamp(vec4f(.52)+(v-.52)*inverseSqrt(dot(g,g)),vec4f(0),vec4f(1));
}

// The ray starts at height 1. For each enclosing square the maximum
// valid skip is limited by both lateral travel and descent. The three
// de-tiling rotations preserve length and their weights are nonnegative.
// Filtering the dilated mip bounds the filtered height at any translation
// within its radius. Reserve a texel fraction for UV rounding and a
// vertical allowance for normalised filtering and blended mip precision.
fn emptySteps(limits:vec3f,stepUv:vec2f,lod:f32,steps:i32)->i32{
 let texels=length(stepUv)*exp2(10.-floor(lod));
 let sideways=vec3f(.875,2.875,6.875)/max(texels,.00001);
 let down=(.982-limits)*f32(steps);
 let clear=min(sideways,down);
 return i32(max(0.,max(clear.x,max(clear.y,clear.z))));
}
fn storedIntersection(origin:vec2f,stepUv:vec2f,cell:Seamless,l:i32,lod:f32,steps:i32)->vec2f{
 let envelope=searchEnvelope(origin,cell,l,lod);
 let skip=emptySteps(envelope.yzw,stepUv,lod,steps);
 var pos=origin;
 // Preserve the direct path's f32 addition order at grazing angles.
 for(var i=0;i<skip;i++){pos+=stepUv;}
 var diff=1.-envelope.x;
 if(skip>0){diff=1.-f32(skip)/f32(steps)-mixStone(sm,pos,cell,l,lod).r;}
 for(var i=skip+1;i<=steps;i++){
  pos+=stepUv;
  let residual=1.-f32(i)/f32(steps)-mixStone(sm,pos,cell,l,lod).r;
  if(residual<=0.){pos-=stepUv*sat(-residual/max(.0001,diff-residual));break;}
  diff=residual;
 }
 return pos;
}
