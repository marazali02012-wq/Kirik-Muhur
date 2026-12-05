"""Test the real FBX15 save-owner handoff in a copy of a naturally earned 4-mission Chromium profile."""
import argparse, asyncio, hashlib, json, shutil
from pathlib import Path
from playwright.async_api import async_playwright

SHA = '880ed0bdd3791c423fa3ac2a347dcd89b2873e8759bdd4095269e78afa385213'
PROBE = """(() => {
  const native = IDBFactory.prototype.open;
  window.__qasa = [];
  IDBFactory.prototype.open = function(name,...args) {
   const request=native.call(this,name,...args);
   if(typeof name==='string'&&name.endsWith('.session')){
    const row={version:args[0]??null,open:performance.timeOrigin+performance.now(),events:[]};
    window.__qasa.push(row);
    for(const type of ['blocked','upgradeneeded','success','error'])request.addEventListener(type,()=>row.events.push([type,performance.timeOrigin+performance.now()]));
   }
   return request;
  };
})();"""
GATE = """(() => { const on=document.addEventListener; document.addEventListener=function(type,fn,...rest){ if(type!=='DOMContentLoaded'||typeof fn!=='function'||!String(fn).includes('await kmClaimSaveSession()'))return on.call(this,type,fn,...rest); return on.call(this,type,function(e){window.__qaStart=()=>{delete window.__qaStart;return fn.call(this,e);};},...rest); }; })();"""
READ = """()=>({mode:state.mode,owns:kmCanWriteSave(),mission:state.missionIndex,coins:state.coins,
 receipt:state.questRewards.filter(x=>x==='mission-4').length,
 button:document.querySelector('#km3114Start')?.textContent??'', ownerProbe:window.__qasa})"""
DISK = """async()=>{const brief=s=>({m:s.missionIndex,c:s.coins,n:s.questRewards.filter(x=>x==='mission-4').length});
 const m=await km328ReadIdb();return {local:brief(JSON.parse(localStorage.getItem(SAVE_V32))),backup:m.ok&&brief(JSON.parse(m.raw))}}"""

async def test(args):
    assert hashlib.sha256(args.html.read_bytes()).hexdigest()==SHA
    args.output.mkdir(parents=True,exist_ok=True)
    shutil.copytree(args.seed,args.profile)
    result={'width':args.width,'launch_gap_ms':args.gap,'errors':[]}
    async with async_playwright() as pw:
        ctx=await pw.chromium.launch_persistent_context(args.profile.resolve(),executable_path=str(args.chromium),args=['--no-sandbox'],
            offline=True,viewport={'width':args.width,'height':800 if args.width==360 else 852},has_touch=True,is_mobile=True)
        await ctx.add_init_script(PROBE+(GATE if args.barrier else ''))
        a=ctx.pages[0]
        b=await ctx.new_page()
        for p in (a,b):p.on('pageerror',lambda e:result['errors'].append(str(e)))
        uri=args.html.resolve().as_uri()
        async def load(page, delay):
            await asyncio.sleep(delay/1000)
            await page.goto(uri,wait_until='domcontentloaded')
            await page.wait_for_function("()=>typeof km328Booted!=='undefined'&&km328Booted",timeout=25000)
        try:
            if args.barrier:
                async def prepare(page):
                    await page.goto(uri,wait_until='domcontentloaded')
                    await page.wait_for_function("()=>typeof window.__qaStart==='function'",timeout=25000)
                await asyncio.gather(prepare(a),prepare(b))
                deadline=await a.evaluate("Date.now()+1250")
                await asyncio.gather(*[p.evaluate("(at)=>setTimeout(()=>window.__qaStart(), Math.max(0,at-Date.now()))",deadline) for p in (a,b)])
                await asyncio.gather(*[p.wait_for_function("()=>km328Booted",timeout=25000) for p in (a,b)])
            else:
                await asyncio.gather(load(a,max(args.gap,0)),load(b,max(-args.gap,0)))
            r=await asyncio.gather(a.evaluate(READ),b.evaluate(READ));result['initial']=r
            result['firstOpenGap']=round(abs(r[0]['ownerProbe'][0]['open']-r[1]['ownerProbe'][0]['open']),2)
            if args.barrier:assert result['firstOpenGap']<=100,result
            if sum(x['owns'] for x in r)!=1:raise AssertionError(('not exactly one writer',r))
            owner,loser=(a,b) if r[0]['owns'] else (b,a)
            result['initialDisk']=await owner.evaluate(DISK)
            assert result['initialDisk']=={k:{'m':4,'c':595,'n':0} for k in ('local','backup')},result
            result['deniedBefore']=await loser.evaluate("""()=>({save:!!save(),reset:!!km328Reset(),active:kmCanWriteSave()})""")
            assert not any(result['deniedBefore'].values()),result
            await loser.screenshot(path=args.output/'blocked.jpg',quality=85)
            await owner.locator('#km3114Start').tap()
            await owner.wait_for_function("()=>state.mode==='game'")
            start=await owner.evaluate(READ);result['started']=start
            if not await owner.evaluate("state.autoPath || state.autoBattle || state.introRouting"):
              await owner.locator('#trackBtn').tap()
            await owner.wait_for_function("()=>state.questRewards.includes('mission-4') && km325RewardShown.includes('mission-4')",timeout=80000)
            result['reward']=await owner.evaluate(READ)
            assert (result['reward']['mission'],result['reward']['coins'],result['reward']['receipt'])==(5,691,1),result
            await owner.screenshot(path=args.output/'reward.jpg',quality=84)
            result['deniedAfter']=await loser.evaluate("""()=>({save:!!save(),reset:!!km328Reset(),active:kmCanWriteSave()})""")
            assert not any(result['deniedAfter'].values()),result
            await loser.goto('about:blank')
            await loser.close()
            expected={k:{'m':5,'c':691,'n':1} for k in ('local','backup')}
            result['afterLoser']=await owner.evaluate(DISK)
            assert result['afterLoser']==expected,result
            await owner.close()
            fresh=await ctx.new_page()
            fresh.on('pageerror',lambda e:result['errors'].append(str(e)))
            if args.barrier:
                await prepare(fresh);await fresh.evaluate('()=>{window.__qaStart()}');await fresh.wait_for_function('()=>km328Booted')
            else:await load(fresh,0)
            await fresh.locator('#km3114Start').tap()
            result['reopen']=await fresh.evaluate(READ); result['reopenedDisk']=await fresh.evaluate(DISK)
            assert result['reopenedDisk']==expected and (result['reopen']['mission'],result['reopen']['coins'],result['reopen']['receipt'])==(5,691,1) and not result['errors'],result
            await fresh.screenshot(path=args.output/'reopen.jpg',quality=84)
            result['pass']=True
        finally:
            (args.output/'kanit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
            await ctx.close()
        print(args.width,args.gap,[(x['owns'],len(x['ownerProbe'])) for x in result['initial']],result['reopen']['coins'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('html','chromium','seed','profile','output'):p.add_argument(k,type=Path)
    p.add_argument('--width',type=int,required=True);p.add_argument('--gap',type=int,default=0);p.add_argument('--barrier',action='store_true')
    asyncio.run(test(p.parse_args()))

