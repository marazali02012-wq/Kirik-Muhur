"""Usage: python test.py index.html chromium output_dir [--before]"""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

html, chrome, output = map(Path, sys.argv[1:4])
before = "--before" in sys.argv
output.mkdir(parents=True, exist_ok=True)
results = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=str(chrome), args=["--no-sandbox"])
    for width, height in [(360,800),(393,852),(412,915)]:
        page = browser.new_page(viewport={"width":width,"height":height},is_mobile=True,has_touch=True)
        errors = []
        page.on("pageerror",lambda exc: errors.append(str(exc)))
        if before:
            # Isolate the restore race from the older browser's missing hasOwn.
            page.add_init_script("Object.hasOwn ||= (o,k)=>Object.prototype.hasOwnProperty.call(o,k)")
        page.goto(html.resolve().as_uri())
        start = page.locator("#km3114Start")
        start.click()
        for step in range(3):
            page.locator("#km329Next").click()
        track = page.locator("#trackBtn")
        track.click()
        page.wait_for_function("state.manual156 && !state.autoPath && !state.introRouting")
        snapshot = "()=>({hero:state.heroName,coins:state.coins,receipts:state.questRewards,pos:[Math.round(state.player.x), Math.round(state.player.y)],index:state.missionIndex})"
        saved = page.evaluate(snapshot)
        page.reload()
        if before:
            page.wait_for_timeout(1200)
            results.append({"width":width,"errors":errors,"start_enabled":start.is_enabled()})
            page.screenshot(path=output/f"before-{width}.jpg",quality=75)
        else:
            start.click(timeout=15000)
            restored = page.evaluate(snapshot)
            assert saved == restored,(saved,restored)
            assert page.evaluate("state.manual156 && !state.introRouting")
            page.wait_for_timeout(800)
            assert page.evaluate(snapshot) == restored
            page.screenshot(path=output/f"after-{width}.jpg",quality=75)
            track.click()
            page.wait_for_function("!state.manual156 && (state.introRouting || state.autoPath)")
            page.wait_for_function("state.introStage >= 1 && state.questPhase !== 'ready'",timeout=40000)
            assert not errors,errors
            results.append({"width":width,"restored":restored,"quest":page.evaluate("state.questPhase"),"errors":errors})
        page.close()
    print(json.dumps(results,ensure_ascii=False,indent=2))
