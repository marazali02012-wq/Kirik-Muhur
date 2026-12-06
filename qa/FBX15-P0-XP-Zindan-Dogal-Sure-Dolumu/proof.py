from PIL import Image,ImageDraw,ImageFont
names=[('timeout-before-360.jpg','360 · Kapatmadan önce'),('timeout-restored-360.jpg','360 · Aynı 5. kare'),('timeout-panel-360.jpg','360 · Süre doldu · +0 XP'),('timeout-before-393.jpg','393 · Kapatmadan önce'),('timeout-restored-393.jpg','393 · Aynı 5. kare'),('timeout-reopened-393.jpg','393 · Yeniden açılış · +0 XP')]
w=300;h=610;out=Image.new('RGB',(3*w,2*h+45),'#152128');d=ImageDraw.Draw(out)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';big=ImageFont.truetype(font,25);sm=ImageFont.truetype(font,16)
d.text((12,7),'Kırık Mühür · XP Zindanı · Doğal süre dolumu',font=big,fill='#e7f1db')
for i,(p,label) in enumerate(names):
 a=Image.open(p).convert('RGB');a.thumbnail((w-18,h-38),Image.Resampling.LANCZOS)
 x=(i%3)*w;y=45+(i//3)*h;d.text((x+9,y),label,font=sm,fill='#ebeddf')
 out.paste(a,(x+(w-a.width)//2,y+29))
out.save('KANIT.webp','WEBP',quality=79,method=6)
