import hashlib,json,pathlib,sys
from playwright.sync_api import sync_playwright
HASH='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
root=pathlib.Path('.').resolve()
html=root/'index.html'
uri=html.as_uri()
assert hashlib.sha256(html.read_bytes()).hexdigest()==HASH
fixture=json.loads((root/'seed.json').read_text())
good=fixture['save']
if isinstance(good,str): good=json.loads(good)
assert (good['missionIndex'],good['coins'],good['questRewards'].count('mission-4'))==(16,4509,1)
bad=dict(good,questRewards=[r for r in good['questRewards'] if r!='mission-4'],savedAt=good['savedAt']+10)
j=lambda o:json.dumps(o,separators=(',',':'),ensure_ascii=False)
script="""(a)=>new Promise((resolve,reject)=>{
const k='kirikMuhurQuestFlowV324Test',q=indexedDB.open('kirikMuhurKayit',1);
q.onupgradeneeded=()=>q.result.createObjectStore('kayit');
q.onerror=()=>reject(String(q.error));q.onsuccess=()=>{
const db=q.result,t=db.transaction('kayit',a?'readwrite':'readonly'),s=t.objectStore('kayit');
let g;if(a){localStorage.setItem(k,a[0]);s.put(a[1],k)}else g=s.get(k);
t.onabort=()=>reject(String(t.error));t.oncomplete=()=>{db.close();resolve({local:localStorage.getItem(k),idb:g?.result,localBackup:localStorage.getItem(k+'_bozukYedek'),idbBackup:localStorage.getItem(k+'_idbBozukYedek')})};
};})"""
state="""()=>({blocked:km3177BootUnsafe&&km325SaveBlocked,disabled:$('km3114Start').disabled,newUi:!!$('km3115New')||!!$('km3178Recover'),msg:$('km3114StartInfo').textContent,gold:state.coins,mission:state.missionIndex,receipt:state.questRewards.filter(x=>x==='mission-4').length,screen:$('app').dataset.kmScreen})"""
def summary(o):
 return {k: {'bytes':len(v.encode()),'sha256':hashlib.sha256(v.encode()).hexdigest()} if isinstance(v,str) else v for k,v in o.items()}
def run(w,mode):
 files={'dual-json':['{"local_truncated":','{"idb_truncated":'],
        'dual-receipt':[j(bad),j(dict(bad,savedAt=bad['savedAt']+1))],
        'local-gap':[j(bad),j(good)],
        'idb-gap':[j(good),j(bad)]}
 pair=files[mode]; dual=mode.startswith('dual'); errs=[]
 case=root/'evidence'/f'{w}-{mode}';case.mkdir(parents=True,exist_ok=True)
 ev={'width':w,'case':mode,'errors':errs}
 with sync_playwright() as p:
  c=p.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox'])
  b=c.new_context(viewport={'width':w,'height':852 if w==393 else 800},has_touch=True,is_mobile=True,offline=True)
  b.add_init_script("""(()=>{
   const k='kirikMuhurQuestFlowV324Test', isWatch=x=>x===k;
   window.primaryWrites=0;const S=Storage.prototype, I=IDBObjectStore.prototype;
   for(const f of ['setItem','removeItem']){const n=S[f];S[f]=function(x,...a){if(isWatch(x))window.primaryWrites++;return n.call(this,x,...a)}}
   for(const f of ['put','delete']){const n=I[f];I[f]=function(...a){if(isWatch(a[f==='put'?1:0]))window.primaryWrites++;return n.apply(this,a)}}
  })();""")
  t=b.new_page();t.on('pageerror',lambda e:errs.append(str(e)))
  boot=lambda:t.wait_for_function("()=>typeof km328Booted!=='undefined'&&km328Booted",timeout=16000)
  read=lambda:t.evaluate(script,None)
  try:
   t.goto(uri+'#onizleme');boot();t.evaluate(script,pair); start=read()
   assert [start['local'],start['idb']]==pair
   ev['before']=summary(start)
   t.goto('about:blank');t.goto(uri);boot()
   ev['boot']=t.evaluate(state);ev['bootWrites']=t.evaluate('primaryWrites')
   if dual:
    def blocked():
     s=t.evaluate(state); assert s['blocked'] and s['disabled'] and not s['newUi'],s
     d=read();assert [d['local'],d['idb']]==pair and d['idbBackup']==pair[1] and t.evaluate('primaryWrites')==0
     return d
    ev['afterBoot']=summary(blocked())
    t.screenshot(path=case/'blocked.jpg',quality=78)
    t.get_by_text('KAYDI TEKRAR KONTROL ET',exact=True).tap();boot()
    ev['afterRetry']=summary(blocked())
    assert ev['afterRetry']==ev['afterBoot']
    # QA-only manual reinsertion of previously verified original backup, not an in-game recovery claim.
    t.evaluate(script,[pair[0],j(good)]);t.get_by_text('KAYDI TEKRAR KONTROL ET',exact=True).tap();boot()
   assert not t.evaluate('km3177BootUnsafe'),t.evaluate(state)
   t.locator('#km3114Start').tap();t.wait_for_function("document.querySelector('#app').dataset.kmScreen==='world'")
   ev['game']=t.evaluate(state)
   assert (ev['game']['mission'],ev['game']['gold'],ev['game']['receipt'])==(16,4509,1)
   for _ in range(2):assert not t.evaluate('deliverMissionAtNPC()')
   t.wait_for_function("""()=>{let a=JSON.parse(localStorage.getItem('kirikMuhurQuestFlowV324Test'));return a.missionIndex===16&&a.questRewards.includes('mission-4')}""")
   t.reload();boot()
   t.locator('#km3114Start').tap()
   fin=read();ev['final']=summary(fin)
   for k in ('local','idb'):
    d=json.loads(fin[k]);assert (d['missionIndex'],d['coins'],d['questRewards'].count('mission-4'))==(16,4509,1)
   if mode=='idb-gap':assert fin['idbBackup']==pair[1]
   else:assert fin['localBackup']==pair[0]
   assert not errs,errs
   t.screenshot(path=case/'restored.jpg',quality=78)
   ev['pass']=True
  finally:
   (case/'result.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n');c.close()
if __name__=='__main__':run(int(sys.argv[1]),sys.argv[2])
