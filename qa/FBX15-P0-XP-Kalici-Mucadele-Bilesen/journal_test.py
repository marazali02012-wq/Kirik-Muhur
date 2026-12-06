from pathlib import Path
from playwright.sync_api import sync_playwright
import copy,json,math,os,sys
root=Path('.').resolve();w=int(sys.argv[1]);d=root/f'evidence-{w}'
a=json.loads((d/'actual.json').read_text())
before=a['before']; first=a['initial']; p1=a['progress1'];p2=a['progress2'];end=a['terminal'];after=a['after'];admission={**before,'bossLife':{**before['bossLife'],'xp_arena':first['world']['ledger']}}
with sync_playwright() as v:
 browser=v.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cx=browser.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 def page():
  p=cx.new_page();p.goto((root/'journal.html').as_uri());p.wait_for_function("!!window.qaJournal");return p
 def do(p,f,*args):return p.evaluate(f"args=>qaJournal.{f}(...args)",list(args))
 def refused(p,f,*args):
  try:do(p,f,*args)
  except Exception as e:return str(e).splitlines()[0]
  raise AssertionError(f'Unexpected acceptance: {f}')
 def hold(p):
  p.evaluate("""()=>new Promise((yes,no)=>{
   const g=indexedDB.open(qaJournal.name,1);
   g.onerror=()=>no(g.error);
   g.onsuccess=()=>{const t=g.result.transaction(qaJournal.store,'readwrite');
     const o=t.objectStore(qaJournal.store);let first=true;
     const pump=()=>{o.get('irrelevant').onsuccess=()=>{if(first){first=false;yes(true)}pump()}};pump();
   };
  })""")
 # Actual native transactions; no mocked outcomes.
 p=page();do(p,'seed',before)
 hold(p)
 p.evaluate("args=>{window.candidate=qaJournal.begin(...args).catch(()=>{});return null;}",[before,admission,first])
 p.close();p=page()
 assert do(p,'read')=={'world':before,'entry':None}
 e=do(p,'begin',before,admission,first);key=e['id'];assert do(p,'read')['entry']==e
 # The completion continuation is blocked after native oncomplete, before any UI result.
 p.evaluate("""args=>{window.delivered=false;window.transitionDurable=false;
  void (async()=>{await qaJournal.advance(...args);window.transitionDurable=true;await new Promise(()=>{});window.delivered=true;})();
 }""",[key,0,p1])
 p.wait_for_function("transitionDurable===true&&delivered===false")
 p.close();p=page()
 r=do(p,'read');assert r['entry']['seq']==1 and r['entry']['snapshot']==p1 and r['world']==admission
 assert do(p,'read')['world']['bossLife']['xp_arena']['used']==1
 j=refused(p,'advance',key,0,p2);assert 'stale-entry' in j
 j=refused(p,'advance',key,1,p2,{'abort':True});assert do(p,'read')==r
 x=copy.deepcopy(p2);x['enemy']['hp']=x['enemy']['maxHp']+1
 assert 'invalid-progress' in refused(p,'advance',key,1,x)
 x=copy.deepcopy(p2);x['clock']=(p1['clock']+90)/2
 assert 'rewind' in refused(p,'advance',key,1,x)
 assert 'stale-entry' in refused(p,'advance','other',1,p2)
 assert 'stale-world-or-active' in refused(p,'begin',admission,admission,first)
 # Last right and two pages: only one prior revision can advance.
 q=page()
 for t in (p,q):
  t.evaluate("""args=>{window.race=null;setTimeout(()=>qaJournal.advance(...args).then(()=>window.race='fulfilled',()=>window.race='rejected'),120);return true;}""",[key,1,p2])
 for t in (p,q):t.wait_for_function("typeof race==='string'")
 res=sorted(t.evaluate('race') for t in (p,q))
 assert res==['fulfilled','rejected'] and do(q,'read')['entry']['snapshot']==p2
 assert 'stale-entry' in refused(q,'advance',key,1,p2)
 # Native close while terminal transaction is queued must preserve earlier committed progress.
 hold(p)
 p.evaluate("args=>{window.pending=qaJournal.finish(...args).catch(()=>{});return null;}",[key,2,end,after])
 p.close();p=page()
 assert do(p,'read')['entry']['seq']==2 and do(p,'read')['world']==admission
 # Strict transaction settles result and award together.
 good=do(p,'finish',key,2,end,after); assert not good['duplicate']
 p.close();p=page()
 assert do(p,'read')=={'world':after,'entry':good['entry']}
 assert do(q,'finish',key,2,end,after)['duplicate']
 tamper=copy.deepcopy(after);tamper['xp']+=1
 assert 'terminal-conflict' in refused(q,'finish',key,2,end,tamper)
 assert do(p,'read')['world']==after
 # Local, synthetic payload benchmark; raw timings, no Android or full engine claim.
 q.close();p.close();perf=browser.new_context(offline=True);p=perf.new_page();p.goto((root/'journal.html').as_uri())
 seed=copy.deepcopy(before);ad=copy.deepcopy(admission);edge=ad['bossLife']['xp_arena'];edge['used']=3
 seed['bossLife']['xp_arena']={**edge,'used':2,'lastAt':edge['lastAt']-1}
 perf_first=copy.deepcopy(first);perf_first['world']['ledger']=edge
 do(p,'seed',seed);e=do(p,'begin',seed,ad,perf_first)
 assert e['snapshot']['world']['ledger']['used']==3
 assert 'stale-world-or-active' in refused(p,'begin',ad,ad,perf_first)
 timings=p.evaluate("""([id,first])=> (async()=>{
  const out=[];for(let i=0;i<100;i++){const s=structuredClone(first);s.clock-=.04*(i+1);
   const t=performance.now();await qaJournal.advance(id,i,s);out.push(performance.now()-t);
  }return out;})()""",[e['id'],e['snapshot']])
 assert len(timings)==100 and all(math.isfinite(x) for x in timings)
 # Deliberately synthetic loss control (unlike the recorded winning encounter).
 lost=copy.deepcopy(first);lost.update(status='lost',clock=first['clock']-5,reward=None)
 lost['player']['hp']=0;lost['world']['ledger']=edge
 bad=copy.deepcopy(ad);bad['xp']+=171
 assert 'loss-reward' in refused(p,'finish',e['id'],100,lost,bad)
 loss=do(p,'finish',e['id'],100,lost,ad);assert loss['entry']['xp']==0
 fourth=copy.deepcopy(ad);fourth['bossLife']['xp_arena'].update(used=4,lastAt=edge['lastAt']+1)
 assert 'invalid-admission' in refused(p,'begin',ad,fourth,perf_first)
 t=sorted(timings)
 r=dict(width=w,admission_close_before=True,progress_close_after=True,abort_keeps_last=True,malformed_invalid=True,
        rewind_rejected=True,competing_writers_committed=1,terminal_before_and_after_checked=True,
        duplicate_award=False,synthetic_loss_no_award=True,fourth_right_rejected=True,terminal=end['status'],reward=after['xp']-admission['xp'],last_right=True,
        performance_component={'n':100,'p50_ms':round(t[49],3),'p95_ms':round(t[94],3),'max_ms':round(t[-1],3),'payload_bytes':len(json.dumps(e['snapshot']).encode())})
 (d/'journal-results.json').write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps(r));browser.close()
