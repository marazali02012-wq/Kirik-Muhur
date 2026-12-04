const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
(async()=>{const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});const p=await b.newPage({viewport:{width:393,height:852},deviceScaleFactor:2.75,isMobile:true,hasTouch:true});
await p.goto('file://'+path.resolve('km-clarity/release/index.html'));
const motions=await p.evaluate(async()=>{
 const models=[['f-muhafiz',km370Ready,km370Paint],['f-izci',km371Ready,km371Paint],['f-dokumaci',km372Ready,km372Paint],['m-muhafiz',km347Ready,km359Paint],['m-izci',km360Ready,km360Paint],['m-dokumaci',km361Ready,km361Paint]];
 const cv=document.createElement('canvas'),src=document.createElement('canvas');cv.width=300;cv.height=285;const g=cv.getContext('2d',{willReadFrequently:true});
 const atlases=[[KM370_IMAGES,KM370_META],[KM371_IMAGES,KM371_META],[KM372_IMAGES,KM372_META],[KM347_IMAGES,KM359_META],[KM360_IMAGES,KM360_META],[KM361_IMAGES,KM361_META]];let result=[];state.mode='game';state.paused=true;state.equipment={};
 const orig=km188Display;
 for(const [idx,[name,ready,draw]] of models.entries())for(const a of ['idle','walk','attack']){
  let ok=false;for(let n=0;n<60;n++){if(ready(a)){ok=true;break;}await new Promise(r=>setTimeout(r,30));}
  if(!ok)throw new Error(name+' '+a+' atlas did not decode');
  for(const [dir,f] of [[0,0],[4,1],[8,2],[12,3]]){
   const build=(lvl)=>{km188Display=lvl;g.clearRect(0,0,300,285);if(!draw(g,a,dir,f,150,245,.84))throw Error('draw returned false');return g.getImageData(0,0,300,285).data;};
   const a0=build('lite'),a1=build('sharp');let shown=0,alpha=0,rgb=0,edge=0,maxA=0;
   for(let j=0;j<a0.length;j+=4){if(a1[j+3]>120)shown++;const ad=Math.abs(a0[j+3]-a1[j+3]);maxA=Math.max(maxA,ad);if(ad>5)alpha++;if((a0[j+3]>=120)!==(a1[j+3]>=120))edge++;if(Math.abs(a0[j]-a1[j])+Math.abs(a0[j+1]-a1[j+1])+Math.abs(a0[j+2]-a1[j+2])>12)rgb++;}
   const [images,meta]=atlases[idx], im=images[a],m=meta[a],w=km09W(m),h=km09H(m);
   const v=kmClarityTile(im,dir*w,f*h,w,h);let rawAlpha=0;
   if(v){src.width=w;src.height=h;const z=src.getContext('2d',{willReadFrequently:true});z.drawImage(im,dir*w,f*h,w,h,0,0,w,h);const aa=z.getImageData(0,0,w,h).data, bb=v.getContext('2d').getImageData(0,0,w,h).data;for(let j=3;j<aa.length;j+=4)if(aa[j]!==bb[j])rawAlpha++;}
   result.push({name,action:a,dir,frame:f,shown,rawAlpha,alphaDifferent:alpha,edgePixels:edge,maxA,rgbDifferent:rgb});
  }
 }
 km188Display=orig;return result;
});
assert.equal(motions.length,72);assert(motions.every(x=>x.shown>100&&x.rgbDifferent>30),JSON.stringify(motions.filter(x=>!(x.shown>100&&x.rgbDifferent>30))));
const worst=Math.max(...motions.map(x=>x.alphaDifferent/x.shown));const edge=Math.max(...motions.map(x=>x.edgePixels/x.shown));assert(motions.every(x=>x.rawAlpha===0));assert(edge<.025,edge);
fs.writeFileSync('km-clarity/patch/motion-qa.json',JSON.stringify({checks:motions.length,worstRelativeAlphaDifference:worst,maxSilhouetteChange:edge,motions},null,2));
console.log({motion:motions.length,worst,edge});await b.close();})().catch(e=>{console.error(e);process.exit(1)})
