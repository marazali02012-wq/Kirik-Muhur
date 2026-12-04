from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from json import JSONDecoder
import ast
d=Path(__file__).resolve().parent;r=d.parent
def parts(p):
 s=p.read_bytes().decode();pre,z=s.split('const KM_CAST_ART=',1);art,n=JSONDecoder().raw_decode(z);return pre,art,z[n:]
a=parts(r/'base'/'index.html');b=parts(r/'release'/'index.html')
assert set(b[1])-set(a[1])=={'kule-run-askeri'} and len(a[1])==32 and all(b[1][k]==v for k,v in a[1].items())
src=ast.parse((d/'atlas.py').read_text())
lit={n.targets[0].id:ast.literal_eval(n.value) for n in src.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('new_hook','old_hook','helper','anchor')}
after=b[0]+b[2]
assert after.count(lit['new_hook'])==1 and after.count(lit['helper'])==1
assert a[0]+a[2]==after.replace(lit['new_hook'],lit['old_hook']).replace(lit['helper'],'')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',23)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
im=Image.new('RGB',(1000,722),'#172023');g=ImageDraw.Draw(im)
g.text((27,14),'KIRIK MÜHÜR / KULE 3 · RÜN ASKERİ',font=font,fill='#ffdead')
for i,(act,q,k,lab) in enumerate([('idle',0,0,'Ön'),('idle',1,0,'Çapraz'),('walk',2,1,'Yürüyüş'),('attack',1,2,'Hücum'),('hit',2,1,'Darbe'),('death',1,3,'Çöküş')]):
 x=28+i*157;g.rounded_rectangle((x,57,x+140,200),radius=5,fill='#384244')
 a=Image.open(r/'3d'/'kule-run-askeri'/f'{act}-{q}-{k}.png').convert('RGBA').resize((140,140),Image.Resampling.LANCZOS)
 im.paste(a,(x,60),a);g.text((x+9,207),lab,font=small,fill='#e9dfc8')
for i,(stage,lab) in enumerate([('base','ÖNCE · MÜHÜR KULESİ'),('release','SONRA · MÜHÜR KULESİ')]):
 x=26+i*494;g.text((x,263),lab,font=font,fill='#ffdead')
 a=Image.open(d/f'runesoldier-{stage}-arena-393.jpg').crop((0,84,393,445)).resize((453,416),Image.Resampling.LANCZOS);im.paste(a,(x,285))
im.save(d/'Kirik_Muhur_Kule_Run_Askeri_Once_Sonra.jpg',quality=94)
print('32 exact atlas entries retained and no byte changes outside the single soldier art guard and helper.')
