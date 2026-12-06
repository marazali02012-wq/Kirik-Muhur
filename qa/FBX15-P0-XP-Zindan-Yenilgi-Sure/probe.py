"""Real native tab closure after strict commit, before the lab displays the first arena scene."""
from pathlib import Path
import json,os,sys
from playwright.sync_api import sync_playwright
import sys
sys.path.insert(0,str(Path(os.environ['KM_SEED_DIR'])))
from seed_init import init
root=Path('.').resolve()
w=int(sys.argv[1]);mode=sys.argv[2] if len(sys.argv)>2 else 'done'
seed=json.loads((Path(os.environ['KM_SEED_DIR'])/'seed.json').read_text())['save']
seed=json.loads(seed) if isinstance(seed,str) else seed
seed.update(level=4,xp=17,classId='guardian',gender='m')
errors=[]
switch="""() => {
 const a=km388Run,p=state.player;
 return {id:a.qaInitial,seed:a.qaSeed,zone:state.zone,clock:a.left,wave:a.wave,
 actor:[p.x,p.y,p.hp,p.mp,p.cd,p.skillCd,p.skill2Cd,p.skill3Cd,p.healCd],
 foe:state.enemies.map(e=>[e.id,e.x,e.y,e.hp,e.cd]),xp:a.snapshot.xp,used:a.snapshot.bossLife.xp_dungeon.used,paused:state.paused,auto:state.autoBattle};
}"""
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ['CHROME'],args=['--no-sandbox'])
 cx=br.new_context(offline=True,viewport={'width':w,'height':800 if w==360 else 852},has_touch=True,is_mobile=True)
 cx.add_init_script(init)
 def page(suffix='',qa=True):
  t=cx.new_page();t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto((root/'v3.html').as_uri()+('?qa=xp-dungeon-wave-fixture' if qa else '')+suffix,wait_until='domcontentloaded')
  t.wait_for_function("typeof km328Booted!=='undefined'&&km328Booted",timeout=45000)
  return t
 def enter(t):
  t.locator('#km3114Start').tap();t.locator('#km3106DungeonBtn:visible').tap()
  t.locator('[data-km3124-id="xpdungeon"]:visible').tap()
  return t.locator('#km3132Enter:visible')
 p=page('#onizleme')
 previous=p.evaluate("x=>records(JSON.stringify(x))",seed)['idb']
 p.close()
 p=page()
 b=enter(p)
 p.wait_for_function("!km328Writing&&!km328Pending");previous=p.evaluate("async()=> (await kmQaRead()).world")


 b.tap();p.wait_for_function("kmQaStatus.phase==='committed'&&km388Run?.qaInitial",timeout=15000)
 initial=p.evaluate('kmQaRead()')
 result=p.evaluate("""status=>{
  const r=km388Run,orig=Math.random,t0=performance.now();
  const data={start:{hp:state.player.hp,foes:state.enemies.map(x=>x.hp),left:r.left,seed:r.qaSeed,frame:r.qaFrame||0}};
  try{
   kmXpdStepping=true;state.paused=false;state.autoPath=false;state.skillAuto=[];
   state.autoBattle=status==='lost';
   if(status==='lost'){state.player.hp=1;state.player.healCd=1e6;}
   else {state.manual156=true;state.player.cd=state.player.healCd=1e6;for(const e of state.enemies)e.cd=1e6;}
   Math.random=()=>{let x=r.qaSeed>>>0;x^=x<<13;x^=x>>>17;x^=x<<5;r.qaSeed=x>>>0;return r.qaSeed/4294967296;};
   for(let i=0;i<3800&&!r.qaFinishObserved;i++){km388Tick(.04);tick(.04);r.qaFrame=(r.qaFrame||0)+1;}
  }finally{Math.random=orig;kmXpdStepping=false;state.paused=true;state.autoBattle=false;}
  return {...data,out:{hp:state.player.hp,foes:state.enemies.map(x=>x.hp),alive:state.enemies.filter(e=>!e.dead).length,
    left:r.left,seed:r.qaSeed,frame:r.qaFrame,status:r.qaFinishObserved,wave:r.wave},ms:performance.now()-t0};
 }""",mode)
 print(json.dumps(result),flush=True)
 assert result['out']['status']==mode and p.evaluate('kmQaRead()')==initial and not errors
