"""Play the first story mission through the normal UI, using a fresh save."""
import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

html, chromium, output = map(Path, sys.argv[1:4])
output.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=str(chromium), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':393,'height':852},has_touch=True,is_mobile=True)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(html.resolve().as_uri())
    start = page.locator('#km3114Start')
    start.click()
    for _ in range(3):
        page.locator('#km329Next').click()
    read = """()=>({phase:state.questPhase,zone:state.zone,kills:state.missionKills,mission:state.missionIndex,
        gold:state.coins,receipts:state.questRewards,paused:state.paused,shown:km325RewardShown.slice(),
        pos:[Math.round(state.player.x),Math.round(state.player.y)]})"""
    history = []
    started = time.monotonic()
    while time.monotonic()-started < 180:
        state = page.evaluate(read)
        if not history or state != history[-1]['state']:
            print(round(time.monotonic()-started),state,flush=True)
            history.append({'seconds':round(time.monotonic()-started,1),'state':state})
        if 'mission-0' in state['shown']:
            break
        page.wait_for_timeout(1000)
    (output/'route.json').write_text(json.dumps(history,ensure_ascii=False,indent=2))
    page.screenshot(path=output/'result.jpg',quality=80)
    assert state['shown'].count('mission-0') == state['receipts'].count('mission-0') == state['mission'] == 1
    page.reload()
    start.click()
    restored = page.evaluate(read)
    assert restored['gold']==state['gold'] and restored['mission']==1 and restored['receipts']==state['receipts']
    for _ in range(2):
        assert not page.evaluate('deliverMissionAtNPC()')
    assert page.evaluate(read)['gold']==state['gold'] and not errors
    (output/'reload.json').write_text(json.dumps(restored,ensure_ascii=False,indent=2))

