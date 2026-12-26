"""Generate the R25 water path beside the R24 reference.

Each face is owned by its left or upper cell. Once both forward faces
have run, nobody in this page will read the source cell again. Apply
rain exchange, drainage, foam decay and encoding directly at that point.
"""
from pathlib import Path

def _edge25(velocity, neighbour, neighbour_bed, depth, foam, step):
    # Inline both face directions. Keep R24's FP64 expression order and f32
    # stores, including the reload between consecutive transfers.
    return f"""
     const h={neighbour},b2={neighbour_bed};
     const a=d[k],b={depth}[h],diff=a-b,speed={velocity}[k];
     if(Math.abs(diff)>=.0004||Math.abs(speed)>=.0001){{
      const left=b1+a,right=b2+b;
      const sea=Math.max(.02,Math.min(b1,b2)+.5*(a+b));
      const q=lim((speed+.00981*{step}*sea*diff)*(Math.min(left,right)<.34?.50:.88),-2.6,2.6);
      const sent=lim(q*{step},-Math.min(right-.054,maxRise-a),Math.min(left-.054,maxRise-b));
      d[k]=a-sent;{depth}[h]=b+sent;{velocity}[k]=sent/{step};
      if(Math.abs(sent)>=.002&&(foam[k]|{foam}[h]))carry25(foam,k,{foam},h,sent,left,right)
     }}"""

def apply(s):
    def edit(before,after):
        nonlocal s
        assert s.count(before)==1,(before[:90],s.count(before))
        s=s.replace(before,after)
    edge_x=_edge25("u","k+1","base[h]||bed(p,f,i+1,j,h)","d","foam","sx")
    edge_y=_edge25("v","(k+256)&8191","otherBase[h]||bed(below,other,i,j+1,h)","otherD","otherFoam","sy")
    impl=Path(__file__).with_suffix('.js').read_text().replace('// FACE_X',edge_x).replace('// FACE_Y',edge_y)
    a=' return {level,rest,sweep,clear,consume,land,get profile(){return profile},setProfile,begin,'
    edit(a,impl+a+'\n  advance25,stats25,resetStats25,')
    # localRain handles arbitrary droplet positions. Only update(), finish()
    # and decay visit the exact 5 cm by 1/12 m grid. A signature on every
    # cached row invalidates it on the next tick, including a skipped render.
    edit(" function waveKey22(s,x,k,c){", " function waveKey22(s,x,k,c,curve25){")
    edit("  const p=at(road(s),x),u=delta22(p,a),b=a.prev;",
         "  const p=at(curve25||road(s),x),u=delta22(p,a),b=a.prev;")
    edit(' function localRain(s,x,g){', """ // 33 contiguous rows per hydraulic step (including the lower halo).
 const wetRows25=Array.from({length:64},()=>({s:0,t:-1,bank:-1,line:null,mask:new Uint8Array(256)}));
 let wetTick25=0;
 function wetCell25(s,x,g){
  const row=wetRows25[Math.round(s*12)&63],bank=g?3:2;
  if(row.t!==wetTick25||row.s!==s||row.bank!==bank){
   row.s=s;row.t=wetTick25;row.bank=bank;row.line=road(s);row.mask.fill(0)
  }
  const i=Math.round(x*20)+128;
  if(!row.mask[i])row.mask[i]=waveKey22(s,x,bank,null,row.line)===bank?2:1;
  return row.mask[i]===2
 }
 function localRain(s,x,g){""")
    edit('  const phase=roadWater.begin(dt);',"""  const phase=roadWater.begin(dt);
  const active25=!wave?null:globalThis.residentWater25!==false?wetCell25:localRain;
  wetTick25++;""")
    edit('if(split&&waveKey22((p.key*32+(k>>8))/12,((k&255)-128)*.05,bank)!==bank)',
         'if(split&&!active25((p.key*32+(k>>8))/12,((k&255)-128)*.05,bank===3))')
    edit('''    if(roadWater.update(p,wave?localRain:null,split)){
     roadWater.finish(p,split?localRain:null);''','''    if(roadWater.advance25(p,active25,split)){''')
    return s
