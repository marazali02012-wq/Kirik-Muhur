const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { chromium } = require('playwright-core');

const [url, destination, expected] = process.argv.slice(2);
const cases = [
    { viewport: [360, 800], hero: 'guardian', source: 'normal' },
    { viewport: [393, 852], hero: 'weaver', source: 'mage' },
    { viewport: [412, 915], hero: 'guardian', source: 'pet' },
    { viewport: [360, 800], hero: 'guardian', source: 'spin', skill: 's1' },
    { viewport: [393, 852], hero: 'guardian', source: 'jump', skill: 's2' },
    { viewport: [412, 915], hero: 'guardian', source: 'nova', skill: 's3' },
];

async function runCase(browser, { viewport: [width, height], hero, source, skill }) {
    const context = await browser.newContext({
        viewport: { width, height }, isMobile: true, hasTouch: true,
    });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    try {
        await page.goto(url, { waitUntil: 'domcontentloaded' });
        await page.locator('#km3114Start').tap();
        if (hero !== 'guardian') await page.locator(`[data-pick="${hero}"]`).tap();
        await page.locator('#km329Next').tap();
        await page.locator('#km329Next').tap();
        await page.locator('#km329Name').fill('QA Mühür');
        // Freeze simulation after the first natural automatic attack queues its delayed impact.
        await page.evaluate(({ source, skill }) => {
            const runTick = tick;
            window.pauseProbe = {};
            tick = dt => {
                if (window.pauseProbe.hold) return;
                if (skill && !window.pauseProbe.enemy && state.questPhase === 'hunt') {
                    // Unlock only the target ability and let the real auto-combat choose it.
                    state.level = KM333_UNLOCK[skill];
                    state.skillAuto = [skill];
                    state.player.cd = 0.5;
                }
                runTick(dt);
                if (window.pauseProbe.enemy || state.questPhase !== 'hunt' || !state.autoBattle) return;
                const cast = {
                    normal: kmNormalCast, pet: kmNormalCast, mage: kmMageCast,
                    spin: kmSpinCast, jump: kmJumpCast, nova: kmNovaCast,
                }[source];
                if (!cast || cast.hit) return;
                if (source === 'mage' && !cast.sh) return;
                window.pauseProbe.enemy = cast.e || cast.targets[0];
                window.pauseProbe.hold = true;
            };
        }, { source, skill });
        await page.locator('#km329Next').tap();
        await page.waitForFunction(() => window.pauseProbe.hold, null, { timeout: 45000 });
        const snapshot = () => page.evaluate(() => {
            const { enemy } = window.pauseProbe;
            return {
                hp: enemy.hp, x: state.player.x, y: state.player.y,
                kills: state.missionKills, coins: state.coins,
                manual: km3156Manual(), autoPath: state.autoPath, autoBattle: state.autoBattle,
                action: $('trackBtn').dataset.questAction,
                receipts: state.questRewards.slice(),
            };
        });
        const active = await snapshot();
        assert.equal(active.action, 'pause');
        await page.screenshot({ path: `${destination}/${source}-active.png` });
        await page.locator('#trackBtn').tap();
        const paused = await snapshot();
        assert.equal(paused.action, 'resume');
        assert.equal(paused.manual, true);
        assert.equal(paused.autoBattle, false);
        assert.equal(paused.autoPath, false);
        if (source === 'pet') {
            // Isolate companion damage from the already reproduced delayed normal strike.
            await page.evaluate(() => {
                kmNormalCast = null;
                state.pet = true;
                state.petOpen = true;
                state.petTimer = 0;
            });
        }
        await page.evaluate(() => { window.pauseProbe.hold = false; });
        await page.waitForTimeout(1100);
        const waited = await snapshot();
        await page.screenshot({ path: `${destination}/${source}-paused.png` });
        assert.deepEqual([waited.x, waited.y], [paused.x, paused.y]);
        if (expected === 'fixed') {
            assert.equal(waited.hp, paused.hp, source);
            assert.equal(waited.kills, paused.kills);
            assert.equal(waited.coins, paused.coins);
            assert.deepEqual(waited.receipts, paused.receipts);
            await page.locator('#trackBtn').tap();
            await page.waitForFunction(previousHp => !km3156Manual() &&
                window.pauseProbe.enemy.hp < previousHp, paused.hp);
            const resumed = await snapshot();
            await page.screenshot({ path: `${destination}/${source}-resumed.png` });
            assert.equal(resumed.autoBattle, true);
            let reopened = null;
            let delivery = null;
            if (source === 'normal') {
                await page.locator('#trackBtn').tap();
                await page.waitForFunction(() => {
                    const local = localStorage.getItem(SAVE_V32);
                    return km3156Manual() && !!local && JSON.parse(local).manual156 === true;
                });
                const saved = await page.evaluate(async () => {
                    const local = localStorage.getItem(SAVE_V32);
                    let mirror;
                    for (let i = 0; i < 25; i++) {
                        mirror = await km328ReadIdb();
                        if (mirror.raw === local) break;
                        await new Promise(resolve => setTimeout(resolve, 40));
                    }
                    return { equal: mirror.raw === local, data: JSON.parse(local) };
                });
                assert.equal(saved.equal, true);
                await page.reload({ waitUntil: 'domcontentloaded' });
                await page.locator('#km3114Start').tap();
                reopened = await page.evaluate(() => ({
                    manual: km3156Manual(), autoBattle: state.autoBattle, kills: state.missionKills,
                    coins: state.coins, receipts: state.questRewards.slice(),
                }));
                assert.deepEqual(reopened, {
                    manual: true, autoBattle: false, kills: saved.data.missionKills,
                    coins: saved.data.coins, receipts: saved.data.questRewards,
                });
                await page.screenshot({ path: `${destination}/normal-reopened.png` });
                const current = await context.newPage();
                current.on('pageerror', error => errors.push(error.message));
                await current.goto(url, { waitUntil: 'domcontentloaded' });
                await current.locator('#km3114Start').tap();
                await page.waitForFunction(() => !kmCanWriteSave() && state.mode === 'select');
                assert.equal(await current.evaluate(() => km3156Manual()), true);
                await current.locator('#trackBtn').tap();
                await current.waitForFunction(() => state.questRewards.includes('mission-0') &&
                    km325RewardShown.includes('mission-0'), null, { timeout: 80000 });
                await current.screenshot({ path: `${destination}/normal-reward.png` });
                const reward = await current.evaluate(() => JSON.parse(localStorage.getItem(SAVE_V32)));
                assert.equal(reward.questRewards.filter(id => id === 'mission-0').length, 1);
                assert.equal(reward.missionIndex, 1);
                await page.goto('about:blank');
                await page.close();
                await current.waitForFunction(async ({ coins, mission }) => {
                    const { raw } = await km328ReadIdb();
                    return [raw, localStorage.getItem(SAVE_V32)].every(raw => {
                        const save = JSON.parse(raw);
                        return save.coins === coins && save.missionIndex === mission &&
                            save.questRewards.filter(id => id === 'mission-0').length === 1;
                    });
                }, { coins: reward.coins, mission: reward.missionIndex });
                delivery = { coins: reward.coins, mission: reward.missionIndex, receipts: reward.questRewards };
            }
            assert.deepEqual(errors, []);
            return { width, height, hero, source, active, paused, waited, resumed, reopened, delivery, errors };
        }
        assert.ok(waited.hp < paused.hp, `Expected the old ${source} damage to reproduce`);
        assert.deepEqual(errors, []);
        return { width, height, hero, source, active, paused, waited, errors };
    } finally {
        await context.close();
    }
}

async function main() {
    await fs.mkdir(destination, { recursive: true });
    const browser = await chromium.launch({
        executablePath: process.env.CHROMIUM || '/usr/bin/chromium', args: ['--no-sandbox'],
    });
    try {
        const results = [];
        for (let i = 0; i < cases.length; i += 3) {
            results.push(...await Promise.allSettled(cases.slice(i, i + 3).map(test => runCase(browser, test))));
        }
        await fs.writeFile(`${destination}/results.json`, JSON.stringify(results.map(result =>
            result.status === 'fulfilled' ? result.value : { error: String(result.reason) }), null, 2) + '\n');
        for (const result of results) {
            if (result.status === 'fulfilled') {
                const { source, paused, waited, resumed } = result.value;
                console.log(source, paused.hp, '→', waited.hp, resumed ? `→ ${resumed.hp}` : '');
            } else {
                console.error(result.reason);
                process.exitCode = 1;
            }
        }
    } finally {
        await browser.close();
    }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
