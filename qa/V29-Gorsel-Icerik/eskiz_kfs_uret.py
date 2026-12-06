#!/usr/bin/env python3
"""Kırık Mühür bölge eskizleri — Kung Fu Saga görsel DİLİNE göre (özgün çizim).

Referanstan alınan yalnız kurallardır (palet_kfs.json + GORSEL_ICERIK.md):
  * yüksek açılı 3/4 kamera (~45°): ekranın çoğu zemin, gökyüzü yok ya da çok az
  * boyalı/yumuşak 3B görünüm: sert piksel kontur yerine yumuşak gölge + üstten sıcak ışık
  * sahne tipleri: orman alanı, beyaz taş avlu + mavi-gri kiremit, sıcak dairesel arena, lotus su
  * karakter merkezde, ayak altında ışık halkası; büyük kafa/küçük gövde (chibi) oran
Hiçbir piksel, karakter, ad, yazı ya da kompozisyon referanstan kopyalanmaz;
tüm şekiller burada prosedürel çizilir.
Çalıştırma: python3 -I eskiz_kfs_uret.py  (çıktı: eskiz_kfs/)
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

W, H, S = 360, 640, 2          # mantıksal boyut, süper örnekleme
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eskiz_kfs')


def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(img, top, bot):
    d = ImageDraw.Draw(img)
    for y in range(img.height):
        d.line([(0, y), (img.width, y)], fill=mix(top, bot, y / img.height))


def soft(img, draw_fn, blur, alpha=255):
    lay = Image.new('L', img.size, 0)
    dr = ImageDraw.Draw(lay)
    dr.ink = dr.draw.draw_ink(255); dr.fill = True   # dolgusuz çağrılar maskede dolu 255 şekil olsun (varsayılan: yalnız 1 değerli kenar)
    draw_fn(dr)
    lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    if alpha < 255:
        lay = lay.point(lambda v: v * alpha // 255)
    return lay


def paste_col(img, mask, col):
    img.paste(Image.new('RGB', img.size, col), (0, 0), mask)


def P(*v):
    return [x * S for x in v]


def tree(img, x, y, r, dark, mid, light, rnd):
    # gölge, gövde, 3 tonlu taç (üst-sol sıcak ışık)
    paste_col(img, soft(img, lambda d: d.ellipse(P(x - r * 1.1, y - r * .25, x + r * 1.2, y + r * .45)), 4, 120), (10, 14, 8))
    d = ImageDraw.Draw(img)
    d.rectangle(P(x - r * .12, y - r * .9, x + r * .12, y), fill=hx('#4a3523'))
    for i in range(7):
        a = rnd.uniform(0, 6.28); rr = r * rnd.uniform(.45, .7)
        cx, cy = x + math.cos(a) * r * .45, y - r * 1.25 + math.sin(a) * r * .35
        d.ellipse(P(cx - rr, cy - rr, cx + rr, cy + rr), fill=dark)
    for i in range(5):
        a = rnd.uniform(3.4, 5.2); rr = r * rnd.uniform(.3, .5)
        cx, cy = x + math.cos(a) * r * .35, y - r * 1.35 + math.sin(a) * r * .3
        d.ellipse(P(cx - rr, cy - rr, cx + rr, cy + rr), fill=mid)
    rr = r * .22
    d.ellipse(P(x - r * .4 - rr, y - r * 1.7 - rr, x - r * .4 + rr, y - r * 1.7 + rr), fill=light)


def roof_house(img, x, y, w, roof, wall, rnd):
    # beyaz duvar + mavi-gri kiremitli eğri çatı (yüksek açı: çatı yüzeyi geniş görünür)
    paste_col(img, soft(img, lambda d: d.rectangle(P(x - w * .55, y - 4, x + w * .65, y + w * .18)), 5, 110), (20, 22, 18))
    d = ImageDraw.Draw(img)
    d.rectangle(P(x - w / 2, y - w * .45, x + w / 2, y), fill=wall)
    d.rectangle(P(x - w / 2, y - w * .45, x - w / 2 + w * .08, y), fill=mix(wall, (0, 0, 0), .15))
    d.rectangle(P(x - w * .12, y - w * .3, x + w * .12, y), fill=hx('#5a3a26'))
    top = y - w * .45
    d.polygon(P(x - w * .66, top + 4, x + w * .66, top + 4, x + w * .48, top - w * .42, x - w * .48, top - w * .42), fill=roof)
    for i in range(1, 6):   # kiremit sıraları
        yy = top + 4 - i * w * .42 / 6
        d.line(P(x - w * .66 + i * .03 * w, yy, x + w * .66 - i * .03 * w, yy), fill=mix(roof, (255, 255, 255), .18), width=S)
    d.line(P(x - w * .7, top + 4, x + w * .7, top + 4), fill=mix(roof, (0, 0, 0), .35), width=2 * S)
    # kalkık saçak uçları
    d.polygon(P(x - w * .7, top + 4, x - w * .78, top - 6, x - w * .62, top), fill=mix(roof, (0, 0, 0), .2))
    d.polygon(P(x + w * .7, top + 4, x + w * .78, top - 6, x + w * .62, top), fill=mix(roof, (0, 0, 0), .2))


def hero(img, x, y, ring, cloth, scale=1.0):
    # ışık halkası + chibi oranlı özgün yer tutucu figür (büyük baş / küçük gövde)
    paste_col(img, soft(img, lambda d: d.ellipse(P(x - 34, y - 11, x + 34, y + 11)), 3, 200), ring)
    d = ImageDraw.Draw(img)
    d.ellipse(P(x - 26, y - 8, x + 26, y + 8), outline=mix(ring, (255, 255, 255), .5), width=S)
    s = scale
    d.ellipse(P(x - 9 * s, y - 4, x + 9 * s, y + 3), fill=(15, 15, 12))
    d.rounded_rectangle(P(x - 8 * s, y - 22 * s, x + 8 * s, y - 2), radius=4 * S, fill=cloth)
    d.rectangle(P(x - 8 * s, y - 14 * s, x + 8 * s, y - 12 * s), fill=hx('#d6a24e'))
    d.ellipse(P(x - 12 * s, y - 44 * s, x + 12 * s, y - 20 * s), fill=hx('#f0c9a0'))
    d.pieslice(P(x - 13 * s, y - 46 * s, x + 13 * s, y - 22 * s), 180, 360, fill=hx('#2a1d18'))
    d.line(P(x + 9 * s, y - 20 * s, x + 22 * s, y - 40 * s), fill=hx('#cfd6dc'), width=2 * S)


def light_shafts(img, col, n, rnd, alpha=70):
    def f(d):
        for i in range(n):
            x0 = rnd.uniform(-40, W)
            d.polygon(P(x0, -10, x0 + 22, -10, x0 + 140, H * .7, x0 + 110, H * .7), fill=255)
    paste_col(img, soft(img, f, 14, alpha), col)


def vignette(img, k=.55):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).ellipse(P(-W * .25, -H * .15, W * 1.25, H * 1.15), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(60 * S))
    dark = Image.new('RGB', img.size, (8, 8, 6))
    return Image.composite(img, Image.blend(img, dark, k), m)


def iso_tiles(img, base, line, cx, cy, step, alpha=90):
    d = ImageDraw.Draw(img)
    c = mix(base, line, .5)
    for i in range(-14, 15):
        d.line(P(cx + i * step - 400, cy - 200, cx + i * step + 400, cy + 200), fill=c, width=S)
        d.line(P(cx + i * step + 400, cy - 200, cx + i * step - 400, cy + 200), fill=c, width=S)


def ground_noise(img, col, n, rnd, rmin, rmax, blur=2):
    def f(d):
        for _ in range(n):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(rmin, rmax)
            d.ellipse(P(x - r, y - r * .5, x + r, y + r * .5), fill=255)
    paste_col(img, soft(img, f, blur, 140), col)


# ---------------------------------------------------------------- sahneler
def s1_acemi(rnd):          # orman alanı (KFS orman sahnesi dili)
    img = Image.new('RGB', (W * S, H * S)); grad(img, hx('#303f28'), hx('#5f6a3a'))
    ground_noise(img, hx('#757a4e'), 60, rnd, 10, 40, 6)
    paste_col(img, soft(img, lambda d: d.polygon(P(40, H, 150, H, 230, 0, 190, 0)), 8, 230), hx('#ae8e58'))   # toprak yol
    ground_noise(img, hx('#b4aa72'), 25, rnd, 4, 10, 2)
    for x, y, r in [(30, 120, 46), (320, 90, 52), (300, 300, 40), (25, 420, 44), (330, 560, 50), (60, 640, 56), (150, 40, 34)]:
        tree(img, x, y, r, hx('#1d271c'), hx('#203b24'), hx('#757a4e'), rnd)
    light_shafts(img, hx('#f5f0b5'), 4, rnd)
    hero(img, 180, 400, hx('#e3c081'), hx('#8f3b2a'))
    return vignette(img)


def s2_demir(rnd):          # beyaz taş avlu + mavi-gri kiremit (KFS kent avlusu dili)
    img = Image.new('RGB', (W * S, H * S)); grad(img, hx('#c9d1ac'), hx('#a3bda3'))
    iso_tiles(img, hx('#dadab0'), hx('#8a9075'), 180, 360, 34)
    paste_col(img, soft(img, lambda d: d.ellipse(P(80, 300, 280, 440)), 2, 255), hx('#eff2c1'))  # merkez taş meydan
    d = ImageDraw.Draw(img)
    d.ellipse(P(80, 300, 280, 440), outline=hx('#8a9075'), width=2 * S)
    d.ellipse(P(130, 335, 230, 405), outline=hx('#8a9075'), width=S)
    for x, y, w in [(70, 150, 120), (285, 130, 110), (300, 600, 120)]:
        roof_house(img, x, y, w, hx('#4f6070'), hx('#f1f9df'), rnd)
    for x, y in [(20, 330), (345, 420), (40, 560)]:
        tree(img, x, y, 34, hx('#3b4334'), hx('#678168'), hx('#a3bda3'), rnd)
    hero(img, 180, 380, hx('#f5f0b5'), hx('#33506a'))
    return vignette(img, .35)


def s3_kul(rnd):            # kül yaylası: sıcak kor çatlakları, kuru ağaç
    img = Image.new('RGB', (W * S, H * S)); grad(img, hx('#5d4736'), hx('#35261b'))
    ground_noise(img, hx('#7d6a5a'), 80, rnd, 8, 36, 5)
    def cracks(d):
        for _ in range(16):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); pts = [(x, y)]
            for _ in range(5):
                x += rnd.uniform(-22, 22); y += rnd.uniform(-14, 14); pts.append((x, y))
            d.line([(a * S, b * S) for a, b in pts], fill=255, width=3 * S)
    paste_col(img, soft(img, cracks, 3, 255), hx('#e0782e'))
    paste_col(img, soft(img, cracks, .4, 255), hx('#ffd08a'))
    d = ImageDraw.Draw(img)
    for x, y in [(50, 160), (310, 240), (60, 520), (300, 600)]:
        d.line(P(x, y, x + 4, y - 70), fill=hx('#251c15'), width=5 * S)
        d.line(P(x + 2, y - 40, x + 26, y - 66), fill=hx('#251c15'), width=3 * S)
        d.line(P(x + 3, y - 52, x - 18, y - 80), fill=hx('#251c15'), width=3 * S)
    light_shafts(img, hx('#e0c788'), 3, rnd, 50)
    hero(img, 180, 400, hx('#e0782e'), hx('#2f3a46'))
    return vignette(img, .6)


def s4_kristal(rnd):        # kristal derin: soğuk su/mağara (KFS lotus su paletinin soğuk ucu)
    img = Image.new('RGB', (W * S, H * S)); grad(img, hx('#1b2a36'), hx('#49616f'))
    paste_col(img, soft(img, lambda d: d.ellipse(P(40, 260, 320, 520)), 20, 200), hx('#71b2d2'))
    d = ImageDraw.Draw(img)
    for x, y, h in [(40, 200, 90), (320, 170, 110), (300, 470, 80), (50, 580, 100), (170, 120, 60)]:
        for k in range(3):
            dx = (k - 1) * 14; hh = h * (1 - abs(k - 1) * .3)
            d.polygon(P(x + dx - 9, y, x + dx + 9, y, x + dx, y - hh), fill=hx('#9bcce6'))
            d.polygon(P(x + dx, y, x + dx + 9, y, x + dx, y - hh), fill=hx('#4f8db0'))
        paste_col(img, soft(img, lambda dd: dd.ellipse(P(x - 50, y - h, x + 50, y + 20)), 18, 90), hx('#c3d2db'))
    hero(img, 180, 400, hx('#9bcce6'), hx('#6b3550'))
    return vignette(img, .5)


def s5_sis(rnd):            # sis kalesi: avlu dili + yoğun sis katmanı
    img = s2_demir(rnd)
    fog = Image.new('RGB', img.size, hx('#c3cbc8'))
    m = Image.new('L', img.size, 0); dm = ImageDraw.Draw(m)
    for _ in range(14):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        dm.ellipse(P(x - 120, y - 40, x + 120, y + 40), fill=150)
    m = m.filter(ImageFilter.GaussianBlur(22 * S))
    img = Image.composite(fog, img, m)
    return Image.blend(img, Image.new('RGB', img.size, hx('#8a9aa0')), .18)


def s6_son_muhur(rnd):      # son mühür: sıcak dairesel zindan arenası (KFS zindan dili)
    img = Image.new('RGB', (W * S, H * S)); grad(img, hx('#190f0a'), hx('#35261b'))
    cx, cy = 180, 380
    d = ImageDraw.Draw(img)
    for r, c in [(170, '#462e1f'), (150, '#5d4736'), (118, '#7d4f35'), (90, '#926842'), (60, '#692d1e'), (30, '#b78954')]:
        d.ellipse(P(cx - r, cy - r * .6, cx + r, cy + r * .6), fill=hx(c))
    for i in range(12):
        a = i * math.pi / 6
        d.line(P(cx + math.cos(a) * 60, cy + math.sin(a) * 36, cx + math.cos(a) * 150, cy + math.sin(a) * 90), fill=hx('#35261b'), width=2 * S)
    for i in range(7):     # özgün mühür: kırık yedigen
        a1, a2 = i * 2 * math.pi / 7, (i + 1) * 2 * math.pi / 7
        if i == 3: continue
        d.line(P(cx + math.cos(a1) * 75, cy + math.sin(a1) * 45, cx + math.cos(a2) * 75, cy + math.sin(a2) * 45), fill=hx('#e0c788'), width=2 * S)
    for x, y in [(40, 160), (320, 160), (30, 600), (330, 600)]:   # meşale direkleri
        d.rectangle(P(x - 8, y - 70, x + 8, y), fill=hx('#251c15'))
        paste_col(img, soft(img, lambda dd: dd.ellipse(P(x - 40, y - 110, x + 40, y - 40)), 14, 200), hx('#ff9a3c'))
        ImageDraw.Draw(img).ellipse(P(x - 7, y - 86, x + 7, y - 66), fill=hx('#ffe1a0'))
    hero(img, cx, cy + 10, hx('#e0c788'), hx('#8f3b2a'))
    return vignette(img, .6)


def s7_peri(rnd):           # peri diyarı: lotus su + basamak taşları + pembe lotus
    img = Image.new('RGB', (W * S, H * S)); grad(img, hx('#9bcce6'), hx('#49616f'))
    def ripples(d):
        for _ in range(40):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H)
            d.arc(P(x - 30, y - 6, x + 30, y + 6), 200, 340, fill=255, width=S)
    paste_col(img, soft(img, ripples, .5, 160), hx('#c3d2db'))
    d = ImageDraw.Draw(img)
    for x, y, r in [(180, 400, 60), (110, 280, 34), (240, 220, 30), (150, 130, 26), (260, 540, 38)]:
        paste_col(img, soft(img, lambda dd: dd.ellipse(P(x - r, y - r * .35, x + r + 8, y + r * .45 + 6)), 4, 140), hx('#2a3a44'))
        ImageDraw.Draw(img).ellipse(P(x - r, y - r * .4, x + r, y + r * .4), fill=hx('#cdc3ba'))
        ImageDraw.Draw(img).ellipse(P(x - r * .8, y - r * .32, x + r * .8, y + r * .2), fill=hx('#d5d1c1'))
    for _ in range(14):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(20, H - 20)
        d = ImageDraw.Draw(img)
        d.ellipse(P(x - 16, y - 6, x + 16, y + 6), fill=hx('#3f7a5a'))
        for k in range(5):
            a = math.pi + k * math.pi / 4
            d.polygon(P(x, y - 2, x + math.cos(a) * 9 - 3, y - 4 + math.sin(a) * 9, x + math.cos(a) * 9 + 3, y - 4 + math.sin(a) * 9), fill=hx('#f2a6c4'))
    hero(img, 180, 405, hx('#6fd6d0'), hx('#5a3a7a'))
    return vignette(img, .35)


SC = [('1_acemi_ovasi', 'Acemi Ovası', s1_acemi), ('2_demir_sinir', 'Demir Sınır', s2_demir),
      ('3_kul_yaylasi', 'Kül Yaylası', s3_kul), ('4_kristal_derin', 'Kristal Derin', s4_kristal),
      ('5_sis_kalesi', 'Sis Kalesi', s5_sis), ('6_son_muhur', 'Son Mühür', s6_son_muhur),
      ('7_peri_diyari', 'Peri Diyarı', s7_peri)]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    tiles = []
    for i, (fn, ad, f) in enumerate(SC):
        im = f(random.Random(1000 + i)).resize((W, H), Image.LANCZOS)
        im.save(os.path.join(OUT, fn + '.png'), optimize=True)
        tiles.append(im)
        print(fn)
    sheet = Image.new('RGB', (W * 7 + 6 * 4, H), (10, 10, 10))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * (W + 4), 0))
    sheet.save(os.path.join(OUT, 'tum_bolgeler.png'), optimize=True)
    print('sheet')
