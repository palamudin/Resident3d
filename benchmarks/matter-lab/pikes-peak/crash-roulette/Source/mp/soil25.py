"""R25 exact ground reuse, camera-dependent selection still runs every frame."""
from pathlib import Path
import json
def apply(s):
    pos=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[pos:])
    prefix=Path(__file__).with_suffix('.wgsl').read_text()
    a=w.index(' let d=length(C.eye.xyz-p);',w.index('fn findPlot('))
    prefix+=w[a:w.index('fn emitBlade',a)]
    a=w.index('@compute',w.index('var<uniform> grassPackets21'))
    b=w.index('@group(0) @binding(58)',a)
    kernel=w[a:b].replace('sowWindow21','sowWindow25').replace('sowCells21','sowCells25').replace('findPlot(','findPlot25(').replace('nursery.','ring25.')
    # Revisit grade and distance to the shoulder only when a plant needs
    # generating or extending. Prior roots already contain those results.
    a0=kernel.index(' let grade=dot(a.bed.')
    kernel=kernel[:a0]+''' var ground=a.bed;
 if(tileActive==2u){ground=bedAt(climate);}
'''+kernel[a0:].replace('a.bed','ground')
    # A site on an irregular boundary can have every root valid. Store
    # whether its reserved prefix really needs the per-blade append path.
    hdr='  meadowRoots[start]=vec4u(tag,bitcast<u32>(site.density),count|select(0u,65536u,boundary)|(room<<17u),bitcast<u32>(chance));'
    assert kernel.count(hdr)==1
    kernel=kernel.replace(hdr,'').replace(' var first=0u;\n if(count>0u',' var gaps25=false;\n var first=0u;\n if(count>0u')
    kernel=kernel.replace('  emitBlade(rec,boundary,','  if(rec.w==0u){gaps25=true;}\n  emitBlade(rec,boundary,')
    kernel=kernel.replace(' if(chance>0.){',' if(save){\n'+hdr.replace('65536u,boundary','65536u,gaps25')+'\n }\n if(chance>0.){')
    w=w[:b]+prefix+kernel+w[b:]
    s=s[:pos]+json.dumps(w,ensure_ascii=False)+s[pos+n:]
    def edit(x,y):
        nonlocal s
        assert s.count(x)==1,(x,s.count(x))
        s=s.replace(x,y)
    x="  kernel('sowWindow21',[0,44,46,47,48,50,52,53,54,89]),"
    edit(x,x+"\n  kernel('sowWindow25',[0,44,46,47,48,50,52,53,90,89]),")
    edit('sowWindow21,integrateSky','sowWindow21,sowWindow25,integrateSky')
    edit(' const initArgs=new Uint32Array([18,0,180,0,0,180,0,0,0,0,0,0,0,0,0,0]);',' const initArgs=new Uint32Array([18,0,180,0,0,180,0,0,0,0,0,0,0,0,0,0,0,0]);')
    edit('function resetNursery(resident,size,capacity){','function resetNursery(resident,size,capacity,cache25){')
    edit('bindings[54]={buffer:create(8,U.STORAGE)};', '''bindings[54]={buffer:create(8+(cache25?size*size*264:0),U.STORAGE)};
  // The baseline entry points see only the nursery header. The new
  // entry point binds the same allocation once with the extended layout.
  bindings[90]=bindings[54];''')
    edit('sowCached.link();sowWindow21.link()', 'sowCached.link();sowWindow21.link();if(cache25)sowWindow25.link()')
    edit('function sowField(enc,timing,eye,vp,quality,resident,resident21){','function sowField(enc,timing,eye,vp,quality,resident,resident21,cache25){')
    edit('const mode=quality+4*resident;', 'const mode=quality+4*resident+8*cache25;')
    edit('if(changed)resetNursery(resident,size,capacity);','if(changed)resetNursery(resident,size,capacity,cache25);')
    edit('if(a.count)sowWindow21(cp,8,8,a.count)','if(a.count)(cache25?sowWindow25:sowWindow21)(cp,8,8,a.count)')
    edit('const readGrass=sowField(enc,timing,eye,vp,g.meadow||0,+!!g.resident,resident21);','''const soil25=!!g.resident&&resident21&&g.grass25!==0&&g.soil25!==0&&Math.max(Math.abs(frame[32]),Math.abs(frame[34]))<32000;
  const readGrass=sowField(enc,timing,eye,vp,g.meadow||0,+!!g.resident,resident21,soil25);''')
    edit('grassStats={blades:words[1]','grassStats={soilSerial25:serial,soilFills25:words[16],soilHits25:words[17],blades:words[1]')
    edit('grassReused?{grassRootsBuilt:0','grassReused?{soilFills25:0,soilHits25:0,grassRootsBuilt:0')
    edit('   labOrder24,labCount24,path24:', '   soil25:+soil25,grass25:+(g.grass25!==0),labOrder24,labCount24,path24:')
    return s
