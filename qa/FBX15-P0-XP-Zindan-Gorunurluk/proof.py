from pathlib import Path
from PIL import Image,ImageDraw
root=Path('.')
pre=['BEFORE','RETURN','STEP'];cap=['Once (kare 5)','Sonra (kare 5)','Tek adim (kare 6)']
out=Image.new('RGB',(808,670),'#151a20')
d=ImageDraw.Draw(out);d.text((12,8),'KIRIK MUHUR / QA sentetik gorunurluk / gercek oyun kareleri',fill='#fff')
for r,i in enumerate([360,393]):
 y=28+r*319
 for c,p in enumerate(pre):
  im=Image.open(root/f'{p}-{i}-synthetic.png').convert('RGB')
  im.thumbnail((255,286),Image.Resampling.LANCZOS)
  d.text((12+c*267,y),f'{i} px | {cap[c]}',fill='#fff')
  out.paste(im,(13+c*267+(246-im.width)//2,y+15))
out.save(root/'KANIT.webp',quality=90)
