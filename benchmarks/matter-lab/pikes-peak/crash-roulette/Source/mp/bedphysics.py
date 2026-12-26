"""Integrate Contact Bed settlement and transport with the fixed-tick road."""
from pathlib import Path

def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a[:92],s.count(a))
        s=s.replace(a,b)
    def section(a,b,value):
        nonlocal s
        i=s.index(a)
        j=s.index(b,i)
        s=s[:i]+value+s[j:]
    def src(ext):
        return '\n'.join(x.strip() for x in Path(__file__).with_suffix(ext).read_text().splitlines()
                         if x.strip() and not x.strip().startswith('//'))
    edit('const coating=(()=>{',src('.js')+'\nconst coating=(()=>{')
    edit('function clearRuts(){','function clearRuts(){\n bedMemory.clear(1);')
    edit('  swap(snapshot){\n   const old={banks,wetPages,mode};',
         '  swap(snapshot){\n   bedMemory.clear();const old={banks,wetPages,mode};')
    edit('  clear(g){const map=current(g);','  clear(g){bedMemory.clear(mode*2+Number(g));const map=current(g);')
    edit('   if(bank===1){\n    rdata.set(bytes,row*size);', '''   bedMemory.incoming(bank,row*8-(bank===1?preGrid:0));
   if(bank===1){
    rdata.set(bytes,row*size);''')
    # Free-drive peers merge only winning remote samples into each strip.
    edit('   if(b===1){gpu[r]=1;dirtyGPU=true}', """   bedMemory.incoming(b,r*8-(b===1?preGrid:0));
   if(b===1){gpu[r]=1;dirtyGPU=true}""")
    edit(' return {cut,height:bed-d+', ' return {cut,dirtBed:d,height:bed-d+')
    edit('  p.layer=Math.max(0,h);p.sweep=clear;', '  p.layer=Math.max(0,h);p.sweep=clear;p.heap=pr[1]*Math.max(0,-pressure)*apron;')
    edit('        coating.contact(p,station,x,gravel,this.speed);',
         '        coating.contact(p,station,x,gravel,this.speed);bedMemory.feel(p,w,gravel);')
    # Coating sweeps keep the exact fitted footprint width and signed page format.
    edit('   for(let j=Math.ceil(12*(b+Math.min(0,v)-.32));', '''   const cold=mode===3||mode===5||mode===6;
   const throwM=cold?bedMemory.begin(mode*2+Number(g),w,ratio,(u*sf+v*cf)/ds,slip):0;
   for(let j=Math.ceil(12*(b+Math.min(0,v)-.32));''')
    edit('     const force=(1-smooth(.45,1.04,r))*drive*soft*dose;', '''     if(cold){
      if(r>=1.04){
       const d=along+throwM;
       const wt=(1-smooth(.03,.41,Math.abs(r-1.38)))*(wheelCDF(d/.185)-wheelCDF((d-ds)/.185))*soft;
       bedMemory.edge(i,j,Math.sign(side)*wt);continue
      }
      const k=((j&31)<<8)+i,old=page?page.bytes[k]-128:0;
      const value=bedMemory.press(i,j,old,(1-smooth(.43,1.04,r))*dose,soft,hash01(i,j),side/rad,127);
      if(value!==old){
       if(!page){page={bytes:neutral.slice(),rev,bank:d,key:j>>5,rainAge:0};d.set(page.key,page)}
       page.bytes[k]=128+value;page.rev=rev
      }
      continue
     }
     const force=(1-smooth(.45,1.04,r))*drive*soft*dose;''')
    edit('     if(n!==next){page.bytes[k]=next+128;page.rev=rev}\n    }\n   }',
         '     if(n!==next){page.bytes[k]=next+128;page.rev=rev}\n    }\n   }\n   if(cold)bedMemory.finish(d,rev,neutral);')
    # Convert the sweep to solid transport and pore loss; leave the hit test,
    # footprint projection, dirty intervals and networking untouched.
    section('  const m=lim(w.load/700,0,17.999)', '  const strength=trailShear(w,patch)', '')
    section('  // RESPONSE is the original loose-bed profile', '  const extent=width+.26,reach=', '''  const throwM=bedMemory.begin(1,w,-cross,along,strength);
''')
    edit('    let next=old+bedResidue[j];','    let next=old;')
    section('     const packed=-Math.expm1(-dose*pressure*force*soft/hardpan);',
            '     rdata[index]=128+rounded;', '''     next=bedMemory.press(c,z-preGrid,old,pressure*dose,soft,crumb,side/rim,hardpan)
    }else if(old<=0){
     const bias=push*Math.sign(side);
     const spread=.055+.074*crumb+.018*bias;
     const offset=Math.abs(a-rim-.047-.053*crumb-.018*bias);
     if(offset>=spread)continue;
     const d=b+throwM;
     const dose=wheelCDF(d*invLen)-wheelCDF((d-move)*invLen);
     bedMemory.edge(c,z-preGrid,Math.sign(side)*dose*(1-smooth(0,spread,offset))*(.61+.72*crumb))
    }
    const rounded=next;
    if(rounded!==old){
''')
    edit('  }\n }\n if(last>=first)markRange(first,last)', '  }\n  bedMemory.finish();\n }\n if(last>=first)markRange(first,last)')
    return s
