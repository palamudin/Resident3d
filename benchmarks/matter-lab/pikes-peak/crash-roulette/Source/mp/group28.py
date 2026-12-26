"""Project one sparse, world-anchored wake using the existing HDR and depth targets."""
from pathlib import Path
import json,re
def apply(s):
    def src(path):
        return re.sub(r'(?m)^\s*//[^\n]*\n','',Path(__file__).with_name(path).read_text())
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:105])
        s=s.replace(a,b)
    edit('class RaceAir extends Spray{',src('flow28.js')+'\n'+src('atlas28.js')+'''
globalThis.wakeMode28=+(new URLSearchParams(globalThis.location?.search||'').get('wake28')!=='r27');
class RaceAir extends Spray{''')
    edit('  this.inlet=new AirContacts();','''  this.inlet=new AirContacts();
  this.shared=globalThis.wakeMode28===1;
  globalThis.wakeReset28=()=>{
   this.shared=globalThis.wakeMode28===1;
   this.inlet=new AirContacts();this.clear()
  };''')
    edit('  this.inlet?.clear();this.burstState?.fill(0);','''  this.inlet?.clear();this.burstState?.fill(0);
  this.cloud28?.clear();this.changed28=true;this.inputs28=0;this.hash28=218;
  this.dx28=this.dz28=0;this.mistHeading=0;this.hydroInlet=false;''')
    edit('  if(mode===this.mode)return;', '''  if(this.shared!==(globalThis.wakeMode28===1))globalThis.wakeReset28();
  if(mode===this.mode)return;''')
    edit('  this.hydroInlet=wetJet;', '''  this.dx28=(speed*dx-dz*side)/60;this.dz28=(speed*dz+dx*side)/60;
  this.hydroInlet=wetJet;''')
    edit('  if(!a){this.clipped+=m;return}', '  if(!a){this.rand();this.clipped+=m;return}')
    edit('  this.released+=m;\n  const a=this.freePool.pop();','''  this.released+=m;this.inputs28++;
  let h=this.hash28;
  h=Math.imul(h^(x*1024|0),16777619);
  h=Math.imul(h^(z*1024|0),16777619);
  h=Math.imul(h^(base*1024|0),16777619);
  h=Math.imul(h^Math.round(m*1e8),16777619);
  h=Math.imul(h^(slot*5+mat),16777619);
  h=Math.imul(h^(vx*1024|0),16777619);
  h=Math.imul(h^(vy*1024|0),16777619);
  this.hash28=Math.imul(h^(vz*1024|0),16777619)>>>0;
  if(this.shared){
   this.rand();
   this.cloud28??=new Wake28();
   this.cloud28.add(x,base,z,vx,vy,vz,gx,gz,slot,mat,m,low,lift,row,wx,wy,wz,sx,sz,this.dx28||0,this.dz28||0);
   this.changed28=true;return
  }
  const a=this.freePool.pop();''')
    edit('  this.addAir(p[0],p[1]-.085', '  this.dx28=this.dz28=0;this.addAir(p[0],p[1]-.085')
    edit('   if(this.air.length){\n    const start=performance.now();\n    this.advanceAir(dt*2);','''   if(this.shared?this.cloud28?.count:this.air.length){
    const start=performance.now();
    if(this.shared){
     this.cloud28.step(dt*2,this.flow,car);
     this.changed28=true;
     this.expired=this.cloud28.expired;this.clipped=this.cloud28.lost
    }else this.advanceAir(dt*2);''')
    edit('  const count=showAir?dust.air.length:0,dustDiv=', '''  const joined28=dust.mode===2&&dust.shared;
  const count=showAir?(joined28?dust.cloud28?.count||0:dust.air.length):0,dustDiv=''')
    edit('  const fieldMode=g.wake!==0;', '''  const fieldMode=g.wake!==0;
  if(joined28&&count&&dust.changed28){
   dust.atlas28??=new Atlas28();dust.atlas28.rebuild(dust.cloud28);
   dust.changed28=false
  }''')
    edit('  const substep=phase;\n  result.study=', '''  const substep=phase;
  const grouped=result.grouped=spray.mode===2&&spray.shared;
  const items=grouped?spray.atlas28.list:spray.air;
  result.study=''')
    edit('for(let k=0;k<spray.air.length;k++){\n   const a=spray.air[k]', 'for(let k=0;k<items.length;k++){\n   const a=items[k]')
    edit('   const close=amount>.0005;', '   const close=!grouped&&amount>.0005;')
    edit('   if(close)front=n;else back=n;', '''   if(grouped){
    out[n-16]=a.seed;
    out[n-8]=Math.max(0,a.x0);out[n-7]=Math.max(0,a.y0);out[n-6]=Math.max(0,a.z0);
    out[n-4]=Math.min(8,a.x1);out[n-3]=Math.min(8,a.y1);out[n-2]=Math.min(8,a.z1)
   }
   if(close)front=n;else back=n;''')
    edit(' const [sun,far,near,resolve,fringe]=await Promise.all([',''' const page=d.createTexture({label:'Wake volume',size:[96,96,288],dimension:'3d',format:'rg8unorm',usage:GPUTextureUsage.TEXTURE_BINDING|GPUTextureUsage.COPY_DST});
 bindings[93]=page.createView();
 const [sun28,mass28,sun,far,near,resolve,fringe]=await Promise.all([
  build('sun28VS','sun28FS',[0,2,65,93],add),
  build('mass28VS','mass28FS',[0,1,2,6,7,9,12,28,56,65,68,69,93],add),''')
    edit('sun.link();\n let image,ranges,depth,stale=true;','sun.link();sun28.link();\n let image,ranges,depth,stale=true;')
    edit('  f[132]=+data.study;', '''  data.upload28=0;
  if(data.grouped&&data.sources&&dust.atlas28.staged){
   const a=dust.atlas28;
   q.writeTexture({texture:page},a.grid.subarray(0,a.last),{bytesPerRow:192,rowsPerImage:96},[96,96,a.last/9216]);
   data.upload28=a.last*2;data.bytes+=data.upload28;a.staged=false
  }
  f[132]=data.grouped?2:+data.study;''')
    edit('  if(stale){far.link();resolve.link();', '  if(stale){mass28.link();far.link();resolve.link();')
    edit("  sun.draw(enc,timer,'wakeSun',bindings[69],bins.sources);\n  far.draw(enc,timer,'wakeFar',bindings[66],bins.sources);", """  if(bins.grouped){
   sun28.draw(enc,timer,'wakeSun',bindings[69],bins.sources*8);
   mass28.draw(enc,timer,'wakeFar',bindings[66],bins.sources*16)
  }else{
   sun.draw(enc,timer,'wakeSun',bindings[69],bins.sources);
   far.draw(enc,timer,'wakeFar',bindings[66],bins.sources)
  }""")
    edit("  prof?.mark('wakePrep');", """  const vol28=joined28&&count?dust.atlas28:null;
  globalThis.wakeStats28={
   grouped28:+joined28,wakeCells28:count,wakeVisible28:field?.sources||0,wakeBricks28:vol28?.list.length||0,
   wakeSlabs28:joined28?(field?.sources||0)*16:0,wakeGridBytes28:field?.upload28||0,wakeOverflow28:vol28?.overflow||0,
   wakeKg28:joined28?vol28?.kg||0:dust.released-dust.expired-dust.clipped,
   wakeInput28:dust.released,wakeLost28:dust.clipped,wakeAge28:vol28?.age||0,wakeStep28:dust.stepId,
   wakeInputs28:dust.inputs28,wakeInputHash28:dust.hash28
  };
  prof?.mark('wakePrep');""")
    edit("wakeCulled:fieldMode?count-(field?.sources||0)", "wakeCulled:fieldMode?(vol28?.list.length??count)-(field?.sources||0)")
    edit("renderer.dust.air.length);","(globalThis.wakeStats28?.wakeCells28??renderer.dust.air.length));")
    # Don't sample past the silhouette for the new optical rim. Whole
    # field sunward gradient was calculated in mass28FS, before clipping.
    i=s.index('const shader=')+len('const shader=')
    w,n=json.JSONDecoder().raw_decode(s[i:])
    assert 'let outside=momentAt(v.uv+du);' in w
    w=w.replace('let outside=momentAt(v.uv+du);','var outside=m;if(C.wakeLo.x<1.5){outside=momentAt(v.uv+du);}')
    w+='\n'+src('volume28.wgsl')
    s=s[:i]+json.dumps(w,ensure_ascii=False)+s[i+n:]
    return s.replace('R18.1 · Air Study 02','R28 · Grouped wake').replace('2 = R18.1 Air Study 02','2 = R28 grouped wake by default')
