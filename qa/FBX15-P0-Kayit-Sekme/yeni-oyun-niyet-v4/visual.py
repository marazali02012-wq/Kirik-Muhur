from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
imgs=[('V3 | 360 | bos islem kaydi',Path('boundary/360-null/observed.jpg')),('V4 | 360 | guvenli uyari',Path('boundary-v4/360-null/observed.jpg')),('V2 | 393 | eski kayit dondu',Path('boundary/393-pending-downgrade/observed.jpg')),('V4 | 393 | gecis engeli',Path('boundary-v4/393-pending-downgrade/v3.jpg'))]
out=Image.new('RGB',(800,470),'#19191f'); d=ImageDraw.Draw(out)
for i,(label,f) in enumerate(imgs):
 out.paste(ImageOps.contain(Image.open(f),(196,438)),(i*200+3,27))
 d.text((i*200+5,6),label,fill='white')
out.save('kontrol.webp','WEBP',quality=68)
