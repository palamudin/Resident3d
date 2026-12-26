"""Conservative moving-lens dispatch for the existing resident grass nursery."""
from pathlib import Path
import json


def apply(s):
    def replace(src,a,b):
        assert src.count(a)==1,(a,src.count(a))
        return src.replace(a,b)
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    # Separate pipeline to retain the original bindings on the control,
    # unmodified nursery test and nonresident renderer.
    start=w.index('fn sowResident(')
    end=w.index(' let a=findPlot(',start)
    w=w[:end]+''' sowCells21(g,v,grid);
}
@group(0) @binding(89) var<uniform> grassPackets21:array<vec4u,324>;
@compute @workgroup_size(8,8)
fn sowWindow21(@builtin(workgroup_id) g:vec3u,@builtin(local_invocation_id) v:vec3u){
 let packed=grassPackets21[g.z>>2u][g.z&3u];
 let offset=vec3u(packed&65535u,packed>>16u,0u);
 let size=u32(fieldReach());
 sowCells21(offset+vec3u(g.xy,0u),v,vec3u(size,size,1u));
}
fn sowCells21(g:vec3u,v:vec3u,grid:vec3u){
'''+w[end:]
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    def js(a,b):
        nonlocal s
        s=replace(s,a,b)
    js("kernel('sowResident',[0,44,46,47,48,50,52,53,54]),",
       """kernel('sowResident',[0,44,46,47,48,50,52,53,54]),
  kernel('sowWindow21',[0,44,46,47,48,50,52,53,54,89]),""")
    js('turnBank,sowCached,integrateSky','turnBank,sowCached,sowWindow21,integrateSky')
    js(' const plantView=new Float32Array(16);',Path(__file__).with_suffix('.js').read_text()+' const plantView=new Float32Array(16);')
    js('  turnBank.link();sowCached.link()',"""  bindings[89]??={buffer:create(grassWindow21.list.byteLength,U.UNIFORM)};
  turnBank.link();sowCached.link();sowWindow21.link()""")
    js(' function sowField(enc,timing,eye,vp,quality,resident){',
       ''' function sowField(enc,timing,eye,vp,quality,resident,resident21){
  grassBlocks21=grassFull21=0;''')
    js('   if(resident){turnBank(cp,1);sowCached(cp,size,size,1)}',
       '''   grassBlocks21=grassFull21=size*size;
   if(resident){
    turnBank(cp,1);
    if(resident21){
     const a=grassWindow21;
     if(a.update(frame,size)&&a.count)q.writeBuffer(bindings[89].buffer,0,a.list,0,a.count);
     grassBlocks21=a.count*64;
     if(a.count)sowWindow21(cp,8,8,a.count)
    }else sowCached(cp,size,size,1)
   }''')
    return s
