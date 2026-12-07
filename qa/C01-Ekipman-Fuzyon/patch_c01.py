"""C01 ekipman yıldız/füzyon İZOLE ADAY yaması. Yayınlama yok, ana index.html'e dokunmaz.

Taban: V30a + P0-Q01 güvenli bekleme adayı (HTML SHA256 8ba4e037...). Taban yalnız şu zincirle üretilir:
  releases/P0-V30a-Yoldas-Gelisim/*.part00+part01 -> ZIP -> index.html (7815ef66...)
  -> qa/P0-Q01-Gate-Safe-Wait/patch_gate_wait.py -> 8ba4e037...
Kullanım: python3 -I patch_c01.py taban.html cikti.html
Yama tek bir <script id="km-c01"> + <style id="km-c01-css"> bloğunu </body> önüne ekler; ters işlem birebir tabanı verir.
"""
import hashlib, sys
from pathlib import Path

BASE = '8ba4e037da39661e3825766bc316cd5da0dfdd4630b78a201605ef85ec9f07e9'
HERE = Path(__file__).resolve().parent
ANCHOR = b'</script>\n</body></html>'


def block():
    core = (HERE / 'km_c01_core.js').read_text('utf-8')
    adapter = (HERE / 'km_c01_adapter.js').read_text('utf-8')
    css = (HERE / 'km_c01.css').read_text('utf-8')
    for s in (core, adapter):
        if '</script' in s.lower():
            raise ValueError('script terminator inside module')
    return ('\n<style id="km-c01-css">\n' + css + '</style>\n<script id="km-c01">\n' + core + '\n' + adapter + '\n</script>\n').encode('utf-8')


def apply(src, dst):
    b = Path(src).read_bytes()
    if hashlib.sha256(b).hexdigest() != BASE:
        raise ValueError('unexpected base SHA256 ' + hashlib.sha256(b).hexdigest())
    if b.count(ANCHOR) != 1 or b'id="km-c01"' in b:
        raise ValueError('anchor mismatch')
    blk = block()
    at = b.index(ANCHOR) + len(b'</script>\n')
    out = b[:at] + blk + b[at:]
    if out[:at] + out[at + len(blk):] != b:
        raise ValueError('reverse mismatch')
    Path(dst).write_bytes(out)
    print('HTML SHA256', hashlib.sha256(out).hexdigest(), 'bytes', len(out))
    return out


if __name__ == '__main__':
    apply(*sys.argv[1:3])
