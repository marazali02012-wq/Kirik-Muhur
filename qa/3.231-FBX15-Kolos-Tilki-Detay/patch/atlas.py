from pathlib import Path
import json,hashlib,base64,sys
from PIL import Image
root=Path(__file__).parent;src=root.parent/'3d';out=root/'art';out.mkdir(exist_ok=True)
data={};cells=0;clipped=[]
for n in ['muhur-kolosu','ruh-tilkisi']:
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
 data[n]={'role':m['role'],'w':dd,'o':[[round(x,6) for x in pos] for pos in m['anchor']],'a':actions,'do':[[round(x,6) for x in pos] for pos in m['deathAnchor']],'dz':m['deathZoom']}
src,dst=map(Path,sys.argv[1:3]);b=src.read_bytes()
assert hashlib.sha256(b).hexdigest()=='708b1c8e776efe0cfb378a2977eca3c510c4b66dd65a4f77413dd2868104dd97'
s=b.decode();k='const KM_CAST_ART=';assert s.count(k)==1
a=s.index(k)+len(k);current,end=json.JSONDecoder().raw_decode(s[a:]);others={n:v for n,v in current.items() if n not in data}
current.update(data)
assert all(current[n]==v for n,v in others.items()) and len(others)==19
s=s[:a]+json.dumps(current,separators=(',',':'))+s[a+end:]
assert s.count("const size=k==='world'?257:k==='elite'?224:218;")==1
s=s.replace("const size=k==='world'?257:k==='elite'?224:218;","const size=k==='world'?257:k==='elite'?224:229;",1)
assert not clipped,clipped[:15]
dst.write_bytes(s.encode())
pack={'source':hashlib.sha256(b).hexdigest(),'candidate':hashlib.sha256(dst.read_bytes()).hexdigest(),'unchangedModelCount':len(others),'frames':cells,'edge_clip_count':len(clipped),'assets':[x.name for x in sorted(out.glob('*.webp'))]}
(root/'atlas-qa.json').write_text(json.dumps(pack,indent=2));print(pack)
