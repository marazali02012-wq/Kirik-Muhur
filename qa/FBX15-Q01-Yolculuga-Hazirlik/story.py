"""Verify natural story rewards, one mission at a time, in an isolated Chromium profile."""
import argparse
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

READ = """() => ({
    mission: state.missionIndex, phase: state.questPhase, zone: state.zone,
    kills: state.missionKills, coins: state.coins, receipts: [...state.questRewards],
    shown: [...km325RewardShown], rewardQueue: km325RewardQueue.map(x=>x.id), rewardOpen:km325RewardOpen, modalHidden:$('modal').classList.contains('hidden'), modal:($('modalBody').querySelector('h1,h2')?.textContent??''), reveal:$('km335Reveal')?.dataset.title??null, petOpen:!!state.petOpen, suspended:km395Suspended(), target: moveTarget?{x:moveTarget.x,y:moveTarget.y}:null, pos:[Math.round(state.player.x),Math.round(state.player.y)], auto: state.autoPath, intro: state.introRouting,
    manual: km3156Manual(), paused: state.paused, hp: Math.round(state.player.hp),
    bosses: state.enemies.filter(e => e.type === 'boss' && !e.dead).map(e => [e.id, e.hp]),
    reward: window.__km325LastReward ? {
        id: window.__km325LastReward.id, coins: window.__km325LastReward.coin,
        title: window.__km325LastReward.title, npc: window.__km325LastReward.npc
    } : null
})"""

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def verify_mission(page, number, output):
    receipt = f'mission-{number}'
    quest = page.evaluate('missionInfo()')
    initial = page.evaluate(READ)
    assert initial['mission'] == number and receipt not in initial['receipts'], initial
    if not (initial['auto'] or initial['intro']):
        page.locator('#trackBtn').click()
    timeline = []
    first_boss_hp = None
    captured_fight = False
    suspension = []
    started = time.monotonic()
    while time.monotonic() - started < 40:
        state = page.evaluate(READ)
        if not timeline or timeline[-1]['state'] != state:
            timeline.append({'seconds': round(time.monotonic() - started, 2), 'state': state})
            print(number, timeline[-1]['seconds'],state['phase'],state['zone'],state['kills'],state['coins'],state['shown'],state['rewardQueue'],state['rewardOpen'],state['paused'],state['modalHidden'],state['modal'],state['reveal'],state['suspended'],flush=True)
        if number == 4 and not suspension and state['phase']=='hunt' and state['kills']==1 and not state['paused']:
            page.locator('#trackBtn').click()
            held=page.evaluate(READ);suspension.append(held)
            assert held['manual'] and not held['auto'] and held['kills']==1 and held['target'] is None,held
            page.screenshot(path=output/'paused.jpg',quality=87)
            page.wait_for_timeout(700)
            grounded=page.evaluate(READ);assert grounded['pos']==held['pos'] and grounded['kills']==1,grounded
            page.reload();page.locator('#km3114Start').click()
            restored=page.evaluate(READ);suspension.append(restored)
            for k in ['mission','kills','coins','phase','zone','pos','receipts','manual']:assert restored[k]==held[k],(k,held,restored)
            if restored['auto'] or not restored['manual']:raise AssertionError(restored)
            page.locator('#trackBtn').click()
            resumed=page.evaluate(READ);suspension.append(resumed);assert resumed['auto'] and not resumed['manual']
            write_json(output/'pause-reload-resume.json',suspension)
        if number == 1 and state['zone'] == 'arena' and state['bosses']:
            hp = state['bosses'][0][1]
            if first_boss_hp is None:
                first_boss_hp = hp
            if hp < first_boss_hp and not captured_fight:
                page.screenshot(path=output/'combat.jpg',quality=83)
                captured_fight = True
        if receipt in state['shown']:
            break
        page.wait_for_timeout(250)
    write_json(output/'route.json',timeline)
    page.screenshot(path=output/'delivery.jpg',quality=83)
    assert state['mission'] == number + 1 and state['receipts'].count(receipt) == state['shown'].count(receipt) == 1, state
    assert state['zone'] == quest['returnZone'] and state['reward']['id'] == receipt
    assert state['reward']['coins'] == quest['coin']
    home = [row['state'] for row in timeline if row['state']['phase']=='return' and row['state']['zone']==quest['returnZone']]
    if not home and number==7 and quest['kind']=='inspect':
        # The stable and Seyis Tolga share the hand-in radius: the return phase can
        # legitimately begin and end between two 250 ms observations.
        point=quest['points'][0]
        home=[row['state'] for row in timeline if row['state']['mission']==number and row['state']['zone']==quest['returnZone']
           and row['state']['phase']=='hunt' and ((row['state']['pos'][0]-point['x'])**2+(row['state']['pos'][1]-point['y'])**2)**.5<100]
    assert home,(home,state)
    # The sixth story hand-in crosses level 5. Reconcile the two independent receipts.
    new = set(state['receipts'])-set(home[-1]['receipts'])
    earned_levels=page.evaluate("""ids=>KM335_LVREW.filter(o=>ids.includes('lv335-'+o.lv)).map(o=>({id:'lv335-'+o.lv,coin:o.coin}))""",list(new))
    assert new=={receipt,*[r['id'] for r in earned_levels]},new
    delta=quest['coin']+sum(r['coin'] for r in earned_levels)
    assert state['coins']==home[-1]['coins']+delta,(home[-1],state,earned_levels)
    if number==3:
        first_paid=next(t for t in timeline if t['state']['mission']==4)
        first_shown=next(t for t in timeline if receipt in t['state']['shown'])
        latency=round(first_shown['seconds']-first_paid['seconds'],2)
        record={'timelinePaid':first_paid,'timelinePopup':first_shown,'delaySeconds':latency}
        write_json(output/'reveal-order.json',record)
        assert latency<=1.5 and first_paid['state']['reveal'] is None and state['reveal'] is None,record
        assert state['petOpen'] and state['rewardOpen'],state
        page.locator('#km325RewardOk').click()
        page.wait_for_function("()=>$('km335Reveal')?.dataset.title==='Ruh Tilkisi' && !km325RewardOpen",timeout=3500)
        companion=page.evaluate(READ)
        assert companion['coins']==state['coins'] and companion['receipts']==state['receipts'],companion
        page.screenshot(path=output/'companion-after.jpg',quality=87)
        write_json(output/'reveal-order.json',{**record,'companionAfter':companion})
        page.locator('#km335RevealOk').click()
    if number==4:assert suspension
    if number==5:
        assert earned_levels==[{'id':'lv335-5','coin':150}],earned_levels
        page.locator('#km325RewardOk').click()
        page.wait_for_function("()=>window.__km325LastReward?.id==='lv335-5'",timeout=12000)
        lvl=page.evaluate(READ)
        assert lvl['shown'].count(receipt)==lvl['shown'].count('lv335-5')==1 and lvl['reward']['coins']==150,lvl
        assert lvl['coins']==state['coins'],lvl
        page.screenshot(path=output/'level-award.jpg',quality=87)
        write_json(output/'level-award.json',{'before':home[-1]['coins'],'missionReward':state['reward'],'levelReward':lvl['reward'],'after':lvl['coins'],'receipts':lvl['receipts'],'shown':lvl['shown']})
    samples = [row['state'] for row in timeline]
    if number == 1:
        arena = [row for row in samples if row['zone'] == 'arena']
        assert {row['zone'] for row in samples} >= {'forest','arena','village'}
        live = [enemy for row in arena for enemy in row['bosses']]
        assert captured_fight and live and all(len(row['bosses'])<=1 for row in arena)
        assert len({enemy[0] for enemy in live}) == 1
        assert min(enemy[1] for enemy in live) < max(enemy[1] for enemy in live)
        assert any(row['phase']=='return' and not row['bosses'] for row in arena)
    page.reload()
    page.locator('#km3114Start').click()
    restored = page.evaluate(READ)
    for key in ('mission','coins','receipts','petOpen'):
        assert restored[key] == state[key],(key,restored,state)
    for _ in range(2):
        assert not page.evaluate('deliverMissionAtNPC()')
    final = page.evaluate(READ)
    assert final['receipts'] == state['receipts'] and final['coins'] == state['coins']
    write_json(output/'reload.json',restored)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('html','chromium','profile','output'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--first',type=int,default=0,help='First expected zero-based mission index')
    parser.add_argument('--last',type=int,default=1,help='Last mission index, inclusive')
    args = parser.parse_args()
    with sync_playwright() as pw:
        context = pw.chromium.launch_persistent_context(args.profile.resolve(),executable_path=str(args.chromium),
            args=['--no-sandbox'],viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
        page = context.pages[0]
        errors = []
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.goto(args.html.resolve().as_uri())
        page.locator('#km3114Start').click()
        if page.locator('#km329Next').is_visible():
            for _ in range(3):
                page.locator('#km329Next').click()
        for number in range(args.first,args.last+1):
            output = args.output/f'mission-{number}'
            output.mkdir(parents=True,exist_ok=True)
            try:
                verify_mission(page,number,output)
            finally:
                write_json(output/'page-errors.json',errors)
            assert not errors,errors
        context.close()

if __name__ == '__main__':
    main()

