"""Check published regression evidence from locally run cases."""
import json, pathlib
p=pathlib.Path('.')
results={}
for w in (360,393):
 for group,cases in {'evidence':['success','abort'],'evidence-conflict':[''],'evidence-newhero':[''],
                     'evidence-reg':['success','idb','marker','remove'],'evidence-prior':['dual'],
                     'evidence-handoff':['success','abort']}.items():
  for c in cases:
   f=p/group/(str(w)+('-'+c if c else ''))/'result.json'
   r=json.loads(f.read_text())
   assert r.get('passed',r.get('diagnosticCompleted',False)),f
   assert not r.get('pageErrors',r.get('errors',[])),f
   if group=='evidence' and c=='success':assert r['confirmedResetLost'] is False
   if group in ('evidence','evidence-handoff'):
    assert r['newOwner'] if group=='evidence' else len(r['held'])==2
   if group=='evidence-prior':assert r['recovered_both']
   results[str(f)]=r
assert len(results)==22
print(json.dumps({'passed':len(results),'total':22,'cases':results},ensure_ascii=False,separators=(',',':')))
