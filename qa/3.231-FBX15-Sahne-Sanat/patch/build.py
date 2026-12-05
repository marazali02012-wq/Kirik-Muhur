from pathlib import Path
import sys,hashlib,base64,json
src,dst=map(Path,sys.argv[1:3]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='4487029234b7ac0de402b99d6411daa6e5358c6af7d8c9b490bfc147113ab2dd'
s=raw.decode()
root=Path(__file__).parent
def uri(name):return 'data:image/webp;base64,'+base64.b64encode((root/'art'/(name+'.webp')).read_bytes()).decode()
def rep(x,y):
 global s
 assert s.count(x)==1,(x[:130],s.count(x));s=s.replace(x,y,1)
data={name:uri(name) for name in ['slate','bridge','brazier','lantern']}
rep('function km383Draw(){', (root/'scenes.js').read_text().replace('__ART__',json.dumps(data,separators=(',',':')))+'\nfunction km383Draw(){')
rep('for(const [a,b] of KM383_BRIDGES){\n   // full deck', 'for(const [a,b] of KM383_BRIDGES){\n   if(kmSceneBridge(g,a,b)){n++;continue;}\n   // full deck')
rep('function km356Paint(o){const m=', "function km356Paint(o){if(state.zone==='arena'&&o.k==='torch'&&kmSceneProp('brazier',o.x,o.y,57))return;const m=")
rep("actors.sort((a,b)=>a.entity.y-b.entity.y);let km09PlayerPainted", "if(!km388Run&&state.zone==='village')for(const [x,y,h] of KM_SCENE_DECOR.village)actors.push({entity:{x,y,h},type:'kmSceneLantern'});actors.sort((a,b)=>a.entity.y-b.entity.y);let km09PlayerPainted")
rep('function km369DrawProp(o){const m=', "function km369DrawProp(o){if(o.k==='crate'&&((o.x===649&&o.y===375)||(o.x===817&&o.y===815))&&kmSceneImage('lantern'))return;const m=")
rep("if(a.type==='km369Prop'){km369DrawProp(a.entity);continue}","if(a.type==='km369Prop'){km369DrawProp(a.entity);continue}if(a.type==='kmSceneLantern'){const {x,y,h}=a.entity;kmSceneProp('lantern',x,y,h);continue}")
rep(' // Decorative floor inlays are flat, never collision obstacles.', ' kmSceneFloor(g);\n // Decorative floor inlays are flat, never collision obstacles.')
rep('if(y<0)wall(0,-36,W,36,false);','if(y<0){wall(0,-36,W,36,false);for(const [x,py,h] of KM_SCENE_DECOR.instance)kmSceneProp(\'brazier\',x,py,h,false);}')
css='''#modal.km3114home .km3174landscape{background-image:linear-gradient(to bottom,#071e2470 0%,#06182014 43%,#07182130 68%,#061a23d9 100%),url("'''+uri('home')+'''")!important;background-position:center 42%!important}
#modal.km3114home .km3114titleArt h1{text-shadow:0 2px 3px #101a1b,0 4px 14px #111916ed}
#modal.km3114home .km3174homeActions .km3115status{background:#091c24da!important;border-color:#b0986475!important}
'''
rep('</head>','<style id="km-scene-home">'+css+'</style>\n</head>')
dst.write_bytes(s.encode());print(hashlib.sha256(dst.read_bytes()).hexdigest())
