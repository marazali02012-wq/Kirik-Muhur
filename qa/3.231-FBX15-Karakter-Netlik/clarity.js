/* Character-only raster correction. Cached crops, never global scene filters. */
const KM_CLARITY_MAX=48,KM_CLARITY_LOOKUP=new WeakMap(),KM_CLARITY_LRU=new Map();
let kmClaritySeq=0,kmClarityPixels=0;
const KM_CLARITY_PIXELS_MAX=640000;
function kmClarityTile(img,sx,sy,w,h){
 if(!Number.isInteger(w)||!Number.isInteger(h)||w<2||h<2||w>180||h>180)return null;
 let id=KM_CLARITY_LOOKUP.get(img);
 if(id===undefined){id=++kmClaritySeq;KM_CLARITY_LOOKUP.set(img,id);}
 const key=id+':'+sx+':'+sy+':'+w+':'+h;
 const old=KM_CLARITY_LRU.get(key);
 if(old){KM_CLARITY_LRU.delete(key);KM_CLARITY_LRU.set(key,old);return old;}
 const cv=document.createElement('canvas');cv.width=w;cv.height=h;
 const ctx=cv.getContext('2d',{willReadFrequently:true});
 if(!ctx)return null;
 try {
  ctx.drawImage(img,sx,sy,w,h,0,0,w,h);
  const bitmap=ctx.getImageData(0,0,w,h), p=bitmap.data, copy=new Uint8ClampedArray(p);
  const yy=new Float32Array(w*h);
  for(let j=0;j<yy.length;j++){const i=j*4;yy[j]=.2126*copy[i]+.7152*copy[i+1]+.0722*copy[i+2];}
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const j=y*w+x,i=j*4,alpha=copy[i+3];
   if(alpha<16)continue;
   const l=yy[j];let detail=0;
   if(alpha>225&&x>0&&y>0&&x<w-1&&y<h-1){
    let sum=0,count=0;
    for(const n of [j-1,j+1,j-w,j+w])if(copy[n*4+3]>225){sum+=yy[n];count++;}
    if(count===4)detail=Math.max(-11,Math.min(11,(l-sum*.25)*.63));
   }
   const offset=(l-114)*.065+1.5+detail;
   for(let c=0;c<3;c++)p[i+c]=copy[i+c]+(copy[i+c]-l)*.20+offset;
  }
  ctx.putImageData(bitmap,0,0);
 } catch(_){return null;}
 KM_CLARITY_LRU.set(key,cv);kmClarityPixels+=w*h;
 while(KM_CLARITY_LRU.size>KM_CLARITY_MAX||kmClarityPixels>KM_CLARITY_PIXELS_MAX){
  const [k,ev]=KM_CLARITY_LRU.entries().next().value;
  kmClarityPixels-=ev.width*ev.height;KM_CLARITY_LRU.delete(k);
 }
 return cv;
}
function kmClarityBlit(g,im,sx,sy,sw,sh,x,y,w,h){
 if(typeof km188Display!=='undefined'&&km188Display==='lite'){
  g.drawImage(im,sx,sy,sw,sh,x,y,w,h);return;
 }
 const tile=kmClarityTile(im,sx,sy,sw,sh);
 if(tile)g.drawImage(tile,x,y,w,h);
 else g.drawImage(im,sx,sy,sw,sh,x,y,w,h);
}
