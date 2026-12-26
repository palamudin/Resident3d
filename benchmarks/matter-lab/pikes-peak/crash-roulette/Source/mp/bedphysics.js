// Contact Bed in road coordinates. The original signed rut and film pages
// remain the networked collision surface. A bounded cache retains the split
// between pore collapse, exported solids and signed clast motion locally.
const bedMemory=(()=>{
 const stats={sweeps:0,cells:0,loads:0,samples:0,bytes:0,movedL:0,bankedL:0,collapsedL:0,stones:0};
 const unitMM=[0,.15,0,0,0,0,65/127,65/127,0,0,117/127,117/127,2/127,2/127];
 const tiles=new Map(),dirty=new Map(),cap=2048,slab=32*32*5;
 let serial=1,epoch=1,last=-1,lastPage,active=0;
 // Keep two 120 Hz sweeps per wheel for the 60 Hz air reader. Sequence
 // numbers distinguish no local solver (e.g. a peer) from exhausted stock.
 let wheel,flux=new WeakMap();
 function airFor(w){return flux.get(w)}
 const key=(b,j)=>b*16384+16+(j>>5);
 const pageKey=(b,i,j)=>key(b,j)*16+(i>>5);
 function clear(b){
  flux=new WeakMap();
  if(b===undefined)tiles.clear();
  else for(const k of tiles.keys())if(Math.floor(k/262144)===b)tiles.delete(k);
  stats.bytes=tiles.size*slab;last=-1;dirty.clear();epoch=++serial
 }
 // A received absolute strip invalidates transient detail. The next shader
 // upload reconstructs settlement and bank depth from the authoritative bytes.
 function incoming(b,j){
  if(!unitMM[b])return;
  // Packets touch eight rows. Preserve neighbouring local paths even if
  // they share this cache page with a remote wheel.
  const a=(j&31)<<5;
  for(let i=0;i<(b===1?512:256);i+=32){
   const t=tiles.get(pageKey(b,i,j));
   if(t){t.cell.fill(0,a,a+256);t.rest.fill(0,a,a+256)}
  }
  stats.bytes=tiles.size*slab;last=-1;dirty.set(key(b,j),++serial)
 }
 function page(i,j){
  const h=pageKey(active,i,j);
  if(h===last)return lastPage;
  last=h;
  let t=tiles.get(h);
  if(!t){
   if(tiles.size===cap){
    const oldest=tiles.keys().next().value;
    t=tiles.get(oldest);tiles.delete(oldest);
    dirty.set(Math.floor(oldest/16),serial);
    t.cell.fill(0);t.rest.fill(0)
   }else{
    t={cell:new Uint32Array(1024),rest:new Int8Array(1024)};
    stats.bytes+=slab
   }
   tiles.set(h,t)
  }
  return lastPage=t
 }
 function bank(g){return coating.mode<2?+g:coating.mode*2+Number(g)}
 function stamp(j0,j1,g){
  const b=bank(g);
  let n=epoch;
  for(let j=j0>>5;j<=(j1>>5);j++)n=Math.max(n,dirty.get(b*16384+16+j)||0);
  return n*16+b
 }
 // Prepack idle or remote cells once. Use the same order as rgba8unorm.
 const neutral=0x800000,winter=new Uint32Array(257);
 const colors=unitMM.map((step,b)=>Uint32Array.from({length:256},(_,i)=>{
  const cut=i-128,pack=lim(cut/(b===1?100:127));
  const heap=cut<0?Math.round(Math.min(255,-cut*step*6.375)):0;
  return neutral|Math.round(pack*255)|(Math.round(pack*168)<<8)|(heap<<24)
 }));
 // One cached view per upload array. Blocks with no pressure use zero
 // work for winter; gravel can also include restored tracks from disk.
 let prior,rgba;
 const le=new Uint8Array(new Uint32Array([1]).buffer)[0]===1;
 function fill(out,i0,j0,w,h,g){
  const b=bank(g),lut=colors[b],grit=b===1,n=grit?512:256;
  if(prior!==out){
   prior=out;rgba=le&&!(out.byteOffset&3)?new Uint32Array(out.buffer,out.byteOffset,out.byteLength>>2):new Uint32Array(w*h)
  }
  stats.samples+=w*h;
  const src=i0+256,start=Math.max(0,src),stop=Math.min(512,src+w);
  if(start!==src||stop!==src+w)rgba.fill(neutral);
  const half=+!grit,lo=start>>half,hi=grit?stop:(stop>>1)+1;
  let p=0;
  winter[256]=neutral;
  for(let j=j0;j<j0+h;j++){
   const bytes=grit?rdata:unitMM[b]&&coating.page(b,j>>3)?.bytes;
   const line=grit?(j+preGrid)*rw:(j&31)<<8,end=p+w;
   if(!bytes||line<0||line>=bytes.length||start>=stop){rgba.fill(neutral,p,end);p=end;continue}
   const row=(j&31)<<5,dst=grit?rgba:winter,off=grit?p-src:0;
   for(let x=lo;x<Math.min(n,hi);){
    const cell=tiles.get(pageKey(b,x,j))?.cell,limit=Math.min(n,hi,(x|31)+1);
    if(!cell){
     for(;x<limit;x++)dst[off+x]=lut[bytes[line+x]]
    }else{
     for(;x<limit;x++){
      const q=cell[row+(x&31)],u=lut[bytes[line+x]];
      dst[off+x]=q?(u&0xff000000)|((q>>>8)&0xffff00)|(q>>>4&255):u
     }
    }
   }
   if(!grit){
    // Winter pages have half as many columns. Interpolate each channel
    // independently at the odd stations, without introducing byte carries.
    const offset=p-src;
    for(let i=start;i<stop;i++){
     const a=winter[i>>1],r=winter[(i>>1)+1];
     rgba[offset+i]=i&1?(a&r)+(((a^r)&0xfefefefe)>>>1):a
    }
   }
   p=end
  }
  if(!le||(out.byteOffset&3)){
   for(let i=0;i<p;i++){
    const c=rgba[i];out[4*i]=c;out[4*i+1]=c>>>8;out[4*i+2]=c>>>16;out[4*i+3]=c>>>24
   }
  }
 }
 // Depth, pore volume, compression and anchored fraction from Contact Bed.
 // The two winter depths follow the fitted road layers.
 const params={
  1:[16,.61,.44,.47,.25,.67,.49,.18,.29],
  3:[86,1.86,1.65,.21,.13,.174,.77,.064,.14],
  5:[150,1.86,1.65,.21,.13,.174,.77,.064,.14],
  6:[1.9,.54,.42,.58,.19,.49,.38,.029,.13]
 };
 const lobes=new Float64Array(4096*3);
 let left,right,wl,wr,len,scale,grain,clearance,consolidate,bulkFree,bulk0,crush,
     stress,sideBias,loose,entrain,slip,orientation,area,minRow,maxRow;
 function begin(b,w,side,travel,shear){
  wheel=w;
  active=b;scale=unitMM[b];grain=b===1;
  const [depth,pores,drop,c0,heap,c,gain,rolling,scrub]=params[grain?1:b>>1];
  const drift=lim((w.sideSpeed||0)/8,-1,1);
  slip=lim(Math.max(shear,Math.abs(side),Math.abs(w.kappa||0)*1.65));
  sideBias=lim(side+.54*drift*Math.sign(travel),-1,1);orientation=Math.sign(travel)||1;
  bulk0=1+pores-c0*drop;bulkFree=1+pores-heap*drop;crush=drop*(1-c0);
  clearance=depth/bulk0;consolidate=gain*(1.11-.34*c0);
  loose=c;entrain=rolling+scrub*slip;
  stress=lim(w.load/3250,0,1.96);
  area=(grain?.025:.05)/12;
  left=right=wl=wr=len=0;minRow=Infinity;maxRow=-Infinity;
  stats.sweeps++;serial++;
  // Reversing engine torque reverses the throw along the sweep. Shift
  // only the deposition kernel so no patch sinks before the tyre arrives.
  return orientation*lim((w.kappa||0)*5,-1,1)*(.010+.0275*slip)
 }
 function mark(j){
  minRow=Math.min(j,minRow);maxRow=Math.max(j,maxRow)
 }
 function edge(i,j,weight){
  if(Math.abs(weight)<1e-7||len>=lobes.length)return;
  if(weight<0)wl-=weight;else wr+=weight;
  lobes[len++]=i;lobes[len++]=j;lobes[len++]=weight
 }
 // Pressure is the integral across this sweep. Use fractions of the remaining
 // stock so 120 Hz contacts cannot export the same grains on consecutive ticks.
 function press(i,j,old,pressure,soft,crumb,side,limit){
  if(!(pressure>1e-7))return old;
  const t=page(i,j),idx=((j&31)<<5)+(i&31),q=t.cell[idx];
  const approx=lim(old/(grain?100:127));
  let c=q?(q&4095)/4095:approx;
  let loss=q?((q>>>12)&4095)/4095:.66*approx;
  const lateral=q?(q>>>24)-128:0;
  const start=old+t.rest[idx]/127;
  const weight=pressure*stress*soft;
  const remaining=Math.max(0,limit-start)*scale;
  if(remaining<1e-6)return old;
  const reserve=loose*(.80+.30*crumb);
  const dc=(1-c)*(-Math.expm1(-weight*consolidate));
  const rate=entrain*(.62+.82*crumb)*(.29*weight+.71*dc/consolidate);
  const dl=(1-loss)*(-Math.expm1(-rate/reserve));
  const pores=dc*crush*clearance*(1-loss*reserve);
  const moved=dl*reserve*clearance;
  const depth=pores+moved*(bulk0-crush*(c+dc));
  const take=Math.min(1,remaining/Math.max(1e-8,depth));
  const mm=take*moved;
  const bias=lim(.5+.39*side+.43*sideBias);
  left+=mm*(1-bias);right+=mm*bias;
  c+=dc*take;loss+=dl*take;
  const projected=start+take*depth/scale;
  const next=Math.round(projected);
  t.rest[idx]=Math.round((projected-next)*127);
  let shift=lateral;
  if(grain){
   const sign=Math.sign(side+.8*sideBias)*orientation;
   const kick=weight*(.19+.84*slip)*(.38+crumb);
   shift=lim(Math.round(lateral+sign*80*kick*(1-.86*loss)),-127,127);
   if(Math.abs(shift)>32&&Math.abs(lateral)<=32)stats.stones++
  }
  t.cell[idx]=Math.round(4095*c)|(Math.round(4095*loss)<<12)|((shift+128)<<24);
  stats.cells++;stats.movedL+=area*mm;stats.collapsedL+=area*take*pores;
  mark(j);return next
 }
 // Redistribute only solid exported by the patch. Each side integrates its
 // own deposited load; material beyond the shoulder or bank cap leaves as spray.
 function finish(map,rev,blank){
  let first=Infinity,lastRow=-Infinity,bankRight=0;
  const before=stats.bankedL;
  const l=wl>0?left/wl:0,r=wr>0?right/wr:0;
  for(let k=0;k<len;k+=3){
   const i=lobes[k],j=lobes[k+1],wt=lobes[k+2];
   const displaced=wt<0?-wt*l:wt*r;
   if(displaced<=0)continue;
   let pg=grain?null:map.get(j>>5);
   const offset=grain?(j+preGrid)*rw+i:((j&31)<<8)+i;
   const bytes=grain?rdata:pg?.bytes,old=(bytes?.[offset]??128)-128;
   if(old>0)continue;
   const a=((j&31)<<5)+(i&31),t=page(i,j);
   const mm=old+t.rest[a]/127;
   // The signed wire range is [-40,112] gravel, [-89,127] winter.
   const added=Math.min(displaced,Math.max(0,(mm+(grain?40:89))*scale/bulkFree));
   if(!added)continue;
   const value=mm-added*bulkFree/scale;
   const next=Math.round(value);
   t.rest[a]=Math.round((value-next)*127);
   stats.bankedL+=area*added;
   if(wt>0)bankRight+=added;
   if(next===old)continue;
   if(grain){rdata[offset]=128+next;first=Math.min(first,j);lastRow=Math.max(lastRow,j)}
   else{
    if(!pg){pg={bytes:blank.slice(),rev,bank:map,key:j>>5,rainAge:0};map.set(pg.key,pg)}
    pg.bytes[offset]=128+next;pg.rev=rev
   }
   mark(j)
  }
  let q=flux.get(wheel);
  if(!q){
   q={seq:0,bank:0,moved:0,net:0,right:0,outR:0,prev:0,prevNet:0,prevR:0,prevOutR:0};
   flux.set(wheel,q)
  }
  const same=q.bank===active;
  q.prev=same?q.moved:0;q.prevNet=same?q.net:0;
  q.prevR=same?q.right:0;q.prevOutR=same?q.outR:0;
  q.seq++;q.bank=active;q.moved=(left+right)*area;q.right=right*area;
  q.net=Math.max(0,q.moved-(stats.bankedL-before));
  q.outR=lim((right-bankRight)*area,0,q.net);
  if(first<=lastRow)markRange(first+preGrid,lastRow+preGrid);
  for(let k=minRow>>5;minRow<=maxRow&&k<=(maxRow>>5);k++)dirty.set(active*16384+16+k,serial)
 }
 // Response uses the shared signed collision height, including after joining
 // a room or reloading saved tyre tracks. The finer channels are visual detail.
 function feel(p,w,g){
  const b=bank(g);
  if(!unitMM[b]||w.lost)return;
  stats.loads++;
  const grit=b===1,ice=b>=12,pressure=grit?(p.cut/.015):p.sweep;
  const c=lim(pressure),pile=lim((grit?Math.max(0,-p.dirtBed):p.heap||0)/(ice?.0006:grit?.006:.016));
  if(!c&&!pile)return;
  p.grip*=1+(grit?.038:ice?-.055:.021)*c-(grit?.094:ice?.048:.12)*pile;
  p.extraDrag+=(grit?.15:ice?.016:.35)*pile;
  p.rough=lim(p.rough*(1-.21*c)+.08*pile);
  if(grit)p.fines=lim(p.fines*(1-.21*c)+.17*pile)
 }
 return {begin,press,edge,finish,feel,stats,fill,stamp,clear,incoming,airFor}
})();
