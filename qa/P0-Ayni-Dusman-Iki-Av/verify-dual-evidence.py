"""Independent evidence check, without writing state to the game."""
import json, sys
from pathlib import Path
for file in map(Path,sys.argv[1:]):
    r=json.loads(file.read_text())
    assert r['passed'] and not r['fails'] and not r['errors'] and not r['days']
    assert r['classId']=='scout' and r['gender']=='f'
    assert [(m['mission'],m['receipt']) for m in r['missions']]==[(m,1) for m in range(8)]
    h=r['hunts']
    assert h['start']['m']>=8 and h['start']['core'] is None and h['start']['patrol'] is None
    assert h['core1']['patrol'] is None and h['core1']['track']=='core'
    assert h['patrol1']['track']=='stonePatrol'
    one={'st':'active','n':1}
    assert h['core1']['core']==h['patrol1']['core']==h['reload-mid']['core']==one
    assert h['patrol1']['patrol']==h['reload-mid']['patrol']==h['core-paid']['patrol']==one
    assert h['reload-mid']['receipt']==[0,0]
    c,p=h['core-paid'],h['patrol-paid']
    assert c['rw']=='side327-core' and c['native'][0] and c['receipt']==[1,0]
    assert p['rw']=='side327-stonePatrol' and p['native'][1] and p['receipt']==[1,1]
    assert c['core']==p['core']=={'st':'done','n':2} and p['patrol']=={'st':'done','n':4}
    assert c['gold']-h['reload-mid']['gold']>=90 and p['gold']-c['gold']>=140
    assert c['totalXp']-h['reload-mid']['totalXp']>=110 and p['totalXp']-c['totalXp']>=250
    for key in ('reopen-1','reopen-2'):
        assert all(h[key][f]==p[f] for f in ('core','patrol','receipt','gold','totalXp','mat'))
    print(f"{r['width']} px verified: {c['gold']} → {p['gold']}, final XP {p['totalXp']}, 2 independent receipts")
