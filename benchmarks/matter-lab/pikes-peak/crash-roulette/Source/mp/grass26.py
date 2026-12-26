"""Optional R26 grass culling in the existing meadow selection pass."""
import json


def once(source, old, new, count=1):
    assert source.count(old) == count, (old,source.count(old))
    return source.replace(old,new)


BOUND = """// Disabled in the original sow pipelines. Reusing a draw list requires
// a bound valid for every time, tyre print, vehicle pose and weather front.
override clipGrass26:bool=false;
fn edgePlot26(a:Plot)->bool{
 if(!clipGrass26){return false;}
 // A scheduling hint only. Interior plots keep the original bulk reserve.
 // At an edge, decide independently for every actual root below.
 let centre=vec2f(a.id)*.25+.125;
 let v=C.vp*vec4f(vec3f(centre.x,a.bed.y,centre.y)-C.eye.xyz,0.);
 return max(abs(v.x),abs(v.y))+.8>v.w;
}
fn hiddenBlade26(blade:vec4u)->bool{
 let base=bitcast<vec3f>(vec3u(blade.x,0x44000000u|(blade.y&0x01ffffffu),blade.z));
 let offset=base-C.eye.xyz;
 let v=C.vp*vec4f(offset,0.);
 let out=abs(v.xy)-v.w;
 if(all(out<=vec2f(0.))){return false;}
 // |gust|<=1.53, weather fallout <=1, wake <=.89. Horizontal lean
 // <= .17 + .72*a^2 + .185 + 1.13*(.175*1.53+.047+.89).
 // Vertical rise in [-.32,1.32], including heads. Laid stems lie
 // inside the same ball. The norm is below 2.20+.63*a^2 by convexity.
 let t=unpack4x8unorm(blade.w);
 let radius=f32(blade.y>>25u)*(1./127.);
 let reach=t.x*(2.20+.63*t.w*t.w);
 // Width includes a rolled margin, rib, seed head and distance growth.
 // 1.16*1.39*1.35*sqrt((1+.72)^2+(.72*.36)^2) < 3.8.
 let width=3.81*(.009+min(.051,.00036*dot(abs(offset),vec3f(1.))));
 let r=.012+radius*(reach+width);
 // Use the actual rows used by relativeClip. A strict separation from
 // one side plane excludes all seven vertices and hence all six faces.
 let rows=transpose(C.vp);
 let nx=select(-rows[0].xyz,rows[0].xyz,v.x>=0.)-rows[3].xyz;
 let ny=select(-rows[1].xyz,rows[1].xyz,v.y>=0.)-rows[3].xyz;
 return any(max(out,vec2f(0.))*out>r*r*vec2f(dot(nx,nx),dot(ny,ny)));
}
"""


def specialize(w):
    w=once(w,'fn emitBlade(record:vec4u,boundary:bool,index:u32,remaining:f32){',
           BOUND+'fn emitBlade(record:vec4u,boundary:bool,index:u32,remaining:f32,edge26:bool){')
    w=once(w,''' var j=index;
 if(boundary){j=reserve(1u);}
 if(j<arrayLength(&blades)){
  let radius=sqrt(smoothstep(0.,.26,remaining));
  let y=(record.y&0x01ffffffu)|(u32(radius*127.+.5)<<25u);
  blades[j]=vec4u(record.x,y,record.zw);
 }''',''' let radius=sqrt(smoothstep(0.,.26,remaining));
 let y=(record.y&0x01ffffffu)|(u32(radius*127.+.5)<<25u);
 let blade=vec4u(record.x,y,record.zw);
 if(clipGrass26&&edge26&&hiddenBlade26(blade)){
  atomicAdd(&ranges[18],1u);
  return;
 }
 var j=index;
 if(boundary||edge26){j=reserve(1u);}
 if(j<arrayLength(&blades)){blades[j]=blade;}''')
    start=w.index('fn sow(')
    end=w.index('@group(0) @binding(58)',start)
    kernels=w[start:end]
    kernels=once(kernels,'var first=0u;', 'let edge26=edgePlot26(a);var first=0u;',5)
    kernels=once(kernels,'!boundary){first=reserve(count);','!boundary&&!edge26){first=reserve(count);',3)
    kernels=once(kernels,'!holes){first=reserve(count);','!holes&&!edge26){first=reserve(count);',2)
    kernels=once(kernels,'a.population-a.u-f32(i));','a.population-a.u-f32(i),edge26);',5)
    return w[:start]+kernels+w[end:]


def apply(s):
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    s=s[:i]+json.dumps(specialize(w),ensure_ascii=False)+s[i+n:]
    s=once(s,''' async function kernel(name,ids){
  const pipeline=await d.createComputePipelineAsync({layout:'auto',label:name,compute:{module:code,entryPoint:name}});''',
           ''' async function grassKernel26(name,ids){
  const [original,clipped]=await Promise.all([kernel(name,ids),kernel(name,ids,true)]);
  const run=(pass,on,...size)=>(on?clipped:original)(pass,...size);
  run.link=()=>{original.link();clipped.link()};
  return run
 }
 async function kernel(name,ids,clipGrass26=false){
  const pipeline=await d.createComputePipelineAsync({layout:'auto',label:name+(clipGrass26?' · R26':''),compute:{module:code,entryPoint:name,constants:clipGrass26?{clipGrass26}:undefined}});''')
    for name in ('sow','sowResident','sowWindow21','sowWindow25'):
        s=once(s,"kernel('"+name+"',","grassKernel26('"+name+"',")
    s=once(s,'const initArgs=new Uint32Array([18,0,180,0,0,180,0,0,0,0,0,0,0,0,0,0,0,0]);',
           'const initArgs=new Uint32Array([18,0,180,0,0,180,0,0,0,0,0,0,0,0,0,0,0,0,0]);')
    s=once(s,'function sowField(enc,timing,eye,vp,quality,resident,resident21,cache25){',
           'function sowField(enc,timing,eye,vp,quality,resident,resident21,cache25,clip26){')
    s=once(s,'const mode=quality+4*resident+8*cache25;', 'const mode=quality+4*resident+8*cache25+16*clip26;')
    s=once(s,'(cache25?sowWindow25:sowWindow21)(cp,8,8,a.count)', '(cache25?sowWindow25:sowWindow21)(cp,clip26,8,8,a.count)')
    s=once(s,'sowCached(cp,size,size,1)', 'sowCached(cp,clip26,size,size,1)')
    s=once(s,'sowBlades(cp,size,size,1)', 'sowBlades(cp,clip26,size,size,1)')
    s=once(s,'resident21,soil25);','resident21,soil25,g.grass26===1);')
    s=once(s,'grassStats={soilSerial25:serial,','grassStats={culledBlades26:words[18],soilSerial25:serial,')
    s=once(s,'   soil25:+soil25,grass25:', '   grass26:+(g.grass26===1),soil25:+soil25,grass25:')
    return s
