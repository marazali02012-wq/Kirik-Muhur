"""Independent provenance and outcome checks for run 48061537387's original ZIPs."""
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from PIL import Image

width, name, expected = int(sys.argv[1]), sys.argv[2], sys.argv[3].lower()
assert width in (320, 412)
assert re.fullmatch('[a-f0-9]{64}', expected)
data = Path(name).read_bytes()
assert hashlib.sha256(data).hexdigest() == expected, 'artifact SHA256 does not match'
with zipfile.ZipFile(io.BytesIO(data)) as z:
    assert z.testzip() is None
    def read(file):
        matches = [i for i in z.namelist() if i.rstrip('/').split('/')[-1] == file]
        assert len(matches) == 1, (file, matches)
        return z.read(matches[0])
    checks = read('html-check.txt').decode().splitlines()
    assert checks == ['/tmp/km-natural/index.html: OK', '/tmp/km-natural/side.html: OK'], checks
    r = json.loads(read('sonuc.json'))
    assert r['width'] == width and r['end']['cls'] == 'scout' and r['end']['gen'] == 'f'
    assert r['passed'] is True and not any(r[k] for k in ('days','fails','errors'))
    assert [(m['mission'],m['receipt']) for m in r['missions']] == [(i,1) for i in range(11)]
    assert r['locked_before'] == 'locked' and r['end']['rc'].count('side327-ember') == 1
    h = r['hunt']
    assert h['baslangic']['m'] >= 11 and h['baslangic']['status'] == 'available'
    assert h['kabul']['st'] == {'st':'active','n':0} and h['kabul']['zone'] == 'ashpass'
    for key in ('ara-av','ara-acilis'):
        assert h[key]['st'] == {'st':'active','n':1} and h[key]['receipt'] == 0 and h[key]['manual']
    p = h['odul']
    assert p['zone']=='ashpass' and p['native'] and p['rw']=='side327-ember'
    assert p['st']=={'st':'done','n':4} and p['receipt']==1 and p['other'] is None
    assert p['payout'] == {'coin':130,'xp':170,'mat':4,'npcId':'hermit'}
    assert [p['values'][x] for x in ('ALTIN','XP','RUH TOZU')] == ['+130','+170','+4']
    for key in ('son-acilis-1','son-acilis-2'):
        assert all(h[key][k] == p[k] for k in ('st','receipt','gold','totalXp','mat'))
        assert h[key]['rw'] != 'side327-ember'
    log = read('browser.log').decode('utf-8')
    assert 'PASS ' in log and log.count('MISSION ') == 11
    for key in ('kabul','ara-av','ara-acilis','odul','son-acilis-1','son-acilis-2'):
        with Image.open(io.BytesIO(read(key+'.jpg'))) as im:
            assert im.size == (width, {320:568,412:915}[width]), (key,im.size)
            im.verify()
    print(json.dumps(dict(width=width,zip_sha256=expected,minutes=r['wall_min'],final={k:p[k] for k in ('gold','totalXp','mat','receipt')},payout=p['payout']),ensure_ascii=False))
