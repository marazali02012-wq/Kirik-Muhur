"""Actual Chromium save-lock handoff during simultaneous localStorage/IndexedDB write faults."""
import argparse,hashlib,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

SHA='880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
READ="""()=>({owner:kmCanWriteSave(),mode:state.mode,held:kmSaveHandoff,gold:state.coins,
 mission:state.missionIndex,receipt:state.questRewards.filter(x=>x==='mission-4').length,
 notice:$('toast').textContent,paused:state.paused,manual:km3156Manual()})"""
DISK="""async()=>{const brief=s=>({mission:s.missionIndex,gold:s.coins,count:s.questRewards.filter(x=>x==='mission-4').length});const r=await km328ReadIdb();return {local:brief(JSON.parse(localStorage.getItem(SAVE_V32))),idb:r.ok?brief(JSON.parse(r.raw)):null}}"""
FAULT="""(which)=>{const put=IDBObjectStore.prototype.put,set=Storage.prototype.setItem;
 window.__fault={local:0,idb:0,on:true,at:performance.now(),events:[]};
 Storage.prototype.setItem=function(k,...a){if(which==='local'&&window.__fault.on&&this===localStorage&&k==='kirikMuhurQuestFlowV324Test'){window.__fault.local++;window.__fault.events.push(['ls',performance.now()]);throw new DOMException('QA localStorage full','QuotaExceededError');}return set.call(this,k,...a);};
 IDBObjectStore.prototype.put=function(v,k){if(which==='idb'&&window.__fault.on&&this.transaction.db.name==='kirikMuhurKayit'&&k==='kirikMuhurQuestFlowV324Test'){window.__fault.idb++;window.__fault.events.push(['idb',performance.now()]);throw new DOMException('QA database write denied','QuotaExceededError');}return put.call(this,v,k);};
 window.__qaRestore=()=>{window.__fault.on=false;Storage.prototype.setItem=set;IDBObjectStore.prototype.put=put;};
 return localStorage.getItem('kirikMuhurQuestFlowV324Test');
}"""
def run(args):
 assert hashlib.sha256(args.html.read_bytes()).hexdigest()==SHA
 args.out.mkdir(parents=True,exist_ok=True)
 shutil.copytree(args.seed,args.profile)
 ev={'width':args.width,'store':args.store,'errors':[]}
 saved=lambda m,g,n:{k:{'mission':m,'gold':g,'count':n} for k in ('local','idb')}
 with sync_playwright() as pw:
  c=pw.chromium.launch_persistent_context(args.profile.resolve(),executable_path=str(args.chromium),args=['--no-sandbox'],offline=True,
   viewport={'width':args.width,'height':800 if args.width==360 else 852},has_touch=True,is_mobile=True)
  uri=args.html.resolve().as_uri()
  def load(p):
   p.on('pageerror',lambda e:ev['errors'].append(str(e)))
   p.goto(uri,wait_until='domcontentloaded');p.wait_for_function("()=>typeof km328Booted!=='undefined'&&km328Booted",timeout=22000)
  try:
   old=c.pages[0];load(old);old.locator('#km3114Start').tap()
   old.wait_for_function("state.mode==='game'")
   ev['initial']=old.evaluate(READ)
   assert (ev['initial']['mission'],ev['initial']['gold'],ev['initial']['receipt'])==(4,595,0),ev
   if not old.evaluate("state.autoPath || state.autoBattle || state.introRouting"):old.locator('#trackBtn').tap()
   old.wait_for_function("state.questRewards.includes('mission-4') && km325RewardShown.includes('mission-4')",timeout=85000)
   old.wait_for_function("()=>!km328Writing&&!km328Pending",timeout=8000)
   ev['paid']=old.evaluate(READ)
   ev['paidDisk']=old.evaluate(DISK)
   assert ev['paidDisk']==saved(5,691,1),ev
   old.screenshot(path=args.out/'01-reward.jpg',quality=84)
   old.locator('#km325RewardOk').tap()
   old.wait_for_function("()=>$('trackBtn').textContent.includes('DURDUR')&&!km3156Manual()",timeout=9000)
   old.wait_for_function("()=>!km328Writing&&!km328Pending",timeout=8000)
   ev['beforePauseRaw']=old.evaluate(FAULT,args.store)
   assert not json.loads(ev['beforePauseRaw']).get('manual156'),ev['paid']
   old.locator('#trackBtn').tap()
   ev['pausedUnsaved']=old.evaluate(READ)
   assert ev['pausedUnsaved']['manual'],ev['pausedUnsaved']
   ev['oldCopiesBeforeHandoff']=old.evaluate(DISK)
   blocked=c.new_page();blocked.add_init_script('('+FAULT+')('+json.dumps(args.store)+');');load(blocked)
   ev['refused']=blocked.evaluate(READ);ev['retained']=old.evaluate(READ)
   ev['fault']=old.evaluate('window.__fault')
   assert ev['refused']['owner'] and not ev['retained']['owner'],ev
   assert ev['fault'][args.store]>=1 and ev['fault']['idb' if args.store=='local' else 'local']==0,ev
   old.screenshot(path=args.out/'02-blocked.jpg',quality=84)
   old.evaluate('window.__qaRestore()')
   blocked.locator('#km3114Start').tap()
   ev['new']=blocked.evaluate(READ);ev['oldAfter']=old.evaluate(READ)
   assert ev['new']['owner'] and ev['new']['mission']==5 and ev['new']['receipt']==1 and ev['new']['gold']==691 and not ev['oldAfter']['owner'] and ev['new']['manual'],ev
   old.goto('about:blank');old.close()
   ev['newDuringFault']=blocked.evaluate(DISK)
   ev['contenderFault']=blocked.evaluate('window.__fault')
   assert ev['newDuringFault']['local' if args.store=='idb' else 'idb']=={'mission':5,'gold':691,'count':1},ev
   assert ev['contenderFault'][args.store]>=1 and (ev['new']['manual']),ev
   blocked.screenshot(path=args.out/'02b-one-working.jpg',quality=84)
   blocked.evaluate('window.__qaRestore();save()')
   blocked.wait_for_function("async()=>{const r=await km328ReadIdb();const l=JSON.parse(localStorage.getItem(SAVE_V32));return l.manual156===true&&r.ok&&JSON.parse(r.raw).manual156===true}",timeout=12000)
   ev['healedCopies']=blocked.evaluate(DISK)
   assert ev['healedCopies']==saved(5,691,1),ev
   for _ in range(2): assert not blocked.evaluate('deliverMissionAtNPC()')
   blocked.close()
   fresh=c.new_page();load(fresh);fresh.locator('#km3114Start').tap()
   ev['reopen']=fresh.evaluate(READ);ev['finalDisk']=fresh.evaluate(DISK)
   assert ev['finalDisk']==saved(5,691,1) and ev['reopen']['receipt']==1 and ev['reopen']['gold']==691 and ev['reopen']['manual'] and not ev['errors'],ev
   fresh.screenshot(path=args.out/'03-reopened.jpg',quality=84)
   ev.pop('beforePauseRaw',None)
   ev.update(PASS=True,duplicateRejections=2)
  finally:
   ev.pop('beforePauseRaw',None)
   (args.out/'kanit.json').write_text(json.dumps(ev,ensure_ascii=False,indent=2)+'\n')
   c.close()
 print(args.width,ev['fault']['local'],ev['fault']['idb'],ev['refused']['owner'],ev['retained']['owner'],ev['reopen']['gold'])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('html','chromium','seed','profile','out'):p.add_argument(k,type=Path)
 p.add_argument('--width',required=True,type=int);p.add_argument('--store',choices=('local','idb'),required=True)
 run(p.parse_args())
