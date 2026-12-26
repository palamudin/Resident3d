from pathlib import Path

def apply(s):
    def edit(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(a,s.count(a))
        s=s.replace(a,b)
    at='function peakVisibilityWorker(){'
    edit(at,Path(__file__).with_suffix('.js').read_text()+at)
    edit('const start=performance.now(),{p,m,wide,back}=q;', '''const start=performance.now(),{p,m,wide,back}=q;
  if(q.space){
   const {out,nodes,leaves}=walkSpace27(k,banks[k],q);
   postMessage({id,out,nodes,leaves,ms:performance.now()-start},[out.buffer]);
   return
  }''')
    # Never allocate a world-sized scratch array for indexed worker queries.
    edit('const src=banks[k],stride=k>=4?6:5,ids=new Uint32Array(src.length/stride);','const src=banks[k],stride=k>=4?6:5;')
    edit('  outer:for(let i=0,j=0;i<src.length;i+=stride,j++){','  const ids=new Uint32Array(src.length/stride);\n  outer:for(let i=0,j=0;i<src.length;i+=stride,j++){')
    edit("new Blob(['(',peakVisibilityWorker.toString()", "new Blob([walkSpace27.toString(),';(',peakVisibilityWorker.toString()")
    edit(' let chosen,jobs=0,work=0,skipped=0,total=0,hits=0,miss=0;', ''' let chosen,jobs=0,work=0,skipped=0,total=0,hits=0,miss=0;
 const trees=[],local=[],kept=[];
 let mailNodes=0,mailLeaves=0,mailJobs=0,selection=0;
 let active=false,visited=0,leaves=0,exact=0,inside=0,refresh=0,front=0,commands=0;
 function install(page,q,out,nn,ll){
  visited+=nn;leaves+=ll;refresh++;
  page.ready=q;page.packed=out
 }
 function indexed(k,p,m,wide,back,id){
  const page=pages[id]||(local[id]??={}),q=page.ready;
  let budget=Infinity;
  if(q&&q.wide===wide&&!!q.m===!!m){
   const a=q.m;
   if(k>=4){
    budget=Math.max(Math.abs(m[12]-a[12]),Math.abs(m[13]-a[13]));
    for(let j=0;j<12;j++)if(a[j]!==m[j]){budget=Infinity;break}
   }else{
    const b=q.p;
    budget=((p[0]-b[0])**2+(p[1]-b[1])**2+(p[2]-b[2])**2)/(k===3?4096:576);
    if(m)for(let i=0;i<24;i+=4){
     if(Math.abs(a[i]*b[0]+a[i+1]*b[1]+a[i+2]*b[2]+a[i+3])>50)continue;
     const x=m[i]-a[i],y=m[i+1]-a[i+1],z=m[i+2]-a[i+2];
     const shift=x*b[0]+y*b[1]+z*b[2]+m[i+3]-a[i+3];
     budget=Math.max(budget,256*(x*x+y*y+z*z),shift*shift/576)
    }
   }
  }
  if(!(budget<=1)){
   // A cut supersedes any older prefetch. Its reply is never allowed to
   // replace a newer foreground page. The buffers remain local to the lane.
   if(page.pending)page.pending.obsolete=true;
   const now={space:1,p:p&&p.slice(),m:m&&m.slice(),wide,back};
   const r=walkSpace27(k,trees[k],now);
   install(page,now,r.out,r.nodes,r.leaves);front++;miss++
  }else{
   hits++;
   if(budget>.40&&page.t&&!page.pending){
    const next=page.pending={space:1,p:p&&p.slice(),m:m&&m.slice(),wide,back};
    try{page.t.postMessage({k,id,q:next})}catch{fail()}
   }
  }
  const list=kept[id]??=[],packed=page.packed,source=src[k];
  skipped+=source.length-packed.length;
  const limit=k===2?157:k===1?(back?390:wide?4600:1460):back?520:wide?4930:4700;
  // A far plane often clears even the largest distance-admitted
  // sphere. Recheck that bound once per view, including changes in FOV.
  let relevant=127;
  if(k<3&&m){
   const extent=limit+(trees[k].nodes[6]||0)+1;
   for(let i=0;i<24;i+=4){
    const d=m[i]*p[0]+m[i+1]*p[1]+m[i+2]*p[2]+m[i+3];
    if(d>0&&d*d>extent*extent*(m[i]**2+m[i+1]**2+m[i+2]**2))relevant^=1<<(i>>2)
   }
  }
  let n=0;
  next:for(let i=0;i<packed.length;i++){
   const cell=packed[i],b=source[cell>>>7];
   let tests=cell&relevant;
   if(tests){
    exact++;
    if(tests&64){
     let reach=limit;
     if(k===0&&!back){
      if(b.cat===1)reach=wide?4930:1200;
      else if(b.cat===2)reach=wide?1100:485
     }
     const d2=(p[0]-b.x)**2+(p[1]-b.y)**2+(p[2]-b.z)**2;
     if(k===2?d2>(reach+b.r)**2:d2>=(reach+b.r)**2)continue;
     tests&=63
    }
    while(tests){
     const bit=tests&-tests,h=4*(31-Math.clz32(bit));
     if(m[h]*b.x+m[h+1]*b.y+m[h+2]*b.z+m[h+3] < -b.r)continue next;
     tests^=bit
    }
   }else if(k<3)inside++;
   list[n++]=b
  }
  list.length=n;return list
 }''')
    edit('    t.onmessage=({data:{id,out,ms}})=>{','    t.onmessage=({data:{id,out,ms,nodes,leaves:ll}})=>{')
    edit('     const source=src[id%6],next=new Array(out.length);','''     if(page.pending.space){
      mailNodes+=nodes;mailLeaves+=ll;mailJobs++;
      if(!page.pending.obsolete){page.ready=page.pending;page.packed=out}
      page.pending=null;jobs++;work+=ms;return
     }
     const source=src[id%6],next=new Array(out.length);''')
    edit('    const t=pool[k%size],stride=k>=4?6:5,data=new Float64Array(src[k].length*stride);','''    const t=pool[k%size];
    if(active){
     t.postMessage({k,data:trees[k]});pages[k]={t};if(k<2)pages[k+6]={t};
     continue
    }
    const stride=k>=4?6:5,data=new Float64Array(src[k].length*stride);''')
    edit(' function begin(option=-1){\n  if(option!==chosen)setup(option);',''' function begin(option=-1,useSpace=false){
  if(useSpace&&!trees.length)for(let k=0;k<6;k++)trees.push(packSpace27(src[k],k));
  if(active!==useSpace||option!==chosen){
   active=useSpace;local.length=0;mailNodes=mailLeaves=mailJobs=0;setup(option)
  }
  visited=mailNodes;leaves=mailLeaves;refresh=mailJobs;
  mailNodes=mailLeaves=mailJobs=selection=exact=inside=front=commands=0;''')
    edit('  total+=original.length;\n  if(!page)return original;', '''  total+=original.length;
  if(k<3)commands+=original.length;
  if(active)return indexed(k,p,m,wide,back,id);
  if(!page)return original;''')
    edit(' function select(k,p,m,wide=false,back=false){',''' function select(k,p,m,wide=false,back=false){
  const t=performance.now(),list=selectRaw(k,p,m,wide,back);
  selection+=performance.now()-t;
  if(!active&&k<3)exact+=list.length;
  return list
 }
 function selectRaw(k,p,m,wide,back){''')
    edit('     const source=src[id%6],next=new Array(out.length);','''     mailLeaves+=src[id%6].length;mailJobs++;
     const source=src[id%6],next=new Array(out.length);''')
    edit('  stats.boundsSkipped=skipped;stats.boundsTotal=total;','''  stats.boundsSkipped=skipped;stats.boundsTotal=total;
  stats.space27=+active;stats.spaceSelectMs27=selection;stats.spaceNodes27=visited;stats.spaceLeaves27=leaves;
  stats.spaceExact27=exact;stats.spaceInside27=inside;stats.spaceRefresh27=refresh;
  stats.spaceFront27=front;stats.spaceGroups27=commands;''')
    edit('  views.begin(g.workers);','  const space27=g.space27===1;views.begin(g.workers,space27);')
    edit('   for(const a of views.select(2,eye)){','   for(const a of views.select(2,eye,views.indexed?fr.viewPlanes:null)){')
    edit('    const d2=(eye[0]-a.x)**2+(eye[1]-a.y)**2+(eye[2]-a.z)**2;', '''    if(!views.indexed){
     const d2=(eye[0]-a.x)**2+(eye[1]-a.y)**2+(eye[2]-a.z)**2;''')
    edit('    if(d2>(a.r+157)**2||!fr.intersectsSphere({center:a,radius:a.r}))continue;', '     if(d2>(a.r+157)**2||!fr.intersectsSphere({center:a,radius:a.r}))continue;\n    }')
    edit(' return {begin,select,close,report}', ' return {begin,select,close,report,get indexed(){return active}}')
    edit('    if(!visible(a,rearPass?520:', '    if(!space27&&!visible(a,rearPass?520:')
    edit('rearPass))if(visible(a,rearPass?390:', 'rearPass))if(space27||visible(a,rearPass?390:')
    return s
