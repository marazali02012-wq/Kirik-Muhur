"""Natural level-seven gate and mount unlock through existing game menus."""
import argparse,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import verify_mission,write_json

READ="""()=>({zone:state.zone,mission:state.missionIndex,level:state.level,xp:state.xp,coins:state.coins,mountOpen:!!state.mountOpen,
  gate:km3130Gate(),budget:km3132Ledger(state),arena:km3102Access(KM3132_XPA).remaining,dungeon:km3102Access(KM3132_XPD).remaining,
  receipts:[...state.questRewards]})"""
def main():
    p=argparse.ArgumentParser()
    for n in ('html','chromium','profile','output'):p.add_argument(n,type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);errors=[];ledger=[]
    with sync_playwright() as w:
        c=w.chromium.launch_persistent_context(a.profile.resolve(),executable_path=str(a.chromium.resolve()),args=['--no-sandbox'],
                  viewport={'width':393,'height':852},has_touch=True,is_mobile=True,offline=True)
        pg=c.pages[0];pg.on('pageerror',lambda e:errors.append(str(e)))
        def record(k, obj):
            ledger.append({'step':k,**obj});write_json(a.output/'ledger.json',ledger);print(k,obj,flush=True)
        try:
            pg.goto(a.html.resolve().as_uri());pg.locator('#km3114Start').click()
            start=pg.evaluate(READ);record('before',start)
            assert start['mission']==7 and start['level']==5 and start['xp']==173 and start['gate']['lv']==7 and start['budget']['used']==start['budget']['budget']==95 and not start['mountOpen'],start
            for i,kind in enumerate(('xparena','xpdungeon','xpdungeon'),1):
                before=pg.evaluate(READ)
                if before['level']>=7:break
                pg.locator('#trackBtn').click()
                assert pg.locator('#km3139Train').is_disabled()
                pg.locator('#km3139XPA' if kind=='xparena' else '#km3139XP').click()
                pg.locator('#km3132Enter').click()
                pg.wait_for_function("(k)=>km388Run?.def.kind===k",arg=kind,timeout=15000)
                entry=pg.evaluate("""()=>({status:km388Run.status,left:km388Run.left,waves:km388Run.def.waves,auto:state.autoBattle,initial:state.enemies.length,enemies:state.enemies.map(e=>e.hp)})""")
                assert entry['status']=='active' and entry['auto'] and entry['initial']>0,entry
                record('entered-'+str(i),entry)
                progress=[]
                end=time.monotonic()+196
                snapshot={}
                while time.monotonic()<end:
                    snapshot=pg.evaluate("""()=>km388Run?{status:km388Run.status,wave:km388Run.wave,left:Math.ceil(km388Run.left),
                     hp:Math.floor(state.player.hp),enemy:state.enemies.map(e=>[e.id,Math.floor(e.hp),e.dead])}:null""")
                    if snapshot and (not progress or snapshot!=progress[-1]):progress.append(snapshot)
                    if snapshot and snapshot['status']!='active':break
                    pg.wait_for_timeout(500)
                write_json(a.output/f'combat-{i}.json',progress)
                pg.locator('#km3132Exit').wait_for(timeout=12000)
                report=pg.evaluate("""()=>({status:km388Run.status,reward:km388Run.reward,wave:km388Run.wave,
                   expected:km3132Prize(km388Run.def,km388Run.startLevel),mission:km388Run.snapshot.missionIndex,
                   coins:km388Run.snapshot.coins,lv:km388Run.snapshot.level,xp:km388Run.snapshot.xp})""")
                record('finished-'+str(i),report);pg.screenshot(path=a.output/f'xp-result-{i}.jpg',quality=86)
                pg.locator('#km3132Exit').click()
                pg.locator('#km3122Close:visible').first.click(timeout=7000)
                after=pg.evaluate(READ);record('returned-'+str(i),after)
                assert report['status']=='won' and report['reward']['xp']==report['expected'] and report['mission']==7 and report['coins']==1089,report
                assert after['mission']==7 and after['coins']==1089 and after['budget']['used']==95
                assert after['arena']==before['arena']-(kind=='xparena') and after['dungeon']==before['dungeon']-(kind=='xpdungeon')
            unlocked=pg.evaluate(READ);record('level-gate',unlocked)
            assert unlocked['level']>=7 and unlocked['gate'] is None and unlocked['mission']==7
            route=a.output/'mission-7';route.mkdir(exist_ok=True)
            verify_mission(pg,7,route)
            final=pg.evaluate(READ);record('persisted-mount',final)
            assert final['mission']==8 and final['mountOpen'] and final['receipts'].count('mission-7')==1
            assert not errors,errors
        finally:
            write_json(a.output/'page-errors.json',errors)
            c.close()
if __name__=='__main__':main()
