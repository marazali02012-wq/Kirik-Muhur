from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).parent/'visual'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
im=Image.new('RGB',(1048,677),'#172426');g=ImageDraw.Draw(im)
g.text((20,13),'Gözcü Nera · ödül ile Ruh Tilkisi ekranlarının sırası',font=font,fill='#f7e4b7')
for i,(path,title) in enumerate([('before-companion','Önce 1 · Ruh Tilkisi'),('before-reward','Önce 2 · Görev ödülü'),('after-reward','Sonra 1 · Görev ödülü'),('after-companion','Sonra 2 · Ruh Tilkisi')]):
 x=20+i*258;g.text((x,60),title,font=small,fill='#f3f0e6')
 v=Image.open(d/(path+'.png')).convert('RGB').resize((239,518),Image.Resampling.LANCZOS)
 im.paste(v,(x,88))
g.text((20,628),'Gerçek Kırık Mühür ekranı · 393 px · aynı kontrollü teslim · ödeme 505 → 595 altın.',font=small,fill='#dadfd4')
im.save(d/'Kirik_Muhur_Odul_Sirasi_Once_Sonra.jpg',quality=94)
