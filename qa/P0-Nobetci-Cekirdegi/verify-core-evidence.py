"""Check raw browser evidence against the exact candidate's XP curve."""
import hashlib,json,re,sys
from pathlib import Path
src=Path(sys.argv[1]); trace=Path(sys.argv[2])
sha=hashlib.sha256(src.read_bytes()).hexdigest()
r=json.loads(trace.read_text())
assert sha==r['source']=='ed7c93505ee5e4d79262cb1ceafc99262084c24c2c5838731ef2abf03502a16f'
need=list(map(int,re.search(r'const KM29=.*?need:Object.freeze\(\[([\d, ]+)\]',src.read_text()).group(1).split(',')))
total=lambda s:sum(need[1:s['lv']])+s['xp']
want={'st':'active','n':2}
p=r['paid']; assert p['sq']=={'st':'done','n':2} and p['m']==3 and p['zone']=='village' and p['receipt']==1 and p['reward']=='side327-core' and r['native_confirmed'] is True
assert {t['sq']['n'] for t in r['trace'] if t['sq'] and t['sq']['st']=='active'}=={0,1,2}
first=[t for t in r['trace'] if t['zone']=='arena' and t['sq'] and t['sq']['n']==1]
both=[t for t in r['trace'] if t['zone']=='arena' and t['sq']==want]
deliver=[t for t in r['trace'] if t['zone']=='village' and t['sq']==want]
assert first and both and deliver and r['trace'].index(first[0]) < r['trace'].index(both[0]) < r['trace'].index(deliver[-1])
before=deliver[-1]
assert (p['gold']-before['gold'],total(p)-total(before),p['mat']-before['mat'])==(90,110,3)
assert len(r['reopen'])==2 and not r['errors']
for o in r['reopen']:
 assert all(o[k]==p[k] for k in ('m','gold','mat','sq','receipt','lv'))
 assert total(o)==total(p) and o['reward'] is None
print(json.dumps({'w':r['width'],'reward':[90,110,3],'count':2,'gold':p['gold'],'xpCurve':{'before':{'local':before['xp'],'total':total(before),'level':before['lv']},'after':{'local':p['xp'],'total':total(p),'level':p['lv']}},'reopen':2,'pass':True},indent=2))
