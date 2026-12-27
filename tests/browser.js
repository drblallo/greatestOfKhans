// Plays in the browser with the mouse: node tests/browser.js [folder for pictures] [width] [height]. Run `bash web/build.sh build/web` before.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.resolve(__dirname, '../build/web'), out = process.argv[2] ?? dir;
const types = { '.mjs': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
(async () => {
  const server = http.createServer((q, a) => { const f = path.join(dir, new URL(q.url, 'http://x').pathname); if (!fs.existsSync(f)) { a.writeHead(404); return a.end(); } a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'text/plain' }); fs.createReadStream(f).pipe(a); }).listen(0);
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: Number(process.argv[3] ?? 1640), height: Number(process.argv[4] ?? 850) }, deviceScaleFactor: 1 }), problems = [];
  page.on('pageerror', e => problems.push(String(e))); page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) problems.push(r.status() + ' ' + r.url()); });
  await page.goto(`http://localhost:${server.address().port}/index.html?bots=1,2,3&viewer=0`);
  await page.waitForFunction(() => window.test, null, { timeout: 20000 });
  const mine = () => page.waitForFunction(() => test.state.is_done() || Number(test.state.game.acting) === 0, null, { timeout: 30000 });
  const targets = () => page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616; return test.ctx.targets.filter(t => t.rect && t.rect.width !== 0 && !/^(TDiscs|GameWithEvents)/.test(t.constructor.name)).filter(t => { const r = test.placeOf(t); return test.hit(test.ctx, [r.x + r.w / 2, r.y + r.h / 2], 1, test.state)[0] === t; }).map(t => { const r = test.placeOf(t), v = [r.x, r.y, r.w, r.h]; return { x: c.x + (v[0] + v[2] / 2) * k, y: c.y + (v[1] + v[3] / 2) * k, w: v[2], h: v[3], name: t.constructor.name }; }).filter(t => t.w > 4); });
  // A text that is too long must not make the screen higher.
  const height = () => page.evaluate(() => { const c = document.querySelector('canvas'); return Math.round(1616 * c.height / c.width); }), first = await height();
  const shot = n => page.waitForTimeout(450).then(() => page.screenshot({ path: `${out}/${n}.png` }));
  const seen = new Set(); let clicks = 0;
  for (let i = 0; i < 400; i++) {
    await mine();
    if (await height() !== first) { await page.screenshot({ path: `${out}/higher.png` }); throw new Error(`The screen is ${await height()} high instead of ${first}`); }
    const s = await page.evaluate(() => { const g = test.state.game, t = g.t; return { done: test.state.is_done(), code: Number(t.act_code), card: Number(t.card), round: Number(t.round), discards: Number(String(test.rl.discard_shown(g, 0).title).match(/\d+/)?.[0]), end: test.rl.can_apply(new test.rl.GameEndTurn(), g) }; });
    const names = (await targets()).map(t => t.name).join(), base = s.done ? 'end' : s.end ? 'turn' : s.card === -1 ? 'commit' : 'code' + s.code, kind = base + (base.startsWith('code') ? (/MoveTo|RetreatTo|PickRegion/.test(names) ? '-land' : /UseDisc/.test(names) ? '-army' : '') : '');
    if (!seen.has(kind) || (kind === 'turn' && s.round === 6 && !seen.has('late'))) { if (kind === 'turn' && s.round === 6) seen.add('late'); await shot(seen.has('late') && kind === 'turn' ? 'late' : kind); seen.add(kind); }
    if (s.done) break;
    // The discard pile: once with a few cards, once with many
    const pile = !seen.has('discard') && s.discards >= 2 ? 'discard' : !seen.has('discard-late') && s.discards >= 5 ? 'discard-late' : '';
    if (pile) { seen.add(pile);
      const q = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616, r = test.ctx.hints.map(([n]) => test.placeOf(n)).find(r => r.w === 352 && r.h === 34); return r && { x: c.x + (r.x + r.w / 2) * k, y: c.y + (r.y + r.h / 2) * k }; });
      if (!q) throw new Error('No discard pile'); const top = await page.evaluate(() => { const r = test.ctx.hints.map(([n]) => test.placeOf(n)); return [r.find(r => r.w === 352), r.find(r => r.w === 56)]; }); if (top[0].y + top[0].h > top[1].y) throw new Error('The discard pile covers a plaque'); await page.mouse.move(q.x, q.y); await page.waitForTimeout(350); await shot(pile); await page.mouse.move(2, 2); }
    if (kind === 'turn' && !seen.has('tip')) { seen.add('tip'); const box = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), t = test.ctx.targets.find(t => t.rect && t.constructor.name.startsWith('TDiscs')).rect; const k = c.width / 1616; return [c.x + (t.x + t.w / 2) * k, c.y + (t.y + t.h / 2) * k]; }); await page.mouse.move(...box); await shot('tip');
      const rows = (await page.evaluate(() => test.ctx.targets.filter(t => t.rect && /^GameWithEvents/.test(t.constructor.name)).map(t => t.rect))).slice(4), k = (await page.evaluate(() => document.querySelector('canvas').getBoundingClientRect().width)) / 1616, left = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(); return [c.x, c.y]; });
      for (let n = 0; n < 3; n++) { const q = rows[n * 5]; await page.mouse.move(left[0] + (q.x + 40) * k, left[1] + (q.y + 12) * k); await shot('action' + n); }
      const o = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(); return { x: c.x, y: c.y, k: c.width / 1616 }; });
      const hints = await page.evaluate(() => test.ctx.hints.map(([n]) => test.placeOf(n))); if (hints.length < 8 * 4 + 1) throw new Error('Tooltips of the plaques: ' + hints.length);
      for (const n of [2, 5, 7]) { const q = hints[n]; await page.mouse.move(o.x + (q.x + q.w / 2) * o.k, o.y + (q.y + q.h / 2) * o.k); await page.waitForTimeout(350); await shot('plaque' + n); }
      await page.mouse.move(2, 2); }
    // Zoom into the map, around something that can be clicked if there is one. The clicks after that are made while zoomed in.
    if ((base === 'turn' && !seen.has('zoom')) || (kind.endsWith('-land') && !seen.has('zoom-land'))) {
      const name = base === 'turn' ? 'zoom' : 'zoom-land'; seen.add(name);
      const view = () => page.evaluate(() => { const v = test.viewsOf(test.ctx)[0], c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616; return { x: c.x + (v.x + v.w / 2) * k, y: c.y + (v.y + v.h / 2) * k, closer: v.closer, farther: v.farther, moves: v.moves }; });
      const v = await view(), land = name === 'zoom-land' ? (await targets())[0] : v; if (v.farther) throw new Error('All of the map shows at first');
      await page.mouse.move(land.x, land.y); for (let n = 0; n < 6; n++) await page.mouse.wheel(0, -240);
      await page.waitForTimeout(700); const near = await view(); if (!near.farther || !near.moves) throw new Error('The wheel does not zoom');
      await shot(name);
      if (name === 'zoom') {
        const version = await page.evaluate(() => test.state.version), at = () => page.evaluate(() => JSON.stringify(test.ctx.views[0].now)), was = await at();
        await page.mouse.move(v.x, v.y); await page.mouse.down(); await page.mouse.move(v.x + 60, v.y + 30, { steps: 4 }); await page.mouse.move(v.x + 160, v.y + 60, { steps: 4 }); await page.mouse.up();
        if (await at() === was || await page.evaluate(() => test.state.version) !== version) throw new Error('Dragging has to move the map, and nothing else');
        await page.evaluate(() => { test.ctx.views[0].reset(); test.ctx.redraw(); });
      }
    }
    // The panels and cards keep the mouse from the map: nothing of it is clicked, dragged or zoomed there.
    if (kind.endsWith('-land') && !seen.has('covered')) {
      const c = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(); return { x: c.x, y: c.y, k: c.width / 1616 }; }), at = () => page.evaluate(() => JSON.stringify([test.ctx.views[0].now, test.state.version]));
      const got = await page.evaluate(() => { const bad = []; for (let y = 60; y < 830; y += 15) for (let x = 1245; x < 1605; x += 15) { const t = test.hit(test.ctx, [x, y], 1, test.state)[0]; if (t) bad.push([x, y, t.constructor.name]); } return bad; });
      if (got.length) throw new Error('Clicks go through: ' + JSON.stringify(got.slice(0, 5)));
      const was = await at(); await page.mouse.move(c.x + 1400 * c.k, c.y + 700 * c.k); await page.mouse.wheel(0, -480); await page.mouse.down(); await page.mouse.move(c.x + 1300 * c.k, c.y + 650 * c.k, { steps: 5 }); await page.mouse.up(); await page.waitForTimeout(300);
      if (await at() !== was) throw new Error('The panel moves the map');
      seen.add('covered');
    }
    const list = await targets(), before = await page.evaluate(() => test.state.version);
    if (!list.length) throw new Error('Nothing to click: ' + kind);
    const zoomed = seen.has('zoom-land') && !seen.has('zoom-done'); if (zoomed) seen.add('zoom-done');
    const whole = list.filter(t => Math.abs(t.w - t.h) < 1 && t.w >= Math.max(...list.map(o => o.w)) - 1);      // not cut off by the edge of the map
    const pick = zoomed ? whole[0] : kind === 'turn' && list.length > 1 ? list.filter(t => t.w === 174)[i % Math.max(1, list.filter(t => t.w === 174).length)] ?? list[0] : list[i % list.length];
    await page.mouse.click(pick.x, pick.y); clicks++;
    if (await page.evaluate(() => test.state.version) === before) { await shot('stuck'); throw new Error(`Click did nothing: ${kind} ${JSON.stringify(pick)} ${await page.evaluate(([x, y]) => { const c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616, at = [(x - c.x) / k, (y - c.y) / k], h = test.hit(test.ctx, at, 1, test.state)[0]; return JSON.stringify({ hit: h?.constructor.name, busy: test.state.busy, acting: Number(test.state.game.acting), view: test.ctx.views[0].now, version: test.state.version, blockers: test.ctx.blockers.length }); }, [pick.x, pick.y])}`); }
    if (zoomed) await page.evaluate(() => { test.ctx.views[0].reset(); test.ctx.redraw(); });
  }
  const done = await page.evaluate(() => test.state.is_done());
  console.log({ clicks, done, seen: [...seen], problems }); await browser.close(); server.close(); process.exit(problems.length || !done ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
