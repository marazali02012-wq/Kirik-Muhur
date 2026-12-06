"""V29d: Kung Fu Saga ARAYÜZ DİLİ — bütün iç menüler (yalnız CSS). V29c (cc71d1ad…) üzerine.
Kaynak: kullanıcının 47 KFS ekranı (f7f6033) + 222 ekranın yazılı düzen kayıtları (referans/kung-fu-saga* dalları).
Kural özeti (GORSEL_ICERIK.md §1, §3b):
  * iç panel = açık parşömen; başlık bandı ve alt gezinme şeridi koyu ahşap/mürekkep kalır (KFS'de de koyu)
  * kart/karo/stat kutusu = açık parşömen kart, altın ince kenar, mürekkep yazı
  * vitrin (karakter/çanta modeli) = "ay penceresi": açık merkezli daire + ince altın halka
  * ana eylem = turuncu-kırmızı hap düğme; ikincil = açık parşömen düğme; seçili sekme = altın
  * boş yuva = açık gri-bej karo (KFS çanta ızgarası)
Savaş HUD'ı, dünya, giriş ekranı, karakter oluşturma ve ödül gösterisi DEĞİŞMEZ. JS, kayıt anahtarı ve kayıt biçimi değişmez.
Her renk kararı kontrast denetimiyle (kanit/kontrast-*.json) doğrulandı. usage: patch_v29d_kfs_tum.py <v29c.html> <v29d.html> (ters: --revert)"""
import hashlib, sys
BASE = 'cc71d1ad43854a425a664ac0d5d1c422a2baed1fc2b734cd08430ceffb74532f'
R = '#app #modal:not(.km3114home):not(.km329create) #modalBody:is(.km231inventory,.km3143forge)'
PAPER = 'linear-gradient(180deg,#efe5d1,#e5d8c8 50%,#dccfbf)'
CARD = 'linear-gradient(180deg,#f6efe2,#eadfcd)'
INK = '#3e3024'
MUTED = '#5f4c3a'
CSS = f"""<style id="km29dKfsTum">
/* V29d: KFS arayüz dili — bütün iç menüler. Özgüllük (3,3,0)+: eski #modal:not()x3 #modalBody (2,3,0) kurallarını geçer. */
{R}{{background:radial-gradient(130px 80px at 0 0,#7f6a5a2b,transparent 70%),radial-gradient(150px 90px at 100% 100%,#7f6a5a26,transparent 70%),{PAPER}!important;color:{INK}!important;box-shadow:inset 0 0 0 2px #8a653a,inset 0 0 0 5px #efe5d1,inset 0 0 0 6px #bd945599!important}}
/* koyu kalan bantlar: başlık + alt gezinme */
{R} :is(.km3106head,.km3126head,.km3141header,.km3146head,.km3162head,.km364head){{background:var(--km-ui-title)!important;color:var(--km-ui-ivory)!important}}
{R} :is(.km3106head,.km3126head,.km3141header,.km3146head,.km3162head,.km364head) *{{color:var(--km-ui-ivory)!important}}
{R} .km364nav{{background:linear-gradient(180deg,#3c2c22,#2a1f17)!important}}
/* kartlar */
{R} :is(.km3126boss,.km3126arenaHero,.km3124banner,.km3124card,.km3131score,.km324section,.km324task,.km3141order,.km3127item,.km3143xp,.worldinfo,.km215attributes,.km200cap,.km3126sig,.km3139eventtabs>span,.km324status>div,.km3124card>i,.km3127item>i,.km3145row,.km3145summary,.km201Chapter,.km3131week>div,.km205clock,.km3135step,.km3135tal,.km3135stats>span,.km3135summary,.km3135next,.km3135req>span,.km3157extra,.km3144stats>div,.km3127stats>div,.km3131timer>span,.km364name,[class*="km-g01-"]){{background:{CARD}!important;border:1px solid #bd9455!important;box-shadow:0 1px 0 #aca29866,inset 0 1px #fff9!important;color:{INK}!important}}
{R} .km324task{{background:linear-gradient(180deg,#fbf6ec,#efe5d5)!important}}
/* ay penceresi vitrini */
{R} :is(.km3127hero,.km364hero,.km3134stage){{background:radial-gradient(circle at 50% 46%,#fbf7ee 0,#f1e8d8 34%,#e4d6c2 35.2%,#efe5d1 36.4%,#e3d5c1 70%,#d8c9b4)!important;border:1px solid #bd9455!important;color:{INK}!important}}
/* ızgara ve yuvalar */
{R} .km364grid{{background:#e5d8c8!important;border:1px solid #c7b7a6!important}}
{R} :is(.km364cell,.km364slot){{background:radial-gradient(circle at 50% 45%,#d7ccbf,#bfb3a4)!important;border:1px solid #aca298!important}}
{R} .km364cell.km200locked{{background:repeating-linear-gradient(135deg,#c9beb0 0 6px,#bfb3a4 6px 12px)!important}}
/* düğmeler */
{R} button:not(.km364x){{background:linear-gradient(180deg,#f6efe2,#e1d2c3)!important;color:{INK}!important;border:1px solid #aca298!important;box-shadow:0 2px 0 #aca29888,inset 0 1px #fff!important;text-shadow:none!important}}
{R} :is(button.primary,button.modalAction,.km3126boss,.km3124card,.km3127item,.km3126arenaHero){{color:{INK}!important}}
{R} :is(button.primary,button.modalAction,#worldGo){{background:var(--km-ui-action)!important;color:var(--km-ui-ivory)!important;border:1px solid #e0c788!important;border-radius:22px!important;box-shadow:0 2px 0 #4a1f15,inset 0 1px #ffd9a855!important;text-shadow:0 1px 0 #3a160f!important}}
{R} :is(button.primary,button.modalAction,#worldGo) *{{color:var(--km-ui-ivory)!important}}
{R} :is(.km3128tabs,.km3139eventtabs) button{{border-radius:8px!important}}
{R} :is(.km3128tabs,.km3139eventtabs) button:is(.on,.active,[aria-pressed="true"],[aria-selected="true"]){{background:var(--km-ui-selected)!important;border-color:#8a653a!important}}
{R} button:disabled{{background:linear-gradient(180deg,#ddd3c6,#cdc1b2)!important;color:#5a4e44!important;box-shadow:none!important}}
{R} :is(.km364head,.km3106head,.km3126head,.km3141header,.km3146head,.km3162head) button{{background:var(--km-ui-action)!important;color:var(--km-ui-ivory)!important;border:1px solid #e0c788!important}}
{R} .km364nav button{{background:radial-gradient(circle at 50% 40%,#5a4434,#2e221a)!important;color:var(--km-ui-ivory)!important;border:1px solid #8a653a!important}}
{R} .km364nav button *{{color:var(--km-ui-ivory)!important}}
{R} .km364nav button:is(.on,.active,[aria-pressed="true"]){{background:var(--km-ui-action)!important}}
/* ilerleme çubukları */
{R} :is(.km3143xpbar,.km324bar){{background:#cdbfae!important}}
/* yazı: koyu bantlar, ana eylem düğmeleri ve harita resmi dışında her metin mürekkep */
{R} *:not(:is(.km3106head,.km3126head,.km3141header,.km3146head,.km3162head,.km364head,.km364nav,.worldscene,button.primary,button.modalAction,#worldGo,.km333ic,.km194Icon,.km193Seal,.km3135tal>i,.km3135step>i,.km364node>.item) *):not(:is(button.primary,button.modalAction,#worldGo,.km333ic,.km194Icon,.km193Seal,.km3135tal>i,.km3135step>i,.km364node>.item)){{color:{INK}!important}}
/* anlamlı vurgular: parşömende koyu tonları */
{R} :is(em,.km3126loot,.km364power,strong){{color:#7a4a12!important}}
{R} .km364cell .mark{{color:#2f7a3a!important}}
{R} :is(.ok,.good,.green,.km3126live){{color:#2f6b3a!important}}
{R} :is(.bad,.red,.warn,.danger){{color:#8a2a1e!important}}
{R} :is(small,.sub,.km3106note,.km341note){{color:{MUTED}!important}}
{R} :is(h1,h2,h3,h4){{color:#5a3218!important}}
{R} :is(.km3126head,.km3106head,.km3141header,.km3146head,.km3162head,.km364head) :is(h1,h2,h3,h4,small,p){{color:var(--km-ui-ivory)!important}}
/* çanta ad şeridi: KFS açık kurdele + mürekkep yazı */
{R} .km364name b{{background:linear-gradient(90deg,transparent,#e1cfb6 14%,#e9dcc6 50%,#e1cfb6 86%,transparent)!important}}
/* son söz: koyu bant ve simge yazıları açık kalır (vurgu kurallarından sonra) */
{R} :is(.km3106head,.km3126head,.km3141header,.km3146head,.km3162head,.km364head) :is(*,strong,em){{color:var(--km-ui-ivory)!important}}
{R} :is(.km333ic,.km194Icon,.km193Seal,.km3135tal>i,.km3135step>i,.km364node>.item){{color:var(--km-ui-ivory)!important}}
{R} .km364ring .center{{color:#3e3024!important;text-shadow:0 1px 0 #fff8!important}}
/* V29c boss menüsü düzeltmesi: kilitli düğme yazısı 2.29 kontrasttı */
#app #modal.km3106open #modalBody.km3106body:has(.km27tabs) .km27card button:disabled{{background:linear-gradient(180deg,#ddd3c6,#cdc1b2)!important;color:#5a4e44!important;text-shadow:none!important}}
</style>
"""
def edits():
    return [('<style id="km29cKfsUi">', CSS + '<style id="km29cKfsUi">')]
def sha(b): return hashlib.sha256(b).hexdigest()
if __name__ == '__main__':
    if sys.argv[1] == '--revert':
        s = open(sys.argv[2], encoding='utf-8').read()
        for a, b in reversed(edits()):
            assert s.count(b) == 1, b[:80]; s = s.replace(b, a)
        out = s.encode('utf-8'); assert sha(out) == BASE, 'revert mismatch'
        open(sys.argv[3], 'wb').write(out); print('reverted', sha(out)); sys.exit()
    raw = open(sys.argv[1], 'rb').read(); assert sha(raw) == BASE, 'base mismatch ' + sha(raw)
    s = raw.decode('utf-8')
    for a, b in edits():
        assert s.count(a) == 1, ('anchor', a[:80], s.count(a)); s = s.replace(a, b)
    out = s.encode('utf-8'); open(sys.argv[2], 'wb').write(out); print('V29d', sha(out), len(out))
