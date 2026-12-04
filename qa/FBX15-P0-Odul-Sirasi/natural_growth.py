"""Run natural Q01 growth and collection without changing gameplay state or time."""
import argparse,json,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from story import verify_mission,write_json

P="""()=>({mission:state.missionIndex,zone:state.zone,level:state.level,xp:state.xp,gold:state.coins,
  gate:km3130Gate(),train:!!state.km3130Train,auto:state.autoPath,route:state.mapRoute?.kind??null,
  used:km3132Ledger(state).used, budget:km3132Ledger(state).budget,receipts:[...state.questRewards],
  xy:[Math.round(state.player.x),Math.round(state.player.y)],phase:state.questPhase})"""
def click_growth(page):
    page.locator('#trackBtn').click()
    button=page.locator('#km3139Train:visible, #km3130Train:visible').first
    button.click(timeout=7000)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('html','chromium','profile','output'):p.add_argument(n,type=Path)
    p.add_argument('--width',type=int,default=393)
    p.add_argument('--last',type=int,default=4)
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    trace=[];errors=[]
    with sync_playwright() as pw:
        c=pw.chromium.launch_persistent_context(args.profile.resolve(),executable_path=str(args.chromium.resolve()),
           args=['--no-sandbox'],viewport={'width':args.width,'height':852 if args.width==393 else 800},has_touch=True,is_mobile=True,offline=True)
        page=c.pages[0];page.on('pageerror',lambda e:errors.append(str(e)))
        def point(n):
            x=page.evaluate(P);trace.append({'step':n,'state':x});write_json(args.output/'growth.json',trace);print(n,x,flush=True);return x
        try:
            page.goto(args.html.resolve().as_uri());page.locator('#km3114Start').click()
            init=point('initial');assert init['mission']==3 and init['level']==3 and init['gate']['lv']==4,init
            page.screenshot(path=args.output/'growth-gate.jpg',quality=85)
            click_growth(page)
            page.wait_for_function("()=>state.km3130Train && state.zone==='village' && !!state.mapRoute")
            started=point('start');assert started['train']
            page.locator('#trackBtn').click()
            page.wait_for_function("()=>!state.km3130Train && !state.mapRoute")
            stopped=point('stop');page.wait_for_timeout(750)
            still=point('stopped_stable');assert max(abs(a-b) for a,b in zip(still['xy'],stopped['xy']))<=2
            page.reload();page.locator('#km3114Start').click();restored=point('reload_while_stopped')
            for k in ('mission','level','xp','gold','receipts','train'):assert restored[k]==stopped[k],(k,restored,stopped)
            click_growth(page)
            page.wait_for_function("()=>state.level>=4 && !state.km3130Train",timeout=90000)
            unlocked=point('natural_level_4');assert unlocked['mission']==3 and unlocked['level']==4 and unlocked['used']>init['used'],unlocked
            page.screenshot(path=args.output/'growth-complete.jpg',quality=85)
            for i in range(3,args.last+1):
                out=args.output/f'mission-{i}';out.mkdir(exist_ok=True)
                try:
                    verify_mission(page,i,out)
                finally:write_json(out/'page-errors.json',errors)
                assert not errors,errors
            assert not errors,errors
        finally:c.close()
if __name__=='__main__':main()
