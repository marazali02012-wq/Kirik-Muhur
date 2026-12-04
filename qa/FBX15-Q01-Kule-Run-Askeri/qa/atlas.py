from pathlib import Path
import json,hashlib,base64,sys
from PIL import Image
root=Path(__file__).parent;src=root.parent/'3d';out=root/'art';out.mkdir(exist_ok=True)
data={};cells=0;clipped=[]
for n in ['kule-run-askeri']:
 m=json.loads((src/n/'meta.json').read_text());dd=m['size'];actions={}
 for name,f in m['actions'].items():
  sheet=Image.new('RGBA',(8*dd,dd*f))
  for d in range(8):
   for j in range(f):
    img=Image.open(src/n/f'{name}-{d}-{j}.png').convert('RGBA');a=img.getchannel('A').point(lambda v:255 if v>=110 else 0).getbbox()
    if not a:raise ValueError((n,name,d,j))
    if min(a[0],a[1],dd-a[2],dd-a[3])<1:clipped.append([n,name,d,j,list(a)])
    sheet.paste(img,(d*dd,j*dd));cells+=1
  file=out/f'{n}-{name}.webp';sheet.save(file,'WEBP',method=5,quality=92,exact=True);actions[name]=[f,'data:image/webp;base64,'+base64.b64encode(file.read_bytes()).decode()]
 data[n]={'role':'boss','w':dd,'o':[[round(x,6) for x in pos] for pos in m['anchor']],'a':actions,'do':[[round(x,6) for x in pos] for pos in m['deathAnchor']],'dz':m['deathZoom']}
src,dst=map(Path,sys.argv[1:3]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='28f464c7020b5d498b1c967752a34e30c7afd1154d1fe6b1f2c34b62b616609d'
s=b.decode();k='const KM_CAST_ART=';assert s.count(k)==1
a=s.index(k)+len(k);current,end=json.JSONDecoder().raw_decode(s[a:]);others={n:v for n,v in current.items() if n not in data}
current.update(data)
assert set(current)==set(others)|set(data)
assert all(current[n]==v for n,v in others.items()) and len(others)==32
s=s[:a]+json.dumps(current,separators=(',',':'))+s[a+end:]
old_hook="if(k.startsWith('soldier:')){if(e.km3111Dir!=null)e.km352Dir=e.km3111Dir*2;if(e.id==='km388-boss'&&(e.boss||e.deathPreview)&&k==='soldier:minion'&&kmBoneTowerDef(km388Run?.def)){const p=km3111Pose(e),a=p.action==='cast'?'attack':p.action,d=e.km352Dir??p.dir;if(kmCastDraw(ctx,'kemik-nobetcisi',a,d,p.frame*.65,e.x,e.y,132,15,a==='death'?clamp(e.t/e.life*3,0,1):1))return true;}if(e.id==='km388-boss'&&(e.boss||e.deathPreview)&&k==='soldier:rogue'&&kmShadowTowerDef(km388Run?.def)){const p=km3111Pose(e),a=p.action==='cast'?'attack':p.action,d=e.km352Dir??p.dir;if(kmCastDraw(ctx,'kule-golge-bicagi',a,d,p.frame*.65,e.x,e.y,132,15,a==='death'?clamp(e.t/e.life*3,0,1):1))return true;}return km355Draw(e,type);}"
new_hook="if(k.startsWith('soldier:')){if(e.km3111Dir!=null)e.km352Dir=e.km3111Dir*2;if(e.id==='km388-boss'&&(e.boss||e.deathPreview)&&k==='soldier:minion'&&kmBoneTowerDef(km388Run?.def)){const p=km3111Pose(e),a=p.action==='cast'?'attack':p.action,d=e.km352Dir??p.dir;if(kmCastDraw(ctx,'kemik-nobetcisi',a,d,p.frame*.65,e.x,e.y,132,15,a==='death'?clamp(e.t/e.life*3,0,1):1))return true;}if(e.id==='km388-boss'&&(e.boss||e.deathPreview)&&k==='soldier:rogue'&&kmShadowTowerDef(km388Run?.def)){const p=km3111Pose(e),a=p.action==='cast'?'attack':p.action,d=e.km352Dir??p.dir;if(kmCastDraw(ctx,'kule-golge-bicagi',a,d,p.frame*.65,e.x,e.y,132,15,a==='death'?clamp(e.t/e.life*3,0,1):1))return true;}if(e.id==='km388-boss'&&(e.boss||e.deathPreview)&&k==='soldier:mage'&&kmRuneTowerDef(km388Run?.def)){const p=km3111Pose(e),a=p.action==='cast'?'attack':p.action,d=e.km352Dir??p.dir;if(kmCastDraw(ctx,'kule-run-askeri',a,d,p.frame*.65,e.x,e.y,132,15,a==='death'?clamp(e.t/e.life*3,0,1):1))return true;}return km355Draw(e,type);}"
anchor="function km3111Paint(e,type){"
helper="function kmRuneTowerDef(def){return def?.kind==='tower'&&def.visual==='soldier:mage'&&KM3105_TOWER[def.floor-1]===def;}\n"
assert s.count(old_hook)==1 and s.count(anchor)==1
s=s.replace(old_hook,new_hook).replace(anchor,helper+anchor)
assert not clipped,clipped[:15]
dst.write_bytes(s.encode())
pack={'source':hashlib.sha256(b).hexdigest(),'candidate':hashlib.sha256(dst.read_bytes()).hexdigest(),'unchangedModelCount':len(others),'frames':cells,'edge_clip_count':len(clipped),'assets':[x.name for x in sorted(out.glob('*.webp'))]}
(root/'atlas-qa.json').write_text(json.dumps(pack,indent=2));print(pack)
