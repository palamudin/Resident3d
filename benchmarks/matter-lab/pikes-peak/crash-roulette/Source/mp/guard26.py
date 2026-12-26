"""Optional R26 Contact Bed visibility test against the current camera pass."""
import json

def apply(s):
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    def wg(a,b):
        nonlocal w
        assert w.count(a)==1,a
        w=w.replace(a,b)

    # Only the guarded entry point reads the snapshot. The baseline reuses
    # the original derivatives in their original branches, including mirrors.
    wg('fn shadeWorld(v:V,columns:bool)->vec4f{','''@group(0) @binding(91) var opaque26:texture_depth_2d;
@fragment fn copyDepth26(v:SkyV)->@builtin(frag_depth) f32{
 return textureLoad(depth,vec2i(v.clip.xy),0);
}
struct Grad26{dx:vec3f,dy:vec3f,u:vec2f,v:vec2f}
@fragment fn guardedBed26(v:V)->BedPixel{
 // Evaluate all four gradients while helper invocations are still active.
 let grad=Grad26(dpdx(v.p),dpdy(v.p),dpdx(v.a.xy),dpdy(v.a.xy));
 let z=textureLoad(opaque26,vec2i(v.clip.xy),0);
 // First hits are <=13.5 columns high. Even the fallback map is <22,
 // so .0025*22/.21 < .262 metres of view-space advance.
 if(z<1.&&v.clip.z>z&&linearDepth(v.clip.z)>linearDepth(z)+.30){
  // The depth buffer can only have decreased since the snapshot.
  return BedPixel(vec4f(0.),1.);
 }
 columnDepth=v.clip.z;
 let c=shadeWorld26(v,true,true,grad);
 return BedPixel(c,columnDepth);
}
fn shadeWorld(v:V,columns:bool)->vec4f{return shadeWorld26(v,columns,false,Grad26());}
fn shadeWorld26(v:V,columns:bool,guard:bool,grad:Grad26)->vec4f{''')
    wg('let dx=dpdx(p);let dy=dpdy(p);\n let detailFade=', '''var dx=grad.dx;var dy=grad.dy;
 if(!guard){dx=dpdx(p);dy=dpdy(p);}
 let detailFade=''')
    for x,y in [('pu','pv'),('drx','dry')]:
        wg(f'let {x}=dpdx(v.a.xy);let {y}=dpdy(v.a.xy);',
           f'var {x}=grad.u;var {y}=grad.v;if(!guard){{{x}=dpdx(v.a.xy);{y}=dpdy(v.a.xy);}}')
    wg('let foot=max(length(dpdx(v.a.xy)),length(dpdy(v.a.xy)));',
       '''var foot=max(length(grad.u),length(grad.v));
  if(!guard){foot=max(length(dpdx(v.a.xy)),length(dpdy(v.a.xy)));}''')
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]

    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    # Reuse the bed's complete resource list. Binding 91 is sampled depth
    # number sixteen. Allocate no extra target until a guarded draw.
    at="  make('shadowCar',null,geo,'shadow',"
    edit(at,'''  make('fineRoad','guardedBed26',null,'shade',[...ribbonIds24.bedShade,91],true,1),
  d.createRenderPipelineAsync({label:'R26 opaque depth',layout:'auto',
   vertex:{module:code,entryPoint:'fullscreen'},
   fragment:{module:code,entryPoint:'copyDepth26',targets:[]},
   depthStencil:{format:'depth32float',depthCompare:'always',depthWriteEnabled:true}}),
'''+at)
    edit('[bedFace,bedOnly22,bed24],castCar','[bedFace,bedOnly22,bed24],guardBed26,copyDepth26,castCar')
    edit(' function releaseLab24(){',''' function releaseLab24(){
  if(snapshot26){
   snapshot26.destroy();
   snapshot26=source26=copyGroup26=bindings[91]=null
  }''')
    edit(' function relinkLab24(){',''' let snapshot26,source26,copyGroup26;
 function relinkLab24(){
  if(snapshot26)guardBed26.link();''')
    edit('  let buriedTris23=0;','  let guard26=0;\n  let buriedTris23=0;')
    at="   if(isolate&&!commands24)pass=resumeScene(pass,underWheel.live?'columns':'fine');"
    edit(at,'''   const useGuard26=g.guard26===1&&path24&&underWheel.live&&!rearPass&&tiles.length&&
    !commands24&&!g.lab24&&!prof?.job?.settings?.lab24;
   if(useGuard26){
    pass.end();
    if(source26!==depth){
     snapshot26?.destroy();source26=depth;
     snapshot26=tex(w,h,'depth32float');bindings[91]=snapshot26.createView();
     guardBed26.link();
     copyGroup26=d.createBindGroup({layout:copyDepth26.getBindGroupLayout(0),
      entries:[{binding:9,resource:bindings[9]}]})
    }
    const copy=begin(null,snapshot26,'guard26');
    copy.setPipeline(copyDepth26);copy.setBindGroup(0,copyGroup26);copy.draw(3);copy.end();
    guard26=1;drawCount++;
    pass=enc.beginRenderPass({label:'R26 guarded road',timestampWrites:timing?.stamp(isolate?'columns':'scene'),
     colorAttachments:[{view:bindings[8],loadOp:'load',storeOp:'store'}],
     depthStencilAttachment:{view:bindings[9],depthLoadOp:'load',depthStoreOp:'store'}})
   }else if(isolate&&!commands24)pass=resumeScene(pass,underWheel.live?'columns':'fine');''')
    edit('const columnPass22=path24?','const columnPass22=useGuard26?guardBed26:path24?')
    edit('soil25:+soil25,grass25:', 'guard26,soil25:+soil25,grass25:')
    return s
