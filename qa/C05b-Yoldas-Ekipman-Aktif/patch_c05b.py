"""C05b yoldaş ekipmanı + aktif beceriler + VIP haftalık Çiftlik Kartı İZOLE ADAY yaması (C05 adayının üstüne).
Yayınlama yok, ana index.html'e dokunmaz.

Taban: C05 adayı (HTML SHA256 fec62af4...; qa/C05-Pet-Binek-Kanat-Evrim/build_candidate.sh ile üretilir).
Kullanım: python3 -I patch_c05b.py c05.html c05b.html

Değişiklikler (tek çapa doğrulamalı, deterministik, ters kontrollü):
  1) Kayıt: kayıt anahtarı (SAVE_V32) DEĞİŞMEZ; kayıt nesnesine ek alan `cmp505` yazılır (kmC05bSan ile süzülür).
  2) Yükleme: `cmp505` kmC05bSan ile süzülerek alınır.
  3) Yeni oyun: `cmp505` sıfırlanır.
  4) C04 Deneyim dükkânı satırı: haftalık kota paydası VIP ekli üst sınırı (l.wCap) gösterir; ek yoksa C04 değeri aynen.
  5) <script id="km-c05b">: km_c05b_adapter.js.
"""
import hashlib, sys
from pathlib import Path

BASE = 'fec62af4b594f497897399ab843e0b28b109b0b63262a0a3fde094b879e7fc19'
HERE = Path(__file__).resolve().parent
ANCHOR = b'</script>\n</body></html>'


def edits():
    return [
        ("kmC04San(src.xp404):null,",
         "kmC04San(src.xp404):null,cmp505:src.classId&&src.cmp505&&typeof kmC05bSan==='function'?kmC05bSan(src.cmp505):null,"),
        ("?kmC04San(old.xp404):null;",
         "?kmC04San(old.xp404):null;state.cmp505=typeof kmC05bSan==='function'&&old.cmp505?kmC05bSan(old.cmp505):null;"),
        ("state.xp404=null;", "state.xp404=null;state.cmp505=null;"),
        ("Elde ${x.inv[it.id]} · Kalan bugün ${l.d}/${l.dayCap}${it.week?' · hafta '+l.w+'/'+it.week:''}",
         "Elde ${x.inv[it.id]} · Kalan bugün ${l.d}/${l.dayCap}${it.week?' · hafta '+l.w+'/'+(l.wCap||it.week):''}"),
    ]


def block():
    adapter = (HERE / 'km_c05b_adapter.js').read_text('utf-8')
    if '</script' in adapter.lower():
        raise ValueError('script terminator inside module')
    return ('\n<script id="km-c05b">\n' + adapter + '\n</script>\n').encode('utf-8')


def apply(src, dst):
    b = Path(src).read_bytes()
    if hashlib.sha256(b).hexdigest() != BASE:
        raise ValueError('unexpected base SHA256 ' + hashlib.sha256(b).hexdigest())
    if b.count(ANCHOR) != 1 or b'id="km-c05b"' in b:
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
    r = (out[:at] + out[at + len(blk):]).decode('utf-8')
    for old, new in edits():
        if r.count(new) != 1:
            raise ValueError('reverse count')
        r = r.replace(new, old)
    if r.encode('utf-8') != b:
        raise ValueError('reverse mismatch')
    Path(dst).write_bytes(out)
    print('HTML SHA256', hashlib.sha256(out).hexdigest(), 'bytes', len(out))
    return out


if __name__ == '__main__':
    apply(*sys.argv[1:3])
