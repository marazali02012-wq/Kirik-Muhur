/* Research fixture only; never import in the release HTML. */
const name='km-xparena-journal-fixture-v1',store='rows';
const plain=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const pos=(v,a,b)=>Number.isFinite(v)&&v>=a&&v<=b;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const edges=(w)=>w?.bossLife?.xp_arena;
const fail=s=>{throw Error(s);};
function runOK(s){
 if(!plain(s)||s.kind!=='xparena'||!['active','won','lost','timeout'].includes(s.status)||!pos(s.clock,0,90)||s.wave!==1)return false;
 const p=s.player,e=s.enemy,d=s.world;
 if(![p,e,d].every(plain)||e.id!=='km3132-1-0'||![p.x,p.y,e.x,e.y].every(v=>pos(v,0,4096)))return false;
 if(!pos(p.maxHp,1,1000000)||!pos(p.hp,0,p.maxHp)||!pos(p.maxMp,0,1000000)||!pos(p.mp,0,p.maxMp)||!pos(e.maxHp,1,1000000)||!pos(e.hp,0,e.maxHp))return false;
 if(!['cd','skillCd','skill2Cd','skill3Cd','healCd'].every(k=>pos(p[k],0,120))||!pos(e.cd,0,120))return false;
 if(e.dead!==(e.hp===0))return false;
 if(s.status==='active'&&(e.dead||p.hp<=0||s.clock<=0))return false;
 if(s.status==='won'&&!e.dead)return false;
 if(s.status==='lost'&&p.hp>0)return false;
 if(s.status==='timeout'&&s.clock>0)return false;
 return true;
}
const entryID=x=>x&&Number.isSafeInteger(x.day)&&x.day>=0&&Number.isSafeInteger(x.lastAt)&&x.lastAt>0&&Number.isInteger(x.used)&&x.used>=1&&x.used<=3?['xp_arena',x.day,x.lastAt,x.used].join(':'):null;
const request=r=>new Promise((res,rej)=>{r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)});
const c=()=>new Promise((res,rej)=>{const x=indexedDB.open(name,1);x.onupgradeneeded=()=>x.result.createObjectStore(store);x.onsuccess=()=>res(x.result);x.onerror=()=>rej(x.error);});
async function tx(write,fn){
 const d=await c();let t;
 try{
  t=write?d.transaction(store,'readwrite',{durability:'strict'}):d.transaction(store,'readonly');
  const done=new Promise((res,rej)=>{t.oncomplete=res;t.onabort=()=>rej(t.error||new Error('abort'));t.onerror=()=>rej(t.error||new Error('write'));});
  done.catch(()=>{});
  try{const v=await fn(t.objectStore(store));await done;return v;}
  catch(err){try{t.abort();}catch{} await done.catch(()=>{});throw err;}
 }finally{d.close()}
}
async function read(){
 return tx(false,async o=>{const w=o.get('world'),r=o.get('entry');return {world:(await request(w))??null,entry:(await request(r))??null}});
}
async function seed(world){
 return tx(true,async o=>{const a=await request(o.get('world'));if(a)fail('seed-exists');o.put(world,'world');});
}
async function begin(expected,newWorld,initial){
 return tx(true,async o=>{
  const p=await request(o.get('world')),active=await request(o.get('entry'));
  if(!same(expected,p)||active?.phase==='active')fail('stale-world-or-active');
  const id=entryID(edges(newWorld));
  if(!id||!runOK(initial)||initial.status!=='active'||!same(initial.world.ledger,edges(newWorld)))fail('invalid-admission');
  const a=edges(expected),b=edges(newWorld);
  if((a?.day===b.day?a.used:0)+1!==b.used||b.lastAt<=(a?.lastAt??0)||b.day<(a?.day??0))fail('entry-debit');
  if(expected.coins!==newWorld.coins||expected.xp!==newWorld.xp||expected.missionIndex!==newWorld.missionIndex)fail('world-change');
  const entry={v:1,id,seq:0,phase:'active',snapshot:initial};
  o.put(newWorld,'world');o.put(entry,'entry');return entry;
 });
}
async function advance(id,prevSeq,input,opts={}){
 return tx(true,async o=>{
  const now=await request(o.get('entry')),world=await request(o.get('world'));
  if(!now||now.id!==id||now.seq!==prevSeq||now.phase!=='active'||entryID(edges(world))!==id)fail('stale-entry');
  if(!runOK(input)||!same(input.world.ledger,edges(world))||input.status!=='active')fail('invalid-progress');
  if(input.clock>=now.snapshot.clock||input.enemy.hp>now.snapshot.enemy.hp||input.player.maxHp!==now.snapshot.player.maxHp||input.enemy.maxHp!==now.snapshot.enemy.maxHp)fail('rewind');
  const entry={...now,seq:now.seq+1,snapshot:input};
  o.put(entry,'entry');if(opts.abort) o.transaction.abort();return entry;
 });
}
async function finish(id,prevSeq,terminal,newWorld){
 return tx(true,async o=>{
  const now=await request(o.get('entry')),world=await request(o.get('world'));
  if(!now||now.id!==id)fail('stale-entry');
  if(now.phase==='finished'){
   if(now.seq===prevSeq+1&&same(now.snapshot,terminal)&&same(world,newWorld))return {duplicate:true,entry:now};
   fail('terminal-conflict');
  }
  if(entryID(edges(world))!==id||now.seq!==prevSeq||!runOK(terminal)||terminal.status==='active'||terminal.clock>now.snapshot.clock)fail('invalid-terminal');
  const w0=edges(world),w1=edges(newWorld);
  if(!entryID(w1)||w1.day!==w0.day||w1.used!==w0.used||w1.lastAt<w0.lastAt||newWorld.missionIndex!==world.missionIndex||newWorld.coins!==world.coins)fail('world-change');
  const xp=newWorld.xp-world.xp;
  if(terminal.status==='won'){if(!pos(xp,0,250000)||xp!==terminal.reward?.xp||(edges(newWorld)?.wins??0)!==(edges(world)?.wins??0)+1)fail('reward');}
  else if(xp!==0||!same(edges(newWorld),edges(world)))fail('loss-reward');
  const receipt={...now,phase:'finished',seq:prevSeq+1,snapshot:terminal,xp};
  o.put(newWorld,'world');o.put(receipt,'entry');return {duplicate:false,entry:receipt};
 });
}
window.qaJournal={read,seed,begin,advance,finish,name,store};
