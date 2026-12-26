"""Keep the lens-local displacement cache and car materials on the occupied bed."""
def apply(s):
    def edit(old,new,n=1):
        nonlocal s
        assert s.count(old)==n,(old,s.count(old))
        s=s.replace(old,new)
    # No new buffers or dispatches. The optional 4 m x 6.4 m tile window
    # follows the focus car. Only fragments belonging to this bank read it.
    edit('function bank(g){return coating.mode<2?+g:coating.mode*2+Number(g)}',
         'function bank(g,m=coating.mode){return m<2?+g:m*2+Number(g)}')
    edit('function stamp(j0,j1,g){\nconst b=bank(g);','function stamp(j0,j1,g,m){\nconst b=bank(g,m);')
    edit('function fill(out,i0,j0,w,h,g){\nconst b=bank(g),','function fill(out,i0,j0,w,h,g,m){\nconst b=bank(g,m),')
    edit('const m=coating.mode,kind=m===3||m===5?3:', '''const key22=car.localKey22;
if(key22!=null)gravel=!!(key22&1);
const m=key22==null?coating.mode:key22>>1,kind=m===3||m===5?3:''')
    edit('const stamp=bedMemory.stamp(j0,j0+H-1,gravel);','const stamp=bedMemory.stamp(j0,j0+H-1,gravel,m);')
    edit('bedMemory.fill(bytes,i0,j0,W,H,gravel);','bedMemory.fill(bytes,i0,j0,W,H,gravel,m);')
    edit('if(this.live&&a===x0&&b===z0&&revision===stamp)return 0;', '''const layer22=key22==null?0:key22+1;
if(this.live&&a===x0&&b===z0&&revision===stamp&&region[3]===layer22)return 0;''')
    edit('if(reset||a!==x0||b!==z0){\nx0=a;z0=b;region.set([a,b,kind,0]);','if(reset||a!==x0||b!==z0||region[3]!==layer22){\nx0=a;z0=b;region.set([a,b,kind,layer22]);')
    edit('&&zone.band==0.){','&&select(zone.band==0.,windowBed.w==pressureLayer+1,windowBed.w>0)){',2)
    edit('smoothstep(0.,1.2,zone.edge)','smoothstep(0.,1.2,abs(zone.edge))',2)
    # Reuse the fractional part of the shadow tile, always below 0.5.
    # Bit zero marks a local surface, 1–4 hold the body key and 5–8
    # the wheel base bits. Zero in ordinary driving and replay controls.
    edit(' function stageGrid(car,list,view,height){',''' function tyreFlags22(c){
  if(c.localKey22==null||!coating.wave22)return 0;
  let mask=1|(c.localKey22<<1);
  for(let i=0;i<4;i++)mask|=((c.wheels[i].waveKey22??c.localKey22)&1)<<(5+i);
  return mask/1024
 }
 function stageGrid(car,list,view,height){''')
    edit('frame[182]=0;frame[183]=car.s;', 'frame[182]=tyreFlags22(car);frame[183]=car.s;')
    edit('b[182]=a.tile;', 'b[182]=a.tile+tyreFlags22(c);')
    edit('fn reliefAt(t:vec2f)->vec4f{return roadLayer(t,C.up.w);}',r'''fn contactBits22()->u32{return u32(fract(C.grid.z)*1024.);}\nfn bodyBase22()->f32{let flags=contactBits22();return select(C.up.w,f32((flags>>1u)&1u),flags!=0u);}\nfn reliefAt(t:vec2f,w:i32)->vec4f{let flags=contactBits22();let g=select(C.up.w,f32((flags>>u32(4+w))&1u),flags!=0u);return roadLayer(t,g);}''')
    edit('reliefAt(track).w','reliefAt(track,w).w')
    a=s.index(' let dust=sat(max(C.up.w,C.extra.w));')
    b=s.index('fn talusRelief(',a)
    edit(s[a:b],s[a:b].replace('C.up.w','bodyBase22()').replace('C.wx.x==1.||mud','select(C.wx.x==1.,((contactBits22()>>2u)&7u)==1u,contactBits22()!=0u)||mud'))
    # Survey markers are drawn on the actual surface below each end.
    edit(''' const floor=r.cover===5?.145:r.cover===4?.075:.043;
 function stripe(u,v,x,w,color){
  quad(point(u,x-w,floor),point(u,x+w,floor),point(v,x+w,floor),point(v,x-w,floor),color)''',
         ''' function floor22(u,x){
  const m=r.wave22?coating.waveKey22(u,x,0)>>1:r.cover;
  return m===5?.145:m===4?.075:.043
 }
 function stripe(u,v,x,w,color){
  const h=floor22(u,x),k=floor22(v,x);
  quad(point(u,x-w,h),point(u,x+w,h),point(v,x+w,k),point(v,x-w,k),color)''')
    return s
