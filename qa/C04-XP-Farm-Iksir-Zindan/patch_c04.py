"""C04 XP / çevrim dışı eğitim / iksir / zindan gelişimi İZOLE ADAY yaması (C03 adayının üstüne). Yayınlama yok, ana index.html'e dokunmaz.

Taban: C03 adayı (HTML SHA256 2308856f...; qa/C03-Ekonomi-Etkinlik/build_candidate.sh ile üretilir).
Kullanım: python3 -I patch_c04.py c03.html c04.html

Değişiklikler (hepsi tek çapa doğrulamalı, deterministik, ters kontrollü):
  1) Kayıt: kayıt anahtarı (SAVE_V32) DEĞİŞMEZ; kayıt nesnesine ek alan `xp404` yazılır (kmC04San ile süzülür).
  2) Yükleme: `xp404` kmC04San ile süzülerek alınır.
  3) Yeni oyun: `xp404` sıfırlanır.
  4) <script id="km-c04">: km_c04_adapter.js (iksirler, Çiftlik Kartı, seviye ödülleri, XP zindanı/arena ustalığı, dükkan bölümü).
     XP motoru (km3132Award, km121Claim, km3132Settle) yeniden yazılmaz; yalnız sarılır.
"""
import hashlib, sys
from pathlib import Path

BASE = '2308856f1ee5740738d617eeb447db63f530d4e2c17730e9a275918299275ed1'
HERE = Path(__file__).resolve().parent
ANCHOR = b'</script>\n</body></html>'


def edits():
    return [
        ("kmC03San(src.eco303):null,",
         "kmC03San(src.eco303):null,xp404:src.classId&&src.xp404&&typeof kmC04San==='function'?kmC04San(src.xp404):null,"),
        ("?old.eco303:null;",
         "?old.eco303:null;state.xp404=typeof kmC04San==='function'&&old.xp404?kmC04San(old.xp404):null;"),
        ("state.eco303=null;", "state.eco303=null;state.xp404=null;"),
    ]


def block():
    adapter = (HERE / 'km_c04_adapter.js').read_text('utf-8')
    if '</script' in adapter.lower():
        raise ValueError('script terminator inside module')
    return ('\n<script id="km-c04">\n' + adapter + '\n</script>\n').encode('utf-8')


def apply(src, dst):
    b = Path(src).read_bytes()
    if hashlib.sha256(b).hexdigest() != BASE:
        raise ValueError('unexpected base SHA256 ' + hashlib.sha256(b).hexdigest())
    if b.count(ANCHOR) != 1 or b'id="km-c04"' in b:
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
