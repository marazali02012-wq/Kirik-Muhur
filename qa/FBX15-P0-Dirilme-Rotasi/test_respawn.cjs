const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { chromium } = require('playwright-core');

const [url, destination, expected] = process.argv.slice(2);

async function testRespawn(browser, width, height) {
    const context = await browser.newContext({
        viewport: { width, height }, isMobile: true, hasTouch: true,
    });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const output = path => `${destination}/${width}-${path}`;
    const snapshot = async () => page.evaluate(() => ({
        mode: state.mode, hp: state.player.hp, maxHp: state.player.maxHp,
        zone: state.zone, x: state.player.x, y: state.player.y,
        mission: state.missionIndex, phase: state.questPhase, kills: state.missionKills,
        coins: state.coins, receipts: state.questRewards.slice(), manual: km3156Manual(),
        autoPath: state.autoPath, autoBattle: state.autoBattle,
        route: state.mapRoute ? state.mapRoute.zone : null, target: state.targetId,
        movingTo: !!moveTarget, action: $('trackBtn').dataset.questAction,
    }));
    try {
        await page.goto(url, { waitUntil: 'domcontentloaded' });
        await page.locator('#km3114Start').tap();
        await page.locator('#km329Next').tap();
        await page.locator('#km329Next').tap();
        await page.locator('#km329Name').fill('QA Mühür');
        await page.locator('#km329Next').tap();
        await page.waitForFunction(() => state.zone === 'forest' && state.questPhase === 'hunt' &&
            state.autoBattle && state.missionKills >= 1 && state.missionKills < missionInfo().count,
        null, { timeout: 50000 });
        // Move a normal, living world enemy into range to reproduce the lethal impact.
        await page.evaluate(() => {
            const target = state.enemies.find(enemy => !enemy.dead && enemy.type === missionInfo().id);
            if (!target) throw new Error('The real quest has no living enemy to test');
            target.x = state.player.x + 10;
            target.y = state.player.y;
            target.attack = 100000;
            target.cd = 0;
            state.player.cd = 30;
            state.player.skillCd = 30;
            state.player.skill2Cd = 30;
            state.player.skill3Cd = 30;
        });
        await page.locator('#respawn').waitFor();
        const dead = await snapshot();
        assert.equal(dead.mode, 'dead');
        assert.equal(dead.hp, 0);
        assert.equal(dead.mission, 0);
        assert.ok(dead.kills > 0 && dead.kills < 3);
        assert.deepEqual(dead.receipts, []);
        await page.screenshot({ path: output('dead.png') });
        await page.locator('#respawn').tap();
        await page.waitForTimeout(1100);
        const respawned = await snapshot();
        assert.equal(respawned.mode, 'game');
        assert.equal(respawned.hp, respawned.maxHp);
        assert.equal(respawned.zone, 'village');
        for (const field of ['mission', 'kills', 'coins', 'receipts']) {
            assert.deepEqual(respawned[field], dead[field], field);
        }
        await page.screenshot({ path: output('respawned.png') });
        if (expected === 'regression') {
            assert.equal(respawned.manual, false);
            assert.equal(respawned.autoPath, true);
            assert.equal(respawned.movingTo, true);
            assert.deepEqual(errors, []);
            return { width, height, dead, respawned, errors };
        }
        assert.equal(respawned.manual, true);
        assert.deepEqual([respawned.x, respawned.y], [480, 580]);
        assert.equal(respawned.autoPath, false);
        assert.equal(respawned.autoBattle, false);
        assert.equal(respawned.movingTo, false);
        assert.equal(respawned.action, 'resume');
        await page.reload({ waitUntil: 'domcontentloaded' });
        await page.locator('#km3114Start').tap();
        const reopened = await snapshot();
        assert.equal(reopened.manual, true);
        assert.equal(reopened.kills, dead.kills);
        await page.locator('#trackBtn').tap();
        await page.waitForFunction(() => !km3156Manual() && state.zone === 'forest' &&
            state.questPhase === 'hunt', null, { timeout: 45000 });
        const resumed = await snapshot();
        await page.waitForFunction(() => state.questRewards.includes('mission-0') &&
            km325RewardShown.includes('mission-0'), null, { timeout: 85000 });
        const delivered = await snapshot();
        assert.equal(delivered.mission, 1);
        assert.deepEqual(delivered.receipts, ['mission-0']);
        await page.screenshot({ path: output('reward.png') });
        assert.deepEqual(errors, []);
        return { width, height, dead, respawned, reopened, resumed, delivered, errors };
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
        const results = await Promise.allSettled([
            testRespawn(browser, 360, 800), testRespawn(browser, 393, 852),
        ]);
        await fs.writeFile(`${destination}/results.json`, JSON.stringify(results.map(result =>
            result.status === 'fulfilled' ? result.value : { error: String(result.reason) }), null, 2) + '\n');
        for (const result of results) {
            if (result.status === 'fulfilled') console.log(result.value);
            else {
                console.error(result.reason);
                process.exitCode = 1;
            }
        }
    } finally {
        await browser.close();
    }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
