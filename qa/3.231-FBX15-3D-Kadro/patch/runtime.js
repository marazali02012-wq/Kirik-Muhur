/* New original cast; fallback to existing painters if asset unavailable. */
const KM_CAST_ART=__CAST__;
const KM_CAST_CAM=['muhur-kolosu','kul-lordu','kadim-kolos'];
const KM_CAST_CACHE=new Map();let kmCastPixels=0;
function kmCastGet(k,a){
 const m=KM_CAST_ART[k];if(!m)return null;
 const act=m.a[a]?a:'idle', id=k+':'+act, px=m.w*m.w*8*m.a[act][0];
 let entry=KM_CAST_CACHE.get(id);
 if(entry){KM_CAST_CACHE.delete(id);KM_CAST_CACHE.set(id,entry);}
 else {
  while((KM_CAST_CACHE.size>=12||kmCastPixels+px>3400000)&&KM_CAST_CACHE.size){
   const [old,val]=KM_CAST_CACHE.entries().next().value;KM_CAST_CACHE.delete(old);kmCastPixels-=val.px;
  }
  const img=new Image();img.decoding='async';img.src=m.a[act][1];entry={img,px};KM_CAST_CACHE.set(id,entry);kmCastPixels+=px;
 }
 const {img}=entry;
 return {m,img,n:m.a[act][0],ready:img.complete&&img.naturalWidth===m.w*8&&img.naturalHeight===m.w*m.a[act][0]};
}
function kmCastDraw(g,k,a,d,f,x,y,sz,shadow=null,opacity=1){
 const s=kmCastGet(k,a);if(!s?.ready)return false;
 const dd=((d%8)+8)%8,ff=((Math.floor(f)%s.n)+s.n)%s.n, w=s.m.w;
 const fallen=a==='death'&&s.m.do.length===8;
 const [ax,ay]=(fallen?s.m.do:s.m.o)[dd];
 if(fallen)sz*=s.m.dz;
 g.save();
 if(shadow&&opacity>=.95){g.fillStyle='rgba(6,15,26,.28)';g.beginPath();g.ellipse(x,y+1,shadow,shadow*.30,0,0,Math.PI*2);g.fill();}
 g.globalAlpha*=opacity;g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
 g.drawImage(s.img,dd*w,ff*w,w,w,x-ax*sz,y-ay*sz,sz,sz);
 g.restore();return true;
}
const KM_CAST_BOSS_KIND={individual:KM_CAST_CAM[0],elite:KM_CAST_CAM[1],world:KM_CAST_CAM[2]};
function kmCastBossName(kind){return KM_CAST_BOSS_KIND[kind]||null;}
function kmCastBoss(e,k,p){
 const n=kmCastBossName(k);if(!n)return false;
 const rate=p.action==='idle'?1:.5;
 const size=k==='world'?257:k==='elite'?224:218;
 return kmCastDraw(ctx,n,p.action,p.dir,p.frame*rate,e.x,e.y,size,size*.105,p.action==='death'?clamp(e.t/e.life*3,0,1):1);
}
function kmCastNpc(ent,type){
 if(type==='player'||KM_CAST_ART[ent.id]?.role!=='npc')return false;
 const dx=state.player.x-ent.x,dy=state.player.y-ent.y,dist=Math.hypot(dx,dy);
 const d=dist>8&&dist<190?((Math.round(Math.atan2(dx,dy)*4/Math.PI)%8)+8)%8:0;
 return kmCastDraw(ctx,ent.id,'idle',d,Math.floor(performance.now()/450+ent.x*.017),Math.round(ent.x),Math.round(ent.y),99,13);
}
function kmCastPortrait(cv,key,d=1){
 const s=kmCastGet(key,'idle');if(!s)return false;
 const paint=()=>{if(!cv.isConnected||!s.img.naturalWidth)return false;
  const g=cv.getContext('2d');g.clearRect(0,0,cv.width,cv.height);
  const done=kmCastDraw(g,key,'idle',d,0,cv.width/2,cv.height-9,Math.min(cv.width-4,cv.height-14)*1.1);
  if(done)cv.dataset.castModel=key;return done;
 };
 if(s.ready)return paint();
 s.img.addEventListener('load',paint,{once:true});return false;
}
