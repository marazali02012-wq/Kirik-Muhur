/* Visual-only props. No new gameplay obstacles. Retain all original paths. */
const KM_SCENE_ASSETS=__ART__;
const KM_SCENE_IMAGES=Object.create(null);
const KM_SCENE_DECOR=Object.freeze({village:[[611,296,83],[703,290,78],[649,375,96],[817,815,88]],arena:[[610,218,57],[813,218,57]],instance:[[620,39,102],[830,39,102],[1040,39,102]]});
function kmSceneImage(key){
 let im=KM_SCENE_IMAGES[key];
 if(!im){
  im=new Image();KM_SCENE_IMAGES[key]=im;im.decoding='async';
  if(key==='bridge')im.addEventListener('load',()=>{km383Zone=null;},{once:true});
  if(key==='slate')im.addEventListener('load',()=>{km3110Cache=null;},{once:true});
  im.src=KM_SCENE_ASSETS[key];
 }
 return im.complete&&im.naturalWidth?im:null;
}
function kmSceneBridge(g,a,b){
 const im=kmSceneImage('bridge');if(!im)return false;
 g.save();g.imageSmoothingEnabled=true;g.drawImage(im,555,a-5,134,b-a+11);g.restore();return true;
}
function kmSceneFloor(g){
 const im=kmSceneImage('slate');if(!im)return;
 const pat=g.createPattern(im,'repeat');if(!pat)return;
 if(typeof pat.setTransform==='function')pat.setTransform(new DOMMatrix().scale(.8));
 g.save();
 g.globalAlpha=.77;
 g.fillStyle=pat;g.fillRect(24,49,W-48,H-77);
 g.restore();
 // The center stays subdued so red telegraphs remain brighter than the floor.
 const grad=g.createLinearGradient(0,0,0,H);
 grad.addColorStop(0,'rgba(12,21,27,.55)');grad.addColorStop(.33,'rgba(16,25,29,.05)');grad.addColorStop(.76,'rgba(19,28,31,.06)');grad.addColorStop(1,'rgba(9,15,19,.32)');
 g.save();g.fillStyle=grad;g.fillRect(24,49,W-48,H-77);g.restore();
}
function kmSceneProp(key,x,y,h,fade=true){
 const im=kmSceneImage(key);if(!im)return false;
 const w=h*im.naturalWidth/im.naturalHeight,cam=state.camera,cz=getCameraZoom();
 if(x+w<cam.x-45||x-w>cam.x+CW/cz+45||y<cam.y-50||y-h>cam.y+CH/cz+50)return true;
 const near=fade&&[state.player,...state.npcs].some(a=>a&&a.y<y+9&&a.y>y-h-8&&Math.abs(a.x-x)<w*.56+8);
 ctx.save();ctx.imageSmoothingEnabled=true;
 ctx.fillStyle='rgba(10,19,18,.23)';ctx.beginPath();ctx.ellipse(x,y+1,w*.44,w*.15,0,0,Math.PI*2);ctx.fill();
 if(near)ctx.globalAlpha=.34;
 ctx.drawImage(im,x-w/2,y-h,w,h);ctx.restore();return true;
}
