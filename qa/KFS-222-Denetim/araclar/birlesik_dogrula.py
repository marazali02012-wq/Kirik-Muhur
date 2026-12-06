"""V29b birleştirme iddialarının çalışan tablolarla doğrulanması (iddia başına bir assert; biri düşerse çıkış 1)."""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8')); ok = 0; bad = []
def chk(ad, c):
    global ok
    if c: ok += 1
    else: bad.append(ad)
chk('yıldız adları kullanıcı kuralı', d['starNames'][1:] == ['Beyaz', 'Turuncu', 'Kırmızı', 'Yeşil', 'Çok renkli'])
chk('çanta 84 / depo 72', d['bagCap'] == 84 and d['depotCap'] == 72)
chk('çanta 42+7×6, depo 42+5×6', 42 + 6 * len(d['bagRules']['bag']) == 84 and 42 + 6 * len(d['bagRules']['depot']) == 72)
chk('10 yuva', len(d['slots']) == 10 and 'legs' in d['slots'])
chk('24 kademe, R24 Sv500', len(d['tier']) - 1 == 24 and d['req'][24] == 500)
chk('boss aileleri Sv≤150', max(f[2] for f in d['fam']) == 150)
chk('boss ganimetinde 4★/5★ yok (10 000 × 24)', all(m['stars'][4] == 0 and m['stars'][5] == 0 for m in d['mc']))
chk('boss en yüksek kademe R10', max(m['tier'] for m in d['mc']) == 10)
chk('B2 malzeme zarı %35 ±2', all(abs(v / m['n'] - .35) < .02 for m in d['mc'] if m['bz'] == '2' for v in m['mats'].values()))
chk('B1/B3 malzeme yok', all(not m['mats'] for m in d['mc'] if m['bz'] != '2'))
chk('ekipman oranı B1 30 / B2 40 / B3 70 ±2', all(abs(m['gear'] / m['n'] - {'1': .3, '2': .4, '3': .7}[m['bz']]) < .02 for m in d['mc']))
chk('Sınav Mührü 10 kırık + 200 altın', d['seal']['need'] == 10 and d['seal']['gold'] == 200)
chk('pet/binek tavanı 10', d['cmax'] == 10)
chk('XP zorluk ilk zafer altını 0/400/1500/4000', [x['gold'] for x in d['diff']] == [0, 400, 1500, 4000])
chk('çevrim dışı tavan 1200 dk', d['offline']['cap'] == 1200)
chk('sayfa hatası yok', not d.get('pageErrors'))
print('birleşik doğrulama', ok, '/', ok + len(bad), 'düşen:', bad); sys.exit(1 if bad else 0)
