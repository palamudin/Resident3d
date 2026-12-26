from pathlib import Path
def apply(s):
    def edit(a,b):
        nonlocal s
        assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
    a=' function render(view,w,h,car,cam,gravel,time,dt,record){'
    edit(a,Path(__file__).with_suffix('.js').read_text()+a)
    edit('bedOnly22,road24,bed24])pass.link();','bedOnly22,road24,bed24])pass.link();relinkLab24();')
    edit('   if(mirrorView)cabin.link();','   relinkLab24();if(mirrorView)cabin.link();')
    edit('  let roadVisible23=0,','  let labOrder24=-1,labCount24=0;\n  let roadVisible23=0,')
    edit("   if(isolate)pass=resumeScene(pass,underWheel.live?'columns':'fine');","""   let commands24=null,band24=underWheel.live?1:0;
   if(isolate&&path24&&lab24&&prof.job?.settings?.lab24){
    const seq=prof.samples24=(prof.samples24??-1)+1;
    if(seq%20===0){
     commands24=[];labOrder24=(seq/20)%16;
     pass.end()
    }
   }
   if(isolate&&!commands24)pass=resumeScene(pass,underWheel.live?'columns':'fine');""")
    a="   (underWheel.live?columnPass22:roadPass22).use(pass);pass.setIndexBuffer(fineIndex,'uint32');"
    edit(a,"   if(!commands24){"+a.strip()+"}")
    edit('    pass.drawIndexed(indices,n,first,base,tile);', '    if(commands24)commands24.push(band24,indices,n,first,base,tile);\n    else pass.drawIndexed(indices,n,first,base,tile);')
    edit("    if(isolate){pass=resumeScene(pass,'fine');pass.setIndexBuffer(fineIndex,'uint32')}\n    roadPass22.use(pass);","""    band24=0;
    if(!commands24){
     if(isolate){pass=resumeScene(pass,'fine');pass.setIndexBuffer(fineIndex,'uint32')}
     roadPass22.use(pass)
    }""")
    a='   if(deferGround&&earlyTerrain21)submitGround21();'
    edit(a,"""   if(commands24){
    labCount24=commands24.length/6;
    if(labCount24)runLab24(enc,timing,commands24,w,h,labOrder24);
    // Replay once into the real scene. Never present an unlit test image.
    pass=enc.beginRenderPass({label:'Pixel lab / production road',timestampWrites:timing.stamp('labScene'),
     colorAttachments:[{view:color.createView(),loadOp:'load',storeOp:'store'}],
     depthStencilAttachment:{view:depth.createView(),depthLoadOp:'load',depthStoreOp:'store'}});
    replay24(pass,commands24,[road24,bed24])
   }
"""+a)
    edit('   path24:+path24,ownership23:', '   labOrder24,labCount24,path24:+path24,ownership23:')
    edit('return {render,dust,prepareWeather,releaseStill,stopWorkers:', 'return {render,dust,prepareWeather,releaseStill,prepareLab24,releaseLab24,stopWorkers:')
    return s
