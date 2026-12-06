const {chromium}=require('../../forge-f01-speed-study/local-live/full-lab/node_modules/playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const exe=path.resolve('forge-f01-speed-study/local-live/full-lab/pw-browsers/chromium_headless_shell-1194/chrome-linux/headless_shell');
const widths=[[393,852],[320,568],[360,800],[412,915]];
const classes=['guardian','scout','weaver'];
(async()=>{const b=await chromium.launch({executablePath:exe,args:['--no-sandbox']});const q={capture:[],resolutions:[],bench:null};for(const [name,where,dims] of [['once','km-all/release/index.html',[widths[0]]],['sonra','km-clarity/release/index.html',widths]])for(const [width,height] of dims){
const p=await b.newPage({viewport:{width,height},deviceScaleFactor:2.75,isMobile:true,hasTouch:true});const errors=[];p.on('pageerror',e=>errors.push(String(e)));
await p.goto('file://'+path.resolve(where));
const capture=async (klass,gender)=>{
await p.evaluate(({klass,gender})=>{state.mode='game';state.paused=true;state.level=200;state.classId=klass;state.gender=gender;state.player.hp=100;state.equipment={};state.inv=[];baseStats();$('app').dataset.kmScreen='world';openModal('inventory');},{klass,gender});
await p.waitForFunction(({klass,gender})=>{const lookup=gender==='f'?{guardian:km370Ready,scout:km371Ready,weaver:km372Ready}:{guardian:km347Ready,scout:km360Ready,weaver:km361Ready};return lookup[klass]('idle')},{klass,gender},{timeout:12000});
const d=await p.evaluate(({klass,gender})=>{km364Hero();const v=$('km364Hero'),r=v.getBoundingClientRect();
 const m=(gender==='f'?{guardian:KM370_META,scout:KM371_META,weaver:KM372_META}:{guardian:KM359_META,scout:KM360_META,weaver:KM361_META})[klass].idle;
 return {iw:v.width,ih:v.height,cw:r.width,ch:r.height,raw:[km09W(m),km09H(m)],scrollWidth:document.documentElement.scrollWidth};},{klass,gender});
assert(d.cw>100&&d.ch>70&&d.scrollWidth<=width,{d,width});
if(width===393)await p.locator('#km364Hero').screenshot({path:'km-clarity/'+name+'-'+gender+'-'+klass+'.png',scale:'css'});
return d;
};
if(width===393)for(const gender of ['f','m'])for(const klass of classes){const r=await capture(klass,gender);q.capture.push({name,klass,gender,...r});}
else await capture('guardian','f');
const current=await p.locator('#km364Hero').evaluate(c=>[c.width,c.height]);
assert.deepEqual(current,name==='once'?[260,225]:[520,450]);
q.resolutions.push({name,width,height,buffer:current});
if(name==='sonra'&&width===393){
 q.bench=await p.evaluate(async()=>{
  const g=document.createElement('canvas').getContext('2d');
  const img=KM361_IMAGES.idle,m=KM361_META.idle,w=km09W(m),h=km09H(m);
  const cache1=kmClarityTile(img,0,0,w,h);
  const same=cache1===kmClarityTile(img,0,0,w,h);
  const rgba=cache1.getContext('2d').getImageData(0,0,w,h).data;
  const p=document.createElement('canvas');p.width=w;p.height=h;const k=p.getContext('2d');k.drawImage(img,0,0,w,h,0,0,w,h);
  const source=k.getImageData(0,0,w,h).data;
  let alphaDiff=0,channel=0;for(let i=0;i<source.length;i++)if(source[i]!==rgba[i])i%4===3?alphaDiff++:channel++;
  KM_CLARITY_LRU.clear();kmClarityPixels=0;const cold=performance.now();
  for(let f=0;f<4;f++)for(let x=0;x<16;x++)kmClarityTile(img,x*w,f*h,w,h);
  const process=performance.now()-cold;
  const hot=performance.now();for(let i=0;i<600;i++)kmClarityBlit(g,img,15*w,3*h,w,h,10,10,78,78);
  const hotMs=performance.now()-hot, beforeLite=KM_CLARITY_LRU.size;
  km188Display='lite';kmClarityBlit(g,img,0,0,w,h,10,10,78,78);km364Hero();
  return {same,alphaDiff,channel,process64Ms:process,hot600Ms:hotMs,liteNoNew:beforeLite===KM_CLARITY_LRU.size,liteCanvas:[ $('km364Hero').width,$('km364Hero').height],cacheSize:KM_CLARITY_LRU.size,cachedPixels:kmClarityPixels};
 });
 assert(q.bench.same&&q.bench.alphaDiff===0&&q.bench.channel>100&&q.bench.cacheSize<=48&&q.bench.cachedPixels<=640000&&q.bench.liteNoNew,JSON.stringify(q.bench));assert.deepEqual(q.bench.liteCanvas,[260,225]);
}
assert.deepEqual(errors,[]);await p.close();}
await b.close();fs.writeFileSync('km-clarity/patch/qa.json',JSON.stringify(q,null,2));console.log(JSON.stringify({captures:q.capture.length,bench:q.bench,resolutions:q.resolutions}));
})().catch(e=>{console.error(e);process.exit(1)});
