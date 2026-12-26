// Only the front that reached this road point owns its tyre imprints.
fn weatherBank(w:vec4f,g:f32)->i32{
 let m=select(select(i32(w.x),6,w.x==2.&&w.y<.006),5,w.w>1.);
 return 2*m+i32(g);
}
fn skinLift(x:f32,s:f32,wx:vec4f,g:f32,layer:i32)->f32{
 if(wx.x<.5){return 0.;}
 pressureLayer=layer;
 let cut=skinSample(x,s);
 if(wx.x==4.&&g<.5){return sealedLift(x,cut,sealedDepth(x,sealedPool(x,s)));}
 let depths=array<vec2f,5>(vec2f(0.),vec2f(.0016,.0015),vec2f(.024,.020),vec2f(.086,.065),vec2f(.016,.043));
 let h=select(depths[u32(wx.x)],vec2f(.004,.002),wx.x==2.&&wx.y<.006);
 let deep=select(0.,.064,wx.w>1.);
 return (h.x+deep)*edgeWeight(x)-cut*(h.y+.82*deep);
}
fn incomingLift(p:vec3f,x:f32,s:f32)->f32{
 let a=skinLift(x,s,C.wx,C.up.w,i32(C.detail.w));
 if(C.waveA.w<=0.){return a;}
 let m=smoothstep(-1.35,1.35,ringDistance(p,C.waveA));
 if(m>=1.){return a;}
 var old=skinLift(x,s,C.beforeA,C.waveData.x,weatherBank(C.beforeA,C.waveData.x));
 if(C.waveB.w>0.){
  let b=skinLift(x,s,C.beforeB,C.waveData.y,weatherBank(C.beforeB,C.waveData.y));
  old=mix(b,old,smoothstep(-1.35,1.35,ringDistance(p,C.waveB)));
 }
 return mix(old,a,m);
}
