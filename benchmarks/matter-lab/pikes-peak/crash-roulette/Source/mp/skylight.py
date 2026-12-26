"""Share each incoming ray across the full set of sky-light receivers."""
from pathlib import Path
import json

def apply(s):
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    w=w[:w.index('@fragment fn integrateSky(')]+Path(__file__).with_suffix('.wgsl').read_text()+w[w.index('fn tableLight('):]
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    def js(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    js("const irradiance=tex(32,4,'rgba16float');bindings[55]=irradiance.createView();",
       """const irradiance=d.createTexture({label:'Local irradiance',size:[32,4],format:'rgba16float',usage:T.STORAGE_BINDING|T.TEXTURE_BINDING});
 bindings[55]=bindings[72]=irradiance.createView();
 bindings[70]=bindings[71]={buffer:create((128*9+128*128)*4,U.STORAGE)};""")
    js("make('fullscreen','integrateSky',null,'bake',[0,1,12,23])","kernel('integrateSky',[0,1,12,23,71,72]),kernel('prepareSkyBasis',[70])")
    js('sowCached,integrateSky]=await ready;', '''sowCached,integrateSky,prepareSkyBasis]=await ready;
 {
  const initial=d.createCommandEncoder();
  const pass=initial.beginComputePass({label:'Static sky response'});
  prepareSkyBasis(pass,1);pass.end();q.submit([initial.finish()])
 }''')
    js("""pass=begin(bindings[55],null,timing?.profile?'skyProbe':'probe');
   integrateSky.use(pass);pass.draw(3);pass.end();drawCount++""", """pass=enc.beginComputePass({label:'Local sky integration',timestampWrites:timing?.stamp(timing.profile?'skyProbe':'probe')});
   integrateSky(pass,1);pass.end()""")
    return s
