"""C05 pet / binek / kanat evrim becerileri İZOLE ADAY yaması (C04 adayının üstüne). Yayınlama yok, ana index.html'e dokunmaz.

Taban: C04 adayı (HTML SHA256 532e129d...; qa/C04-XP-Farm-Iksir-Zindan/build_candidate.sh ile üretilir).
Kullanım: python3 -I patch_c05.py c04.html c05.html

Değişiklikler (tek çapa doğrulamalı, deterministik, ters kontrollü):
  1) deal(): mevcut Mühür Darbesi boss çarpanı (1,05) kmC05BossMul() ile okunur (Evre 8 kanat becerisi %8). Beceri yoksa 1,05 aynen.
  2) <script id="km-c05">: km_c05_adapter.js. Kayıt alanı EKLENMEZ; beceriler mevcut seviye/evreden türetilir.
"""
import hashlib, sys
from pathlib import Path

BASE = '532e129d94e1ef7dc1303b38cfde4ec1afe2ce8602210871b22df17341ab87ea'
HERE = Path(__file__).resolve().parent
ANCHOR = b'</script>\n</body></html>'


def edits():
    return [
        ("e.boss&&km3157Skill()?1.05:1,",
         "e.boss&&km3157Skill()?(typeof kmC05BossMul==='function'?kmC05BossMul():1.05):1,"),
    ]


def block():
    adapter = (HERE / 'km_c05_adapter.js').read_text('utf-8')
    if '</script' in adapter.lower():
        raise ValueError('script terminator inside module')
    return ('\n<script id="km-c05">\n' + adapter + '\n</script>\n').encode('utf-8')


def apply(src, dst):
    b = Path(src).read_bytes()
    if hashlib.sha256(b).hexdigest() != BASE:
        raise ValueError('unexpected base SHA256 ' + hashlib.sha256(b).hexdigest())
    if b.count(ANCHOR) != 1 or b'id="km-c05"' in b:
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
