"""R27. Dispatch the 64-plot meadow shader only on live 2 m patches.

Run apply() on the R26 packed game script. Leave the R26 blade clip
independently selectable. R21 and full-square selection stay available.
"""
import json


def once(s, marker, replacement):
    assert s.count(marker) == 1, (marker, s.count(marker))
    return s.replace(marker, replacement)


# The packet envelope never overlaps itself. Each lane owns one 2 m
# centre and the same ring slot that the R25 workgroup would have owned.
PREP = """
// One compacted job per surviving patch. The job queue follows the
// 2 header + 64 sample words per tile, inside the same soil allocation.
// The separate indirect buffer is never bound as storage by sowWindow27.
@group(0) @binding(92) var<storage,read_write> launch27:array<atomic<u32>>;
@compute @workgroup_size(8,8)
fn shortlist27(@builtin(workgroup_id) g:vec3u,@builtin(local_invocation_id) v:vec3u){
 let packed=grassPackets21[g.x>>2u][g.x&3u];
 let offset=vec2u(packed&65535u,packed>>16u);
 let reach=fieldReach();
 let size=u32(reach);
 let base=vec2i(floor(C.eye.xz*.5))+vec2i(offset+v.xy)-vec2i(i32(size)/2);
 let key2=vec2u(base+vec2i(1048576))%vec2u(size);
 let tile=key2.x+key2.y*size;
 let state=patchState25(base,tile,reach);
 if(state==0u){return;}
 // Even the full 288^2 grid fits in 41472 x 2 groups. Pad by at
 // most one group. No readback, no cap and no truncation at 65535.
 let job=atomicAdd(&launch27[3],1u);
 let start=66u*size*size+2u*job;
 ring25.table[start]=(u32(base.x)&65535u)|(u32(base.y)<<16u);
 ring25.table[start+1u]=tile*2u+(state-1u);
 if((job&1u)==0u){atomicAdd(&launch27[0],1u);}
}
@compute @workgroup_size(8,8)
fn sowWindow27(@builtin(workgroup_id) g:vec3u,@builtin(local_invocation_id) v:vec3u,
               @builtin(num_workgroups) dims:vec3u){
 let job=g.x*2u+g.y;
 if(g.x+1u==dims.x&&g.y==1u){
  let live=atomicLoad(&ranges[16])+atomicLoad(&ranges[17]);
  if(job>=live){return;}
 }
 let size=u32(fieldReach());
 let start=66u*size*size+2u*job;
 let xy=ring25.table[start];
 let tileState=ring25.table[start+1u];
 let base=bitcast<vec2i>(vec2u(xy<<16u,xy))>>vec2u(16u);
 let state=1u+(tileState&1u);
 let grid=vec3u(size,size,1u);
 let a=plotInPatch25(base,tileState>>1u,v,grid,state);
 plantPlot25(a,grid,state);
}
"""


def specialize(w):
    # Share the exact elevation, lens, resident and flower logic across
    # both paths. Only the mapping of GPU threads to patches changes.
    start = w.index('fn findPlot25(')
    end = w.index('@compute', start)
    gate = w[start:end]
    a, b = gate.index(' let center='), gate.index(' let key2=')
    c = gate.index(' // Each centre')
    h = gate.index('  let live=')
    k = gate.index(' }\n workgroupBarrier();')
    tail = gate.index(' let id=base*8')
    common = ('fn patchState25(base:vec2i,tile:u32,reach:f32)->u32{\n' +
              gate[a:b] + gate[c:gate.index(' let reach=')] +
              gate[h:k].replace('  tileActive=0u;', '  var state=0u;').replace('tileActive', 'state') +
              '  return state;\n}\n')
    common += (gate[:a] + gate[b:c] + ''' if(v.x+v.y==0u){tileActive=patchState25(base,tile,fieldReach());}
 workgroupBarrier();
 if(tileActive==0u){return Plot();}
 return plotInPatch25(base,tile,v,grid,tileActive);
}
fn plotInPatch25(base:vec2i,tile:u32,v:vec3u,grid:vec3u,state:u32)->Plot{
 let reach=fieldReach();
''' + gate[tail:].replace('tileActive', 'state'))
    w = w[:start] + common + PREP + w[end:]
    w = once(w, ' let a=findPlot25(g,v,grid);', ''' let a=findPlot25(g,v,grid);
 plantPlot25(a,grid,tileActive);
}
fn plantPlot25(a:Plot,grid:vec3u,state:u32){''')
    return once(w, 'if(tileActive==2u){ground=', 'if(state==2u){ground=')


def apply(s):
    i = s.index('const shader=') + len('const shader=')
    w, n = json.JSONDecoder().raw_decode(s[i:])
    s = s[:i] + json.dumps(specialize(w), ensure_ascii=False) + s[i+n:]

    def edit(marker, replacement):
        nonlocal s
        s = once(s, marker, replacement)

    edit("  kernel('integrateSky',[0,1,12,23,71,72])", """  kernel('shortlist27',[0,44,48,89,90,92]),
  grassKernel26('sowWindow27',[0,44,46,47,48,50,52,53,90]),
  kernel('integrateSky',[0,1,12,23,71,72])""")
    edit('sowWindow25,integrateSky', 'sowWindow25,shortlist27,sowWindow27,integrateSky')
    edit('pass.setBindGroup(0,group);pass.dispatchWorkgroups(...size)};',
         """pass.setBindGroup(0,group);
   if(name==='sowWindow27')pass.dispatchWorkgroupsIndirect(bindings[92].buffer,0);
   else pass.dispatchWorkgroups(...size)};""")
    edit(' function resetNursery(resident,size,capacity,cache25){',
         ''' const grassLaunch27=new Uint32Array([0,2,1,0]);
 let grassBatch27=0;
 function resetNursery(resident,size,capacity,cache25,compact27){''')
    edit('cache25?size*size*264:0', 'cache25?size*size*(compact27?272:264):0')
    edit('if(cache25)sowWindow25.link()', '''if(cache25)sowWindow25.link();
  if(compact27){
   bindings[92]??={buffer:create(16,U.STORAGE|U.INDIRECT)};
   shortlist27.link();sowWindow27.link()
  }''')
    edit('resident21,cache25,clip26){', 'resident21,cache25,clip26,compact27=false){')
    edit('+8*cache25+16*clip26;', '+8*cache25+16*clip26+32*compact27;')
    edit('if(changed)resetNursery(resident,size,capacity,cache25);',
         'if(changed)resetNursery(resident,size,capacity,cache25,compact27);')
    edit('if(a.count)(cache25?sowWindow25:sowWindow21)', '''if(a.count&&compact27){
      q.writeBuffer(bindings[92].buffer,0,grassLaunch27);
      shortlist27(cp,a.count);
      sowWindow27(cp,clip26)
     }else if(a.count)(cache25?sowWindow25:sowWindow21)''')
    edit('   cp.end();\n  }else if(sampleSerial===listSerial)', '''   cp.end();grassBatch27=grassBlocks21;
  }else if(sampleSerial===listSerial)''')
    edit('const version=cacheVersion,serial=listSerial;', 'const version=cacheVersion,serial=listSerial,candidates=grassBatch27;')
    edit('    if(version===cacheVersion){sampleSerial=serial;grassStats={culledBlades26:', '''    const groups=compact27?2*Math.ceil((words[16]+words[17])*.5):candidates;
    if(version===cacheVersion){sampleSerial=serial;grassStats={
     grassCandidates27:candidates,grassGroups27:groups,grassSkipped27:candidates-groups,culledBlades26:''')
    edit('  const readGrass=sowField(', '''  const grass27=soil25&&g.grass27===1;
  const readGrass=sowField(''')
    edit('resident21,soil25,g.grass26!==0);', 'resident21,soil25,g.grass26!==0,grass27);')
    edit('   grass26:+(g.grass26!==0),', '   grass27:+grass27,grass26:+(g.grass26!==0),')
    edit('...(grassReused?{soilFills25:0,', '...(grassReused?{grassCandidates27:0,grassGroups27:0,grassSkipped27:0,soilFills25:0,')
    return s
