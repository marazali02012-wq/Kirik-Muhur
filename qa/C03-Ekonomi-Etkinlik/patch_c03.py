"""C03 ekonomi ve etkinlik İZOLE ADAY yaması (C02 adayının üstüne). Yayınlama yok, ana index.html'e dokunmaz.

Taban: C02 adayı (HTML SHA256 f8842e6e...; qa/C02-Boss-Zindan/build_candidate.sh ile üretilir).
Kullanım: python3 -I patch_c03.py c02.html c03.html

Değişiklikler (hepsi tek çapa doğrulamalı, deterministik, ters kontrollü):
  1) Kayıt: mevcut kayıt anahtarı (SAVE_V32) DEĞİŞMEZ; kayıt nesnesine ek alan `eco303` yazılır (kmC03San ile süzülür).
  2) Yükleme: `eco303` ham olarak alınır, ilk gün geçişinde kmC03San/kmC03Roll ile süzülür.
  3) Yeni oyun: `eco303` sıfırlanır.
  4) Cüzdan: harcama yollarına 'shop' eklenir (dükkan yalnız oyun içi altın/ruh tozu harcar).
  5) <script id="km-c03">: km_c03_adapter.js (20 tur, aktiflik, 7 gün/aylık giriş, geri kazanma, dükkan, ödül merkezi, takvim).
"""
import hashlib, sys
from pathlib import Path

BASE = 'f8842e6ec294da63a627dc8f101dc59aa4b054a67c9875e10b9be8b991e32478'
HERE = Path(__file__).resolve().parent
ANCHOR = b'</script>\n</body></html>'


def edits():
    return [
        ("event131:km3131Ledger(src),",
         "event131:km3131Ledger(src),eco303:src.classId&&src.eco303&&typeof kmC03San==='function'?kmC03San(src.eco303):null,"),
        ("state.mat29=km29MatSan(old.mat29);",
         "state.mat29=km29MatSan(old.mat29);state.eco303=old.eco303&&typeof old.eco303==='object'&&!Array.isArray(old.eco303)?old.eco303:null;"),
        ("state.mat29=null;", "state.mat29=null;state.eco303=null;"),
        ("const spend=['forge','fusion','gem-craft','appearance','companion','fate','boss-fee'].includes(route)",
         "const spend=['forge','fusion','gem-craft','appearance','companion','fate','boss-fee','shop'].includes(route)"),
    ]


def block():
    adapter = (HERE / 'km_c03_adapter.js').read_text('utf-8')
    if '</script' in adapter.lower():
        raise ValueError('script terminator inside module')
    return ('\n<script id="km-c03">\n' + adapter + '\n</script>\n').encode('utf-8')


def apply(src, dst):
    b = Path(src).read_bytes()
    if hashlib.sha256(b).hexdigest() != BASE:
        raise ValueError('unexpected base SHA256 ' + hashlib.sha256(b).hexdigest())
    if b.count(ANCHOR) != 1 or b'id="km-c03"' in b:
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
        r = r.replace(new, old)
    if r.encode('utf-8') != b:
        raise ValueError('reverse mismatch')
    Path(dst).write_bytes(out)
    print('HTML SHA256', hashlib.sha256(out).hexdigest(), 'bytes', len(out))
    return out


if __name__ == '__main__':
    apply(*sys.argv[1:3])
