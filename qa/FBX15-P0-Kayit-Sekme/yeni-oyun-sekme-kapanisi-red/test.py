"""Offline diagnostic: close real old tab before native reset completion handler."""
import json,os,sys
from playwright.sync_api import sync_playwright
from prior import root,uri,record,init,compact,verify

gate="""caseName=>{
 const start=km328Db.transaction.bind(km328Db);
 window.resetGate={held:false,released:false,event:''};
 km328Db.transaction=(name,mode,...rest)=>{
  const tx=start(name,mode,...rest);
  if(mode==='readwrite' && km3178Resetting&&!resetGate.tx){
   resetGate.tx=tx;
   for(const kind of ['complete','abort']){
    Object.defineProperty(tx,'on'+kind,{configurable:true,set:fn=>tx.addEventListener(kind,evt=>{
      resetGate.held=true;resetGate.event=kind;
      window.resumeReset=()=>{resetGate.released=true;fn.call(tx,evt)};
    },{once:true})});
   }
   if(caseName==='abort'){
    const obj=tx.objectStore.bind(tx);
    tx.objectStore=(...args)=>{
     const store=obj(...args), del=store.delete.bind(store);
     store.delete=(...keys)=>{const req=del(...keys);tx.abort();return req;};
     return store;
    }
   }
  }
  return tx;
 };
}"""
boot_condition="typeof km328Booted!=='undefined'&&km328Booted"
snapshot="()=>({owner:kmCanWriteSave(),reset:km3178Resetting,disabled:$('km3114Start')?.disabled??null,game:$('app').dataset.kmScreen,gold:state.coins})"
def run(width,case):
 out=root/'evidence'/f'{width}-{case}';out.mkdir(parents=True,exist_ok=True)
 r={'width':width,'case':case,'pageErrors':[]}
 with sync_playwright() as p:
  br=p.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
  ctx=br.new_context(viewport={'width':width,'height':852 if width==393 else 800},has_touch=True,is_mobile=True,offline=True)
  ctx.add_init_script(init+';'+"""(()=>{const open=IDBFactory.prototype.open;window.lockOpens=0;IDBFactory.prototype.open=function(name,...args){if(name.endsWith('.session'))lockOpens++;return open.call(this,name,...args)}})()""")
  def page():
   t=ctx.new_page();t.on('pageerror',lambda e:r['pageErrors'].append(str(e)));return t
  def boot(t):t.wait_for_function(boot_condition,timeout=22000)
  def rec(t):return compact(t.evaluate('records()'))
  def clean(x):return (x['local'],x['idb'],x['marker'])==(None,None,'1')
  a=page()
  try:
   a.goto(uri+'#onizleme');boot(a);a.evaluate('data=>records(data)',record);a.goto('about:blank')
   a.goto(uri);boot(a);a.locator('#km3114Start').tap()
   a.wait_for_function('async()=>{const r=await records();return r.local&&r.local===r.idb}')
   r['initial']=rec(a);verify(r['initial'])
   a.locator('.playerPortrait').tap();a.locator('#restartBtn').wait_for()
   a.evaluate(gate,case)
   a.once('dialog',lambda d:d.accept());a.locator('#restartBtn').tap()
   a.wait_for_function('window.resetGate.held')
   r['nativeEvent']=a.evaluate('window.resetGate.event');assert r['nativeEvent']==('abort' if case=='abort' else 'complete')
   b=page();b.goto(uri,wait_until='domcontentloaded')
   a.wait_for_function('window.resetGate.held&&!window.resetGate.released')
   b.wait_for_function("typeof kmCanWriteSave==='function'&&lockOpens>0&&!kmCanWriteSave()")
   r['held']=[a.evaluate(snapshot),b.evaluate(snapshot)]
   assert r['held'][0]['owner'] and r['held'][0]['reset'] and not r['held'][1]['owner']
   a.screenshot(path=out/'pending.jpg',quality=62)
   r['pendingDisk']=rec(b)
   a.close();assert a.is_closed()
   boot(b)
   r['firstAfterClose']=rec(b)
   r['screenAfterClose']=b.evaluate(snapshot)
   r['recoveryText']=b.locator('button:visible').all_text_contents()[:14]
   r['resumeNeverCalled']=True # old tab closed before its delayed JS callback was delivered
   r['newOwner']=b.evaluate(snapshot)['owner']
   assert r['newOwner'],r
   if case=='success':
    assert r['pendingDisk']['idb'] is None and r['pendingDisk']['local'] and not r['pendingDisk']['marker'],r
    r['confirmedResetLost']=not clean(r['firstAfterClose'])
    if r['confirmedResetLost']:verify(r['firstAfterClose'])
   else:
    if r['firstAfterClose']['idb']:
     assert (r['firstAfterClose']['idb']['mission'],r['firstAfterClose']['idb']['gold'],r['firstAfterClose']['idb']['receipt'])==(16,4509,1)
    assert r['firstAfterClose']['idb'] or r['firstAfterClose']['local'],r
   b.screenshot(path=out/'result.jpg',quality=65)
   c=page();c.goto(uri,wait_until='domcontentloaded')
   boot(c);r['stableWriters']=[b.evaluate(snapshot)['owner'],c.evaluate(snapshot)['owner']]
   assert sum(r['stableWriters'])==1,r
   b.close();c.close()
   f=page();f.goto(uri);boot(f);r['reopen']=rec(f);r['reopenScreen']=f.evaluate(snapshot)
   if case=='success':
    if r['confirmedResetLost']:
     verify(r['reopen']);assert not r['reopen']['marker']
     f.locator('#km3114Start').tap()
     assert not f.evaluate('deliverMissionAtNPC()') and not f.evaluate('deliverMissionAtNPC()')
    else: assert clean(r['reopen']),r
   else:
    assert r['reopen']['idb'] or r['reopen']['local'],r
    for k in ('idb','local'):
     if r['reopen'][k]:assert (r['reopen'][k]['mission'],r['reopen'][k]['gold'],r['reopen'][k]['receipt'])==(16,4509,1)
   if case=='abort':
    verify(r['reopen']);assert not r['reopen']['marker']
    f.locator('#km3114Start').tap()
    assert not f.evaluate('deliverMissionAtNPC()') and not f.evaluate('deliverMissionAtNPC()')
   f.screenshot(path=out/'reopen.jpg',quality=62)
   assert not r['pageErrors'],r
   r['diagnosticCompleted']=True
  finally:
   (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
   br.close()
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2])
