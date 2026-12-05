"""Run the stale-tab regression in a copy of a naturally earned mission-4 profile."""
import argparse
import json
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

SUMMARY = """s => s && ({
    mission: s.missionIndex, coins: s.coins, receipts: s.questRewards.slice(),
    inventory: s.inv.map(item => item && [item.id,item.name,item.qty]),
    gear: s.equipment, level: s.level
})"""
KEY = "mission-4"


def read_disk(page):
    return page.evaluate("""async () => {
        const brief = """ + SUMMARY + """;
        const mirror = await km328ReadIdb();
        return {local: brief(JSON.parse(localStorage.getItem(SAVE_V32))),
                backup: mirror.ok ? brief(JSON.parse(mirror.raw)) : null};
    }""")


def snap(page):
    return page.evaluate("(" + SUMMARY + ")(state)")


def start(page, url):
    page.goto(url, wait_until="domcontentloaded")
    page.locator("#km3114Start").click()
    page.wait_for_function("state.mode==='game'")


def run(args):
    dest = args.output
    dest.mkdir(parents=True, exist_ok=True)
    if args.profile.exists():
        raise ValueError("Choose an unused test profile path")
    shutil.copytree(args.seed, args.profile)
    result = {"expected": args.expect, "viewport": [args.width,args.height], "pageErrors": []}
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            args.profile.resolve(), executable_path=str(args.chrome.resolve()),
            args=["--no-sandbox"], viewport={"width":args.width,"height":args.height},
            is_mobile=True, has_touch=True)
        def watch(page):
            page.on("pageerror", lambda error: result["pageErrors"].append(str(error)))
        ctx.on("page", watch)
        old = ctx.pages[0]
        watch(old)
        try:
            url = args.html.resolve().as_uri()
            start(old, url)
            if not old.evaluate("km3156Manual()"):
                old.locator("#trackBtn").click()
            old.wait_for_function("km3156Manual()")
            result["old"] = snap(old)
            active = ctx.new_page()
            start(active, url)
            if not active.evaluate("state.autoPath || state.autoBattle || state.introRouting"):
                active.locator("#trackBtn").click()
            active.wait_for_function("state.questRewards.includes('mission-4') && km325RewardShown.includes('mission-4')", timeout=90000)
            result["delivery"] = snap(active)
            result["deliveredToDisk"] = read_disk(active)
            active.screenshot(path=dest/"teslim.jpg", quality=82)
            result["oldCanPlay"] = old.evaluate("state.mode==='game'")
            if args.expect == "protected":
                old.screenshot(path=dest/"eski-sekme.jpg", quality=80)
                stale = old.evaluate("""() => {
                    const raw = JSON.stringify({broken:'stale retry'});
                    const write = !!save(), reset = km328Reset(), recover = km3178RecoverAmbiguous();
                    km328Mirror(raw);
                    return {write,reset,recover,queued:km328Pending===raw};
                }""")
                result["staleWrites"] = stale
                assert not any(stale.values()), stale
            old.goto("about:blank")
            old.close()
            result["afterOldExit"] = read_disk(active)
            reopened = ctx.new_page()
            start(reopened, url)
            result["reopened"] = snap(reopened)
            result["reopenedDisk"] = read_disk(reopened)
            reopened.screenshot(path=dest/"yeniden-acilis.jpg",quality=83)
            initial, delivered, restored = (result[k] for k in ("old","delivery","reopened"))
            assert initial["mission"] == 4 and KEY not in initial["receipts"], initial
            assert delivered["mission"] == 5 and delivered["coins"] - initial["coins"] == 96, delivered
            assert delivered["receipts"].count(KEY) == 1, delivered
            assert result["deliveredToDisk"]["local"] == delivered
            if args.expect == "regression":
                assert result["oldCanPlay"] and result["afterOldExit"]["local"] == initial and restored == initial
            else:
                assert not result["oldCanPlay"] and restored == delivered
                for pair in ("afterOldExit","reopenedDisk"):
                    for store in ("local","backup"):
                        assert result[pair][store] == delivered, (pair,store,result[pair])
                assert not reopened.evaluate("deliverMissionAtNPC() || deliverMissionAtNPC()")
                assert snap(reopened) == delivered
                result["duplicateRejectedTwice"] = True
            assert not result["pageErrors"], result["pageErrors"]
            result["result"] = "reproduced" if args.expect == "regression" else "passed"
        finally:
            (dest/"sonuc.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
            ctx.close()
    print(result["result"], "→".join(str(result[k]["coins"]) for k in ("old","delivery","reopened")),flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("html","chrome","seed","profile","output"):
        p.add_argument(arg,type=Path)
    p.add_argument("--expect",choices=["regression","protected"],required=True)
    p.add_argument("--width",default=393,type=int)
    p.add_argument("--height",default=852,type=int)
    run(p.parse_args())
