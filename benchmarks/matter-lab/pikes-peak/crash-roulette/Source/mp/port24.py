"""Water v2 integration from the wet road test with per-contact wave ownership."""
import json
import re
from pathlib import Path

def _file(name):
    return Path(__file__).with_name(name).read_text()

def _patch(s,part):
    edits=[]
    for n,key,target in json.loads(_file('install24.'+part+'.json')):
        target=re.sub('%%([^%]+)%%',lambda x:_file(x.group(1)),target)
        i=s.find(key)
        assert i>=0 and s.find(key,i+1)<0,(part,n,key[:110])
        edits.append((i,key,target))
    for i,key,target in sorted(edits,reverse=True):
        assert s[i:i+len(key)]==key,key[:90]
        s=s[:i]+target+s[i+len(key):]
    return s

def shader(wgsl):
    return _patch(wgsl,'wgsl')

def apply(html):
    # Both the renderer and ground workers consume the same signed road pages.
    pre,body=html.split('const shader=',1)
    code,n=json.JSONDecoder().raw_decode(body)
    token='const shader=%%R24BYTES%%'
    html=_patch(pre+token+body[n:],'source')
    def edit(a,b):
        nonlocal html
        assert html.count(a)==1,(a,html.count(a))
        html=html.replace(a,b)
    edit(' function mark(c,base22){',' function mark(c,base22,peer=false){')
    edit('    const solved=mat===1&&hydraulics', '''    const hydraulics=mode===1&&typeof roadWater!=='undefined'&&!roadWater.remote;
    const water=hydraulics?roadWater.consume(w):null;
    const solved=mat===1&&hydraulics''')
    # A peer is visualised from the signed pressure pages it sent. Only
    # cars solved here launch new hydraulic packets or move the local film.
    edit('     if(!race.active){coating.tick(dt);coating.mark(car,gravel)}\n','')
    hook='     renderer.dust.tick(rr.active?rr.focus:car,gravel,dt,elapsed,cam.air===0?-1:cam.graphics.wake);'
    edit(hook,'     if(!race.active){coating.tick(dt);coating.mark(car,gravel)}\n'+hook)
    edit('(!params.size&&!location.hash||params.has(\'wettest\'))',"(params.has('wet')||params.has('wettest'))")
    # A pickup changes the default weather before the front reaches all
    # cars. Continue processing wet pages until their own ground is dry.
    edit('''  if(!wetPages.size)return;
  const wave=wave22;
  if(mode!==1&&(!wave||(wave.old>>1)!==1&&((wave.prev?.old??0)>>1)!==1))return;
  for(const p of wetPages){
   p.rainAge+=dt;if(p.rainAge+1e-9<.25)continue;p.rainAge=Math.max(0,p.rainAge-.25);
   let live=false,split=false,bank=0,edited=false;''','''  const wave=wave22;
  if(mode!==1&&(!wave||(wave.old>>1)!==1&&((wave.prev?.old??0)>>1)!==1)){
   if(rainLive){roadWater.clear();rainLive=false}
   return
  }
  rainLive=true;
  const phase=roadWater.begin(dt);
  roadWater.land(banks,++revision,wetPages,neutral,wave?localRain:null);
  for(const p of wetPages){
   let live=false,split=false,bank=0,edited=false;''')
    edit('''   for(let k=0;k<p.bytes.length;k++){
    let v=p.bytes[k]-128;if(v<=0)continue;''','''   if(p.flow){
    if(dt<1/30&&(p.key&3)!==phase)continue;
    if(roadWater.update(p,wave?localRain:null,split)){
     roadWater.finish(p,split?localRain:null);
     p.rev=p.bank.changed=++revision;continue
    }
    // Once flow expires, discard any outstanding foam in the renderer.
    p.rev=p.bank.changed=++revision
   }
   p.rainAge+=dt;if(p.rainAge+1e-9<.25)continue;p.rainAge=Math.max(0,p.rainAge-.25);
   for(let k=0;k<p.bytes.length;k++){
    let v=p.bytes[k]-128;if(v===0)continue;''')
    edit('v=Math.floor(.91*v);p.bytes[k]=128+v;if(v)live=true','v=Math.trunc(.91*v);p.bytes[k]=128+v;if(v)live=true')
    edit(' let wave22=null;', ''' let wave22=null,rainLive=false;
 function localRain(s,x,g){
  const bank=g?3:2;
  return waveKey22(s,x,bank)===bank
 }''')
    edit('if(mode===1)for(const p of map.values())wetPages.delete(p);', '''if(mode===1){
   roadWater.clear();for(const p of map.values()){wetPages.delete(p);roadWater.free(p)}
  }''')
    # Keep the original neutral layer count for pressure history. The
    # three extra layers are two foam maps and a profile lookup only.
    edit("label:'Weather pressure · 14 road histories',size:[256,4096,17]", "label:'Weather pressure · 14 histories + wet film',size:[256,4096,17]")
    edit(token,'const shader='+json.dumps(shader(code),ensure_ascii=False))
    return html
