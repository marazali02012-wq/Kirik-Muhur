"""Verify natural story rewards, one mission at a time, in an isolated Chromium profile."""
import argparse
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

READ = """() => ({
    mission: state.missionIndex, phase: state.questPhase, zone: state.zone,
    kills: state.missionKills, coins: state.coins, receipts: [...state.questRewards],
    shown: [...km325RewardShown], auto: state.autoPath, intro: state.introRouting,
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
    print("initial",number,initial,page.locator('#trackBtn').text_content(),flush=True)
    if not (initial['auto'] or initial['intro']):
        page.locator('#trackBtn').click()
    timeline = []
    first_boss_hp = None
    captured_fight = False
    started = time.monotonic()
    while time.monotonic() - started < 180:
        if number==3 and page.locator('#km325RewardOk').is_visible() and page.evaluate("window.__km325LastReward?.id!=='mission-3'"):
            page.locator('#km325RewardOk').tap()
        state = page.evaluate(READ)
        if not timeline or timeline[-1]['state'] != state:
            timeline.append({'seconds': round(time.monotonic() - started, 2), 'state': state})
            print(number, timeline[-1]['seconds'],state['phase'],state['zone'],state['kills'],state['coins'],flush=True)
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
    assert home and state['coins'] == home[-1]['coins'] + quest['coin'], (home[-1:], state)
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
    for key in ('mission','coins','receipts'):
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
            if number == 3 and page.evaluate('state.level<4'):
                page.locator('#trackBtn').tap()
                page.locator('#km3139Train').tap(timeout=10000)
                page.wait_for_function('()=>state.level>=4',timeout=120000)
                if page.locator('#km325RewardOk').is_visible():page.locator('#km325RewardOk').tap()
                print("natural Lv4",page.evaluate('state.coins'),flush=True)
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

