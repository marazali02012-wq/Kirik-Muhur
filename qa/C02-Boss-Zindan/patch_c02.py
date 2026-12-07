"""C02 boss sistemi İZOLE ADAY yaması (C01 adayının üstüne). Yayınlama yok, ana index.html'e dokunmaz.

Taban: C01 adayı (HTML SHA256 e36b9f3a...; qa/C01-Ekipman-Fuzyon/build_candidate.sh ile üretilir).
Kullanım: python3 -I patch_c02.py c01.html c02.html

Değişiklikler (hepsi tek tek çapa doğrulamalı, deterministik):
  1) KM27_FAM: sunucu 'boss-v2' kataloğundaki (online/.../20261206000008_boss_v2_katalog.sql) Sv160–500 19 aile
     ve 3 Peri ailesi istemciye eklenir. Kimlik, ad, seviye, yeniden doğma ve bölge sunucuyla birebir
     (test/c02_parite.test.js). Görsel sütunu mevcut özgün boss görselleri arasından döner (yeni varlık yok).
  2) KM27_DEFS: Peri aileleri Kişisel Boss (B3) listesine girmez (sunucu in_b3=false ile aynı).
  3) KM29_B2X: yeni ailelerin B2 gelişim havuzu sunucu b2_extras ile aynı.
  4) <script id="km-c02">: Peri boss kapısı ve Peri ganimet kademesi (km_c02_adapter.js).
"""
import hashlib, sys
from pathlib import Path

BASE = 'e36b9f3af495296b0df1d14a8a521987f262340a20a33473f295e34be7da9d56'
HERE = Path(__file__).resolve().parent
ANCHOR = b'</script>\n</body></html>'

# Sunucu boss-v2 kataloğu (0008) — [kimlik, ad, Sv, yeniden doğma sn, bölge, b2_extras]
V2 = [
    ('KM-B160', 'Kor Ağızlı', 160, 3600, 3, ('upgrade_stone', 'pet_evo')),
    ('KM-B175', 'Kül Yılanı', 175, 3900, 3, ('gem', 'wing_essence')),
    ('KM-B190', 'Kıvılcım Gövdesi', 190, 4200, 3, ('upgrade_stone', 'mount_evo')),
    ('KM-B200', 'Yayla Bekçisi', 200, 4500, 3, ('gem', 'pet_evo')),
    ('KM-B220', 'Kırık Kristal', 220, 4800, 4, ('upgrade_stone', 'wing_essence')),
    ('KM-B240', 'Prizma Avcısı', 240, 5100, 4, ('gem', 'mount_evo')),
    ('KM-B260', 'Jeot Kalkanı', 260, 5400, 4, ('upgrade_stone', 'pet_evo')),
    ('KM-B280', 'Yankı Taşı', 280, 5700, 4, ('gem', 'wing_essence')),
    ('KM-B300', 'Derin Kalp', 300, 6000, 4, ('upgrade_stone', 'mount_evo')),
    ('KM-B320', 'Sis Muhafızı', 320, 6300, 5, ('gem', 'pet_evo')),
    ('KM-B340', 'Pus Mızrağı', 340, 6600, 5, ('upgrade_stone', 'wing_essence')),
    ('KM-B360', 'Sur Hayaleti', 360, 6900, 5, ('gem', 'mount_evo')),
    ('KM-B380', 'Çan Nöbetçisi', 380, 7200, 5, ('upgrade_stone', 'pet_evo')),
    ('KM-B400', 'Kale Efendisi', 400, 7200, 5, ('gem', 'wing_essence')),
    ('KM-B420', 'Mühür Kıran', 420, 7200, 6, ('upgrade_stone', 'mount_evo')),
    ('KM-B440', 'Son Rün', 440, 7200, 6, ('gem', 'pet_evo')),
    ('KM-B460', 'Boşluk Bağı', 460, 7200, 6, ('upgrade_stone', 'wing_essence')),
    ('KM-B480', 'Yeminsiz', 480, 7200, 6, ('gem', 'mount_evo')),
    ('KM-B500', 'Mühür Çekirdeği', 500, 7200, 6, ('upgrade_stone', 'pet_evo')),
    ('KM-B501', 'Peri Kökü', 500, 7200, 7, ('wing_essence', 'pet_evo')),
    ('KM-B502', 'Çiy Işığı', 500, 7200, 7, ('mount_evo', 'gem')),
    ('KM-B503', 'Ay Pervanesi', 500, 7200, 7, ('wing_essence', 'upgrade_stone')),
]
VISUALS = ('tower', 'individual', 'world')

FAM_OLD = "['KM-B150','Kadim Kolos',150,3600,2,'world','boss']]);"
DEFS_OLD = "const KM27_DEFS=Object.freeze(['1','2','3'].flatMap(z=>KM27_FAM.map(f=>km27Def(f,z))));"
DEFS_NEW = "const KM27_DEFS=Object.freeze(['1','2','3'].flatMap(z=>KM27_FAM.filter(f=>z!=='3'||f[4]!==7).map(f=>km27Def(f,z))));"
B2X_OLD = "'KM-B150':['wing_essence','pet_evo']});"


def fam_rows():
    return ''.join(",['%s','%s',%d,%d,%d,'%s','boss']" % (i, n, lv, r, reg, VISUALS[k % 3])
                   for k, (i, n, lv, r, reg, _) in enumerate(V2))


def b2x_rows():
    return ''.join(",'%s':[%s]" % (i, ','.join("'%s'" % x for x in ex)) for (i, _, _, _, _, ex) in V2)


def edits():
    return [
        (FAM_OLD, "['KM-B150','Kadim Kolos',150,3600,2,'world','boss']" + fam_rows() + ']);'),
        (DEFS_OLD, DEFS_NEW),
        (B2X_OLD, "'KM-B150':['wing_essence','pet_evo']" + b2x_rows() + '});'),
    ]


def block():
    adapter = (HERE / 'km_c02_adapter.js').read_text('utf-8')
    if '</script' in adapter.lower():
        raise ValueError('script terminator inside module')
    return ('\n<script id="km-c02">\n' + adapter + '\n</script>\n').encode('utf-8')


def apply(src, dst):
    b = Path(src).read_bytes()
    if hashlib.sha256(b).hexdigest() != BASE:
        raise ValueError('unexpected base SHA256 ' + hashlib.sha256(b).hexdigest())
    if b.count(ANCHOR) != 1 or b'id="km-c02"' in b:
        raise ValueError('anchor mismatch')
    s = b.decode('utf-8')
    for old, new in edits():
        if s.count(old) != 1:
            raise ValueError('edit anchor count %d: %s' % (s.count(old), old[:60]))
        s = s.replace(old, new)
    out = s.encode('utf-8')
    blk = block()
    at = out.index(ANCHOR) + len(b'</script>\n')
    out = out[:at] + blk + out[at:]
    # Ters kontrol: blok çıkarılıp düzenlemeler geri alınınca taban birebir.
    r = (out[:at] + out[at + len(blk):]).decode('utf-8')
    for old, new in edits():
        r = r.replace(new, old)
    if r.encode('utf-8') != b:
        raise ValueError('reverse mismatch')
    Path(dst).write_bytes(out)
    print('HTML SHA256', hashlib.sha256(out).hexdigest(), 'bytes', len(out))
    return out


if __name__ == '__main__':
    apply(*sys.argv[1:3])
