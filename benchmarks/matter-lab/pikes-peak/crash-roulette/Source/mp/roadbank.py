"""Keep both underlying roads resident as the 85.33 m relief window moves."""
import json


def apply(s):
    def once(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)

    i = s.index('const shader=') + len('const shader=')
    w, n = json.JSONDecoder().raw_decode(s[i:])

    def shade(old, new):
        nonlocal w
        w = once(w, old, new)

    # The two channels are the same size and format as in the single-road
    # version. An array lookup doesn't interpolate asphalt and gravel.
    shade('var relief:texture_2d<f32>;', 'var relief:texture_2d_array<f32>;')
    shade('fn reliefAt(t:vec2f)->vec4f{', '''fn reliefAt(t:vec2f)->vec4f{return roadLayer(t,C.up.w);}
fn roadLayer(t:vec2f,g:f32)->vec4f{''')
    shade('fract(t.y*(48./4096.)))+.5/d,0.);',
          'fract(t.y*(48./4096.)))+.5/d,i32(g),0.); // road layer')
    shade('let bed=reliefAt(uv);', 'let bed=roadLayer(uv,g);')
    shade('let obstruction=reliefAt(uv+t*dir).w', 'let obstruction=roadLayer(uv+t*dir,g).w')
    # Profile and near relief follow the front. Wheels and static shadow
    # casters keep sampling the authoritative, instantaneous driving state.
    shade('fn profileRow(k:u32)->vec2f{', 'fn profileRow(k:u32,g:f32)->vec2f{')
    shade('mix(a.pos.w,a.x.w,C.up.w)', 'mix(a.pos.w,a.x.w,g)')
    shade('fn profileAt(s:f32,x:f32)->vec3f{', '''fn profileAt(s:f32,x:f32)->vec3f{return roadProfile(s,x,C.up.w);}
fn roadProfile(s:f32,x:f32,g:f32)->vec3f{''')
    for k in ('k-1u', 'k', 'k+1u', 'k+2u'):
        shade('profileRow('+k+')', 'profileRow('+k+',g)')
    shade(''' let lift=profileAt(s,x);
 let n=profileNormal(mix(a.n.xyz,b.n.xyz,f),mix(a.x.xyz,b.x.xyz,f),lift);
 let base=mix(a.pos.xyz,b.pos.xyz,f)+x*mix(a.x.xyz,b.x.xyz,f);
 let bed=mix(-tread(x,s)*C.up.w,reliefAt(vec2f(x,s)).w,''',
          ''' let base=mix(a.pos.xyz,b.pos.xyz,f)+x*mix(a.x.xyz,b.x.xyz,f);
 let g=frontAt(base,false).g;
 let lift=roadProfile(s,x,g);
 let n=profileNormal(mix(a.n.xyz,b.n.xyz,f),mix(a.x.xyz,b.x.xyz,f),lift);
 let bed=mix(-tread(x,s)*g,roadLayer(vec2f(x,s),g).w,''')
    shade('}else if(a.w==1.&&C.up.w>.5){', '}else if(a.w==1.&&frontAt(i.p,false).g>.5){')
    shade('let lift=profileAt(i.a.y,i.a.x);',
          'let g=frontAt(i.p,false).g;let lift=roadProfile(i.a.y,i.a.x,g);')
    shade(''' }
 if(i.a.w==1.){
  v.a.y-=roadOrigin();
  if(C.up.w>.5){''', '''  v.a.y-=roadOrigin();
  if(g>.5){''')
    shade(''' let loose=max(C.up.w,grit);
 let level=reliefAt(uv);
 let distance=abs(uv.y-C.extra.x);
 let g=C.up.w;''',
          ''' var g=C.up.w;
 if(C.waveA.w>0.){
  let k=u32(floor(uv.y)+24.);
  let a=spine[k];let b=spine[k+1u];
  let p=mix(a.pos.xyz,b.pos.xyz,fract(uv.y))+uv.x*mix(a.x.xyz,b.x.xyz,fract(uv.y));
  g=frontAt(p,false).g;
 }
 let loose=max(g,grit);
 let level=roadLayer(uv,g);
 let distance=abs(uv.y-C.extra.x);''')
    shade('let h=level.w+profileAt(t.y,t.x).x', 'let h=level.w+roadProfile(t.y,t.x,g).x')
    s = s[:i] + json.dumps(w, ensure_ascii=False) + s[i+n:]

    def edit(old, new):
        nonlocal s
        s = once(s, old, new)

    # f32 formation scratch is shared by all jobs. It uses slab-local rows,
    # but every physical and texture lookup still uses the signed station.
    edit('return u32((y&(4096*alongRoad()-1))*w+clamp(x,0,w-1));',
         'return u32((y-update.x)*w+clamp(x,0,w-1));')
    edit('''@compute @workgroup_size(16,8) fn horizon(@builtin(global_invocation_id) id:vec3u){
 if(i32(id.y)>=update.y){return;}''', '''@compute @workgroup_size(16,8) fn horizon(@builtin(global_invocation_id) id:vec3u){
 let pad=6*alongRoad();
 if(i32(id.y)<pad||i32(id.y)>=update.y-pad){return;}''')
    edit('let cache=d.createTexture({size:[1024,4096],format:', 'let cache=d.createTexture({size:[1024,4096,2],format:')
    edit('size:[scale>=2?2048:1024,scale>=3?8192:4096]', 'size:[scale>=2?2048:1024,scale>=3?8192:4096,2]')
    edit('makeRelief(d,bindings,bindings[13])', 'makeRelief(d,bindings,cache)')
    edit('refresh.link(bindings[13],scale)', 'refresh.link(cache,scale)')
    i = s.index(' const params=Array.from(', s.index('async function makeRelief('))
    j = s.index(' refresh.link=link;return refresh', i)
    return s[:i] + ''' // At most four 1024-row slabs for the moving window and one
 // extra split for disjoint contact edits. Uniforms must not alias
 // within a submission, since queue writes precede all dispatches.
 const rows=1024,stages=['formation','compaction','mineral','horizon'];
 const params=Array.from({length:9},()=>device.createBuffer({size:16,usage:u.UNIFORM|u.COPY_DST}));
 let oldStart,jobs;
 function link(texture,quality){
  level=quality;sx=quality>=2?2:1;sy=quality===3?2:1;
  oldStart=undefined;
  heights?.destroy();
  heights=device.createBuffer({size:sx*sy*1024*(rows+12)*4,usage:u.STORAGE});
  const layers=[0,1].map(baseArrayLayer=>texture.createView({dimension:'2d',baseArrayLayer,arrayLayerCount:1}));
  jobs=params.map((param,k)=>{
   const resources=[{buffer:param},inputs[1],inputs[2],inputs[4],inputs[5],inputs[14],{buffer:heights},layers[+(k>=4)]];
   const groups=[[0,1,2,3,5,6],[0,2,4,6],[0,1,2,3,4,5,6],[0,6,7]].map((a,i)=>
    device.createBindGroup({layout:pipelines[i].getBindGroupLayout(0),entries:a.map(binding=>({binding,resource:resources[binding]}))}));
   return {param,groups}
  })
 }
 link(cache,1);
 const refresh=(enc,s,gravel,low,high)=>{
  const base=(Math.floor(s*48/32)*32-1728)*sy,stop=base+4096*sy;
  const start=oldStart;oldStart=base;
  // The union of incoming rows is the same on both surfaces. A
  // camera jump of a full window primes both surfaces in place.
  const a=start===undefined||base<start?base:Math.max(base,start+4096*sy);
  const b=start===undefined||base>=start?stop:Math.min(stop,start);
  let next=0,count=0;
  function band(lo,hi,layer){
   for(let p=lo;p<hi;p+=rows*sy){
    const length=Math.min(hi-p,rows*sy)+12*sy;
    const {param,groups}=jobs[next++];
    device.queue.writeBuffer(param,0,new Int32Array([p-6*sy,length,layer,level]));
    for(let i=0;i<4;i++){
     if(i===1&&!layer)continue; // Compaction reads only gravel pressure.
     const pass=enc.beginComputePass({label:'Road / '+stages[i]});
     pass.setPipeline(pipelines[i]);pass.setBindGroup(0,groups[i]);
     pass.dispatchWorkgroups(64*sx,Math.ceil(length/8));pass.end();count++
    }
   }
  }
  band(a,b,0);next=4;
  // Always ingest dirty gravel, even while the race is on asphalt.
  // Cubic support plus horizon span, in original relief rows.
  const lo=Math.max(base,((low-preGrid)*4-14)*sy);
  const hi=Math.min(stop,((high-preGrid)*4+15)*sy);
  if(low>high||lo>=hi)band(a,b,1);
  else if(hi<a||lo>b){band(a,b,1);band(lo,hi,1)}
  else band(Math.min(a,lo),Math.max(b,hi),1);
  return count
 };
''' + s[j:]
