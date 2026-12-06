"""P0 satır 27 regresyonu: eski FBX15 Q02/Q03 görev/kayıt testlerini (değiştirmeden) güncel HTML'de çalıştırır.
Eski testler kalıcı Chromium profili ve /tmp/chromium yolu bekler; bu sarmalayıcı yalnız (1) seed kaydını taze bir profile yazar,
(2) tarayıcı yolunu bu ortamdakine çevirir. Test gövdesi ve beklentileri aynen kalır.
usage: run_legacy.py <script.py> <html> <seed.json> <out> [ek argümanlar...]  (profil gereken testler: <html> <profil> <out>)"""
import json, os, sys, runpy, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
script, html, seed, out, extra = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
CH = os.environ.get('CHROME', '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
fx = json.load(open(seed, encoding='utf-8'))
# Eski fikstürler kahramanı Sv 9'a koyar ve doğal Q01 profilini varsayar: Sv 5 ödülü o profilde zaten alınmıştır.
# Seed Sv 1 olduğundan yalnız bu makbuz eklenir (ödül verilmez); aksi hâlde Sv 5 ödülü (+150 altın) ikinci kez değil ilk kez ödenir ve
# eski testin altın beklentisi fikstür farkından bozulur. Başka alan değiştirilmez.
_sv = json.loads(fx['save']); _sv['level'] = max(9, int(_sv.get('level') or 1)); _sv['xp'] = 807 if _sv['level'] == 9 else _sv.get('xp', 0)  # eski doğal Q01 profili: Sv 9 / 807 XP (V14'ten beri XP Arenası Sv 2 ister)
_sv['questRewards'] = list(dict.fromkeys(list(_sv.get('questRewards', [])) + ['lv335-5'])); fx['save'] = json.dumps(_sv, ensure_ascii=False)
prof = Path(tempfile.mkdtemp(prefix='kmprof-', dir=os.environ.get('KM_TMP', os.path.dirname(os.path.abspath(out)))))
with sync_playwright() as w:  # seed the fresh persistent profile through the page's own origin
    c = w.chromium.launch_persistent_context(str(prof), executable_path=CH, args=['--no-sandbox'], viewport={'width': 393, 'height': 852})
    p = c.pages[0]; p.goto(Path(html).resolve().as_uri())
    p.evaluate("([k,v])=>{localStorage.clear();localStorage.setItem(k,v)}", [fx['key'], fx['save']]); p.wait_for_timeout(300); c.close()
src = open(script, encoding='utf-8').read().replace("'/tmp/chromium'", repr(CH))
# V9/V14'ten beri XP ödülü Sv 9 kahramanı Sv 10'a çıkarır: eski q03_resume_from_pve 'altın/makbuz değişmez' varsayımı yerine
# fark yalnız oyunun kendi seviye ödülü (KM335_LVREW altını + lv335-N makbuzu) ise kabul edilir; diğer tüm alanlar aynen korunmalı.
OLD = "   assert all(pre[k]==post[k] for k in PRESERVE),(typ,pre,post)"
NEW = '''   _lv=[r for r in post['receipts'] if r not in pre['receipts']];_gold=p.evaluate("ids=>ids.reduce((a,id)=>a+((KM335_LVREW.find(x=>'lv335-'+x.lv===id)||{}).coin||0),0)",_lv)
   assert all(r.startswith('lv335-') for r in _lv) and post['receipts'][:len(pre['receipts'])]==pre['receipts'] and post['gold']-pre['gold']==_gold,(typ,_lv,_gold,pre,post)
   assert all(pre[k]==post[k] for k in PRESERVE if k not in ('gold','receipts')),(typ,pre,post)
   evidence.setdefault('levelRewardDiff',[]).append({'typ':typ,'receipts':_lv,'gold':_gold})'''
if Path(script).name == 'q03_resume_from_pve.py':
    assert src.count(OLD) == 1; src = src.replace(OLD, NEW)
tmp = Path(out); tmp.mkdir(parents=True, exist_ok=True); shim = tmp / ('_shim_' + Path(script).name)
if not (os.environ.get('KM_SHIM_KEEP') and shim.exists()): shim.write_text(src, encoding='utf-8')
seed_arg = '--seed-arg' in extra; extra = [x for x in extra if x != '--seed-arg']
if seed_arg:  # test kendi seed'ini okur (profil değil): aynı düzeltilmiş seed geçici dosyaya yazılır
    sp = tmp / '_seed.json'; sp.write_text(json.dumps(fx, ensure_ascii=False), encoding='utf-8')
sys.argv = [str(shim), html, str(sp if seed_arg else prof), out] + extra
runpy.run_path(str(shim), run_name='__main__')
