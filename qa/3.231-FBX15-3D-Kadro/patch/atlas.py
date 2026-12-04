from pathlib import Path
from PIL import Image
import json,hashlib
root=Path(__file__).parent;src=root.parent/'3d';out=root/'art';out.mkdir(exist_ok=True)
manifest={};clipped=[]
for p in sorted(src.glob('*/meta.json')):
 n=p.parent.name;m=json.loads(p.read_text());dd=m['size']
 m['webp']={}
 for act,frames in m['actions'].items():
  sheet=Image.new('RGBA',(8*dd,frames*dd))
  for d in range(8):
   for i in range(frames):
    f=Image.open(p.parent/f'{act}-{d}-{i}.png').convert('RGBA')
    alpha=f.getchannel('A');box=alpha.point(lambda x:255 if x>=110 else 0).getbbox()
    if not box:raise ValueError(f'empty {n}/{act}/{d}/{i}')
    if min(box[0],box[1],dd-box[2],dd-box[3])<1:clipped.append([n,act,d,i,list(box)])
    xs=(d*dd,i*dd);sheet.paste(f,xs)
  a=out/f'{n}-{act}.webp';sheet.save(a,'WEBP',method=4,quality=89,exact=True)
  m['webp'][act]=a.name
 manifest[n]=m
(root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
(root/'frame-qa.json').write_text(json.dumps({'models':len(manifest),'images':len(list(out.glob('*.webp'))),'cells':sum(8*c for m in manifest.values() for c in m['actions'].values()),'edge_clips':clipped},indent=2))
print(len(manifest),len(list(out.glob('*.webp'))),len(clipped),clipped[:15]);assert len(manifest)==21
