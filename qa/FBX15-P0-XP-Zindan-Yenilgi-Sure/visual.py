from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
r=Path('.'); labels=[('Yenilgi / gerçek darbe','neg-360-lost-done.jpg'),('Süre dolumu / sayaç sıfır','neg-360-timeout-done.jpg')]
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
w=229; imgs=[Image.open(r/p).convert('RGB') for _,p in labels]; h=round(imgs[0].height*w/imgs[0].width)
o=Image.new('RGB',(2*w+25,h+41),'#121a29');d=ImageDraw.Draw(o)
for i,((title,_),a) in enumerate(zip(labels,imgs)):
 x=7+i*(w+9);d.text((x,9),title,fill='#e1ecef',font=f)
 o.paste(a.resize((w,h),Image.Resampling.LANCZOS),(x,30))
o.save(r/'SONUC.jpg',quality=82,optimize=True)
