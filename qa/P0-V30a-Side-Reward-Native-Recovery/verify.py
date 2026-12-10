"""Exact V30a natural side quest; abort the native reward transaction, reopen, and retry once."""
import hashlib,sys,time,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
w=int(sys.argv[1]);src=Path.cwd()/'index.html';out=Path.cwd()/str(w);out.mkdir(parents=True,exist_ok=True)
R={'source':hashlib.sha256(src.read_bytes()).hexdigest(),'width':w,'trace':[],'errors':[]}
assert R['source']=='a0e23986ffbbaef865fb95532195668046a86688256bd9509dd62578d91b3350'
READ="""()=>({m:state.missionIndex,p:state.questPhase,zone:state.zone,mode:state.mode,x:Math.round(state.player.x),y:Math.round(state.player.y),lv:state.level,totalXp:KM29_CUM[state.level]+state.xp,gold:state.coins,xp:state.xp,mat:state.materials,sq:state.sq?.moss||null,side:state.km3125Side,route:state.mapRoute?.id||null,lampSq:state.sq?.forestHerbs||null,lampStatus:km327Status(KM327_SIDE.find(q=>q.id==='forestHerbs')),lampReceipt:state.questRewards.filter(x=>x==='side327-forestHerbs').length,receipt:state.questRewards.filter(x=>x==='side327-moss').length,reward:km325RewardOpen ? window.__km325LastReward?.id : null,track:($('trackBtn')?.textContent||'').trim(),training:!!state.km3130Train,trainButton:($('km3139Train')?.textContent||'').trim(),modalTitle:($('modalBody')?.querySelector('h1,h2')?.textContent||'').trim(),modal:!$('modal').classList.contains('hidden')})"""
with sync_playwright() as play:
 def open_chromium():
  c=play.chromium.launch_persistent_context(out/'chromium-profile',executable_path=os.environ.get('CHROME'),args=['--no-sandbox'],viewport={'width':w,'height':568 if w==320 else 915},has_touch=True,is_mobile=True,offline=True)
  p=c.pages[0];p.on('pageerror',lambda err:R['errors'].append(str(err)))
  return c,p
 c,p=open_chromium()
 def boot(fresh):
  p.goto(src.as_uri(),wait_until='load',timeout=160000)
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  p.locator('#km3114Start').tap()
  if fresh:
   for _ in range(3):
    if p.locator('#km329Next').is_visible():p.locator('#km329Next').tap();p.wait_for_timeout(260)
  p.wait_for_function("state.mode==='game'",timeout=30000)
 def read():return p.evaluate(READ)
 def dump(): (out/'result.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
 try:
  boot(True)
  # Progress only via the same controls a player can use.
  R['before_unlock_panels']=[]
  opening=time.monotonic()
  last=None; last_action=0; changed=0
  while time.monotonic()-opening<560:
   d=read(); now=time.monotonic(); sig=(d['m'],d['p'],d['zone'],d['x']//30,d['y']//30,d['track'],d['training'],d['trainButton'],d['modal'],d['reward'])
   if sig!=last:
    if last is None or sig[:3]!=last[:3] or sig[-5:]!=last[-5:]:
     R.setdefault('unlock_trace',[]).append(d);dump();print('UNLOCK',d,flush=True)
    changed=now;last=sig
   if d['mode']=='dead' and p.locator('#respawn').is_visible():
    p.locator('#respawn').tap();last_action=now
   elif p.locator('#km325RewardOk').is_visible():
    R['before_unlock_panels'].append(d['reward']);p.locator('#km325RewardOk').tap()
   elif d['m']>=5 and not d['modal']:break
   elif d['modal'] and d['trainButton']=='GELİŞİM AVI BAŞLAT' and now-last_action>2:
    R.setdefault('gate_actions',[]).append({'m':d['m'],'lv':d['lv'],'action':d['trainButton']});dump()
    p.locator('#km3139Train').tap();last_action=now
   elif not d['modal'] and now-changed>3 and now-last_action>3 and not d['training'] and not p.evaluate('kmP0QuestRunning()') and p.locator('#trackBtn').is_visible() and any(t in d['track'] for t in ('BAŞLA','DEVAM','GELİŞİM')):
    R.setdefault('gate_actions',[]).append({'m':d['m'],'lv':d['lv'],'action':d['track']});dump()
    p.locator('#trackBtn').tap();last_action=now
   p.wait_for_timeout(220)
  else:
   p.screenshot(path=str(out/'unlock-stuck.jpg'),quality=85)
   raise RuntimeError(('Fifth main quest did not complete',read()))
  assert p.evaluate("['mission-0','mission-1','mission-2','mission-3','mission-4'].every(id=>state.questRewards.filter(x=>x===id).length===1)")
  p.wait_for_function("!km325RewardOpen && state.missionIndex===5",timeout=10000)
  # A level-up receipt may already be queued after the second quest.
  R['settled_reward_panels']=[]
  for _ in range(16):
   if p.locator('#km325RewardOk').is_visible():
    R['settled_reward_panels'].append(read()['reward']);p.locator('#km325RewardOk').tap()
   p.wait_for_timeout(160)
  if p.locator('#trackBtn').is_visible() and p.evaluate('kmP0QuestRunning()'):p.locator('#trackBtn').tap(timeout=8000)
  R['start']=read(); assert not R['start']['sq'] and not R['start']['receipt']
  if p.locator('#km188More').is_visible():p.locator('#km188More').tap()
  p.locator('#km329Side').tap(timeout=8000)
  p.locator('[data-sq-route="moss"]').wait_for(state='visible')
  assert p.locator('[data-sq-route="forestHerbs"]').count()==1 and read()['lampStatus']=='available'
  p.screenshot(path=str(out/'accept.jpg'),quality=89)


  # In a disposable browser profile only, fail native writes containing this
  # reward receipt. All unrelated saves, including the three collected moss,
  # still use the browser's real native completion path.
  p.evaluate("""()=>{const db=km328Db, original=db.transaction;
    window.qaMossNative={attempts:0,aborts:0,commits:0};
    const has=(v)=>{try{const d=typeof v==='string'?JSON.parse(v):v;
      return !!d&&(d.questRewards?.includes('side327-moss')||
        Object.values(d).some(x=>typeof x==='string'&&x.includes('side327-moss')&&x.includes('questRewards')));
      }catch(_){return false;}};
    db.transaction=function(...args){
      const tx=original.apply(this,args);
      if(args[1]!=='readwrite')return tx;
      let tagged=false;
      const get=tx.objectStore.bind(tx);
      Object.defineProperty(tx,'objectStore',{configurable:true,value:(...a)=>{
        const os=get(...a),put=os.put.bind(os);
        Object.defineProperty(os,'put',{configurable:true,value:(...b)=>{
          const req=put(...b);
          if(has(b[0]))tagged=true;
          return req;
        }});
        return os;
      }});
      const commit=tx.commit.bind(tx);
      tx.addEventListener('abort',()=>{if(tagged)qaMossNative.aborts++;});
      tx.addEventListener('complete',()=>{if(tagged)qaMossNative.commits++;});
      Object.defineProperty(tx,'commit',{configurable:true,value:()=>{
        if(!tagged)return commit();
        qaMossNative.attempts++;tx.abort();
      }});
      return tx;
    };
  }""")
  p.locator('[data-sq-route="moss"]').tap()
  p.wait_for_function("window.qaMossNative.aborts>=1",timeout=230000)
  R['fault']=p.evaluate('qaMossNative')
  R['pre_close']=read()
  disk="""async()=>{const {ok,raw}=await km328ReadIdb();if(!ok||!raw)throw Error('no IDB save');let d=JSON.parse(raw);
    return {gold:d.coins,lv:d.level,xp:d.xp,material:d.materials,receipts:d.questRewards,side:d.sq?.moss,route:d.mapRoute?.id||null}}"""
  R['disk_before']=p.evaluate(disk)
  dump()
  assert R['fault']['attempts']>=1 and R['fault']['commits']==0,R['fault']
  assert p.evaluate("!kmP0RewardConfirmed.has('side327-moss')"),R
  assert R['pre_close']['reward']!='side327-moss',R['pre_close']
  assert 'side327-moss' not in R['disk_before']['receipts'],R['disk_before']
  p.screenshot(path=out/'interrupted.jpg',quality=88,timeout=9000)
  c.close();c=None

  c,p=open_chromium()
  # Observe, without changing reads/writes, the first native saved profile before game boot can reconcile.
  p.add_init_script("""(()=>{
    const events=[];window.qaMossBoot=events;
    function save(v,depth=0){
      if(depth>3||!v)return null;
      if(typeof v==='string'){try{return save(JSON.parse(v),depth+1)}catch(_){return null}}
      if(typeof v!=='object')return null;
      if(Array.isArray(v.questRewards)&&typeof v.coins==='number'&&typeof v.xp==='number'){
        return {receipt:v.questRewards.filter(x=>x==='side327-moss').length,gold:v.coins,xp:v.xp,moss:v.sq?.moss||null};
      }
      for(const x of Object.values(v)){if(typeof x==='object'||typeof x==='string'&&x.startsWith('{')){const r=save(x,depth+1);if(r)return r}}
      return null;
    }
    const get=IDBObjectStore.prototype.get,put=IDBObjectStore.prototype.put;
    IDBObjectStore.prototype.get=function(...args){
      const req=get.apply(this,args);
      req.addEventListener('success',()=>{const v=save(req.result);if(v&&events.length<100)events.push({kind:'read',...v});},{once:true});
      return req;
    };
    IDBObjectStore.prototype.put=function(...args){
      const req=put.apply(this,args),v=save(args[0]);
      if(v)this.transaction.addEventListener('complete',()=>{if(events.length<100)events.push({kind:'commit',...v})},{once:true});
      return req;
    };
  })()""")
  p.goto(src.as_uri(),wait_until='load',timeout=160000)
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  R['boot_trace']=p.evaluate("() => Array.isArray(window.qaMossBoot) ? window.qaMossBoot.slice() : null")
  assert R['boot_trace'] is not None, "init observer did not run on new page"
  R['disk_reopened']=p.evaluate(disk);dump()
  b=R['disk_before'];q=R['disk_reopened']
  recovered=q['receipts'].count('side327-moss')==1
  if recovered:
   assert (q['gold']-b['gold'],q['xp']-b['xp'])==(70,90) and q['material']-b['material']==2,R
   assert q['side']=={'st':'done','n':3},q
   first=next((x for x in R['boot_trace'] if x['kind']=='read'),None)
   if first is None or R['boot_trace'][0]['kind']!='read':R['recovery_path']='unresolved_initial_native_snapshot'
   elif first['receipt']==1:R['recovery_path']='present_at_first_native_read'
   else:R['recovery_path']='missing_at_first_native_read_recovered_by_boot'
  else:
   assert q['receipts'].count('side327-moss')==0 and (q['gold'],q['xp'],q['side'])==(b['gold'],b['xp'],b['side']),R
   R['recovery_path']='not_yet_recovered'
  p.locator('#km3114Start').tap();p.wait_for_function("state.mode==='game'",timeout=30000)
  d=read();R['reopened']=d;dump()
  if recovered:
   assert d['receipt']==1 and d['sq']=={'st':'done','n':3} and d['lampStatus']=='available',d
   if p.locator('#km325RewardOk').is_visible():p.locator('#km325RewardOk').tap()
   p.screenshot(path=out/'recovered.jpg',quality=88)
   for i in range(2):
    c.close();c=None
    c,p=open_chromium()
    boot(False)
    z=read();s0=p.evaluate(disk)
    R.setdefault('post_recovery',[]).append({'ui':z,'disk':s0});dump()
    assert z['receipt']==1 and z['sq']=={'st':'done','n':3} and z['lampStatus']=='available',z
    assert s0['receipts'].count('side327-moss')==1 and (s0['gold'],s0['xp'],s0['material'])==(q['gold'],q['xp'],q['material']),s0
   assert not R['errors'],R['errors']
   R['pass']=True
   sys.exit(0)
  assert d['receipt']==0 and d['reward']!='side327-moss' and d['lampStatus']=='available' and (d['sq'] or {}).get('st')!='done',d
  p.screenshot(path=out/'retry-start.jpg',quality=88)
  if d['side']!='moss' or not p.evaluate('kmP0QuestRunning()'):
   if p.locator('#km188More').is_visible():p.locator('#km188More').tap()
   p.locator('#km329Side').tap(timeout=8000)
   p.locator('[data-sq-route="moss"]').tap(timeout=8000)
  start=time.monotonic();last=None
  while time.monotonic()-start<230:
   d=read();sig=[d['zone'],d['side'],d['sq'],d['receipt'],d['reward']]
   if sig!=last:
    R['trace'].append(d);dump();last=sig;print('RETRY',d,flush=True)
   if d['mode']=='dead' and p.locator('#respawn').is_visible():p.locator('#respawn').tap()
   elif d['reward']=='side327-moss':
    R['paid']=d;R['text']=p.locator('#km325RewardGrid').inner_text()
    R['confirmed']=p.evaluate("kmP0RewardConfirmed.has('side327-moss')")
    break
   elif p.locator('#km325RewardOk').is_visible():p.locator('#km325RewardOk').tap()
   p.wait_for_timeout(130)
  assert R.get('paid') and R['paid']['receipt']==1 and R['paid']['sq']=={'st':'done','n':3},R['trace'][-5:]
  assert R['confirmed'] and all(x in R['text'] for x in ('+70','+90','+2')),R
  R['disk_after']=p.evaluate(disk);dump()
  assert R['disk_after']['receipts'].count('side327-moss')==1
  p.screenshot(path=out/'retry-paid.jpg',quality=88)
  c.close();c=None
  c,p=open_chromium()
  p.goto(src.as_uri(),wait_until='load',timeout=160000)
  p.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  R['final_disk']=p.evaluate(disk)
  assert R['final_disk']==R['disk_after']
  assert not R['errors'],R['errors']
  R['pass']=True
 finally:
  dump()
  if c is not None:c.close()
