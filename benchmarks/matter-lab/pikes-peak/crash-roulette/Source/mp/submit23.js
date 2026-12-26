   const clip23=rearPass?rearFrame:frame;
   const scale23=(rearPass?mirrorColor.height:h)*.0125/clip23[39];
   const row23=402*6;
   function emit23(tile,first,indices,base,dense,n=1){
    pass.drawIndexed(indices,n,first,base,tile);
    drawCount++;roadDraws23++;roadTris21+=indices*n/3;
    if(dense)fullDetail23+=indices*n/3
   }
   function run23(tile,start,n,mask){
    if(!mask||!n)return;
    const level=mask>>8,offsets=roadAtlas23.formats[level],lo=(mask>>4)&15,hi=mask&15;
    if(mask===8)emit23(tile,start*row23*12,n*row23*12,0,true);
    else emit23(tile+start,offsets[lo],offsets[hi]-offsets[lo],0,!level,n)
   }
   function drawVisible23(tile,from,to){
    roadVisible23+=(to-from)/3;
    if(!ownership23){emit23(tile,from,to-from,0,true);return}
    // Contact Bed may start at a quarter metre. Keep partial metres on
    // either side exact. No interval belongs to two material passes.
    const unit=row23*12,begin=Math.ceil(from/unit),end=Math.floor(to/unit);
    if(begin>=end){emit23(tile,from,to-from,0,true);return}
    if(from<begin*unit)emit23(tile,from,begin*unit-from,0,true);
    let start=begin,last=-1;
    for(let j=begin;j<end;j++){
     const mask=roadMask23((tile+j)*12,clip23,scale23,tile+j-24);
     if(mask!==last){
      if(j>start)run23(tile,start,j-start,last);
      start=j;last=mask
     }
    }
    run23(tile,start,end-start,last);
    if(end*unit<to)emit23(tile,end*unit,to-end*unit,0,true)
   }
