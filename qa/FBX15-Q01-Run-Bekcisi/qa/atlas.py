from pathlib import Path
import json,hashlib,base64,sys
from PIL import Image
root=Path(__file__).parent;src=root.parent/'3d';out=root/'art';out.mkdir(exist_ok=True)
data={};cells=0;clipped=[]
for n in ['run-bekcisi']:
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
 data[n]={'role':'terraceRune','w':dd,'o':[[round(x,6) for x in pos] for pos in m['anchor']],'a':actions,'do':[[round(x,6) for x in pos] for pos in m['deathAnchor']],'dz':m['deathZoom']}
src,dst=map(Path,sys.argv[1:3]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='739cb1d20bf66907451b95f592fbb0cacac5d82b4a724d71275460ea2aa1f31c'
s=b.decode();k='const KM_CAST_ART=';assert s.count(k)==1
a=s.index(k)+len(k);current,end=json.JSONDecoder().raw_decode(s[a:]);others={n:v for n,v in current.items() if n not in data}
current.update(data)
assert set(current)==set(others)|set(data)
assert all(current[n]==v for n,v in others.items()) and len(others)==29
s=s[:a]+json.dumps(current,separators=(',',':'))+s[a+end:]
old_hook="const shadeArt=type==='terraceBlade'&&state.zone==='ironterrace'&&/^terraceBlade[0-3]$/.test(ent.id)?'demir-nobetcisi':type==='crystalGolem'&&state.zone==='crystalruins'&&/^crystalGolem[0-2]$/.test(ent.id)?'kristal-bekcisi':type==='echoGuard'&&state.zone==='crystalruins'&&/^echoGuard[0-3]$/.test(ent.id)?'yanki-muhafizi':type==='wisp'&&state.zone==='ashpass'&&/^(?:wisp[1-5]|km366wisp[67])$/.test(ent.id)?'kul-kivilcimi':type==='sentinel'&&!ent.km3111Kind?.startsWith('soldier:')?'tas-nobetci':type==='shade'?(ent.id==='shade1'?'golge':ent.id==='shade2'?'golge-2':ent.id==='shade3'?'golge-3':null):null;"
new_hook="const shadeArt=type==='terraceRune'&&state.zone==='ironterrace'&&/^terraceRune[0-2]$/.test(ent.id)?'run-bekcisi':type==='terraceBlade'&&state.zone==='ironterrace'&&/^terraceBlade[0-3]$/.test(ent.id)?'demir-nobetcisi':type==='crystalGolem'&&state.zone==='crystalruins'&&/^crystalGolem[0-2]$/.test(ent.id)?'kristal-bekcisi':type==='echoGuard'&&state.zone==='crystalruins'&&/^echoGuard[0-3]$/.test(ent.id)?'yanki-muhafizi':type==='wisp'&&state.zone==='ashpass'&&/^(?:wisp[1-5]|km366wisp[67])$/.test(ent.id)?'kul-kivilcimi':type==='sentinel'&&!ent.km3111Kind?.startsWith('soldier:')?'tas-nobetci':type==='shade'?(ent.id==='shade1'?'golge':ent.id==='shade2'?'golge-2':ent.id==='shade3'?'golge-3':null):null;"
assert s.count(old_hook)==1
s=s.replace(old_hook,new_hook)
old_draw="i,ent.x,ent.y,shadeArt==='kul-kivilcimi'?110:shadeArt==='yanki-muhafizi'?132:shadeArt==='kristal-bekcisi'?136:shadeArt==='demir-nobetcisi'?132:133,15,ent.deathPreview?"
new_draw="i,ent.x,ent.y,shadeArt==='kul-kivilcimi'?110:shadeArt==='yanki-muhafizi'?132:shadeArt==='kristal-bekcisi'?136:shadeArt==='demir-nobetcisi'?132:shadeArt==='run-bekcisi'?128:133,15,ent.deathPreview?"
assert s.count(old_draw)==1
s=s.replace(old_draw,new_draw)
assert not clipped,clipped[:15]
dst.write_bytes(s.encode())
pack={'source':hashlib.sha256(b).hexdigest(),'candidate':hashlib.sha256(dst.read_bytes()).hexdigest(),'unchangedModelCount':len(others),'frames':cells,'edge_clip_count':len(clipped),'assets':[x.name for x in sorted(out.glob('*.webp'))]}
(root/'atlas-qa.json').write_text(json.dumps(pack,indent=2));print(pack)
