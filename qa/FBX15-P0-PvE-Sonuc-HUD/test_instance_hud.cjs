const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { chromium } = require('playwright-core');

const [url, output] = process.argv.slice(2);

async function check(browser, kind, width, height) {
    const context = await browser.newContext({
        viewport: { width, height }, isMobile: true, hasTouch: true,
    });
    const page = await context.newPage();
    const errors = [];
    const shot = name => page.screenshot({ path: `${output}/${kind}-${name}.png` });
    const tap = selector => page.locator(selector).first().tap();
    page.on('pageerror', error => errors.push(error.message));
    const snapshot = () => page.evaluate(kind => {
        const def = kind === 'xpdungeon' ? KM3132_XPD : KM3132_XPA;
        return {
            mission: state.missionIndex, receipts: state.questRewards.slice(), xp: state.xp,
            level: state.level, gold: state.coins, manual: km3156Manual(), zone: state.zone,
            x: state.player.x, y: state.player.y, hp: state.player.hp,
            remaining: km3102Access(def).remaining,
        };
    }, kind);
    try {
        await page.goto(url, { waitUntil: 'domcontentloaded' });
        await tap('#km3114Start');
        await tap('#km329Next');
        await tap('#km329Next');
        await page.locator('#km329Name').fill('QA Mühür');
        await tap('#km329Next');
        // Seed a complete isolated progression record; exercise real encounter entry and loss below.
        await page.evaluate(() => {
            km3156Suspend();
            state.missionIndex = 3;
            state.questPhase = 'ready';
            state.introStage = 2;
            state.level = 4;
            state.xp = 0;
            state.questRewards = ['mission-0', 'mission-1', 'mission-2'];
            baseStats();
            state.player.hp = state.player.maxHp;
            syncUI();
            if (!save(false, null, true)) throw new Error('Cannot store the controlled profile');
        });
        const prep = await snapshot();
        await tap(kind === 'xpdungeon' ? '#km3106DungeonBtn' : '#km3124ArenaBtn');
        if (kind === 'xparena') await tap('[data-km3124-tab="1"]:visible');
        await tap(`[data-km3124-id="${kind}"]:visible`);
        await tap('#km3132Enter:visible');
        await page.waitForFunction(kind => km388Run?.def.kind === kind && state.autoBattle, kind);
        // One incoming hit through the game's regular enemy tick; no direct call to the loss handler.
        await page.evaluate(() => {
            const enemy = state.enemies.find(e => !e.dead);
            enemy.x = state.player.x + 8;
            enemy.y = state.player.y;
            enemy.attack = 100000;
            enemy.cd = 0;
            state.player.cd = 30;
            state.player.skillCd = 30;
            state.player.skill2Cd = 30;
            state.player.skill3Cd = 30;
        });
        await page.locator('#km3132Exit:visible').waitFor();
        const loss = await page.evaluate(() => ({
            status: km388Run.status, hp: state.player.hp, reward: km388Run.reward || null,
            action: $('modalBody').querySelector('h1').textContent,
            overworldRespawn: !!$('respawn'),
            hud: $('hpText').textContent, hudWidth: $('hpFill').style.width,
        }));
        const hud = { text: loss.hud, width: loss.hudWidth }; delete loss.hud; delete loss.hudWidth;
        loss.hudShowsZero = hud.text.startsWith('0/') && parseFloat(hud.width) === 0;
        assert.deepEqual(loss, {
            status: 'lost', hp: 0, reward: null, action: 'YENİLGİ', overworldRespawn: false, hudShowsZero: true,
        });
        await shot('lost');
        await tap('#km3132Exit');
        await tap('#km3122Close:visible');
        const returned = await snapshot();
        assert.deepEqual(returned, { ...prep, remaining: prep.remaining - 1 });
        await shot('returned');
        await page.reload({ waitUntil: 'domcontentloaded' });
        await tap('#km3114Start');
        assert.deepEqual(await snapshot(), { ...returned, x: Math.round(returned.x), y: Math.round(returned.y) });
        assert.deepEqual(errors, []);
        return { width, height, kind, prep, loss, hud, returned, errors };
    } finally {
        await context.close();
    }
}

async function main() {
    await fs.mkdir(output, { recursive: true });
    const browser = await chromium.launch({
        executablePath: process.env.CHROMIUM || '/usr/bin/chromium', args: ['--no-sandbox'],
    });
    try {
        const results = await Promise.allSettled([
            check(browser, 'xpdungeon', 360, 800),
            check(browser, 'xparena', 393, 852),
        ]);
        await fs.writeFile(`${output}/results.json`, JSON.stringify(results.map(test =>
            test.status === 'fulfilled' ? test.value : { error: String(test.reason) }), null, 2) + '\n');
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
